"""
Password Manager
----------------
Run:  python app.py
Open: http://localhost:8003
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import string
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

BASE_DIR         = os.path.dirname(os.path.abspath(__file__))
DB_FILE          = os.path.join(BASE_DIR, "passwords.db")
MASTER_HASH_FILE = os.path.join(BASE_DIR, "master.hash")


# ── Crypto helpers ────────────────────────────────────────────────────────────

def derive_key(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def encrypt(plaintext: str, key: bytes) -> str:
    data = plaintext.encode()
    ks = (key * ((len(data) // len(key)) + 1))[:len(data)]
    return base64.b64encode(bytes(a ^ b for a, b in zip(data, ks))).decode()


def decrypt(ciphertext: str, key: bytes) -> str:
    data = base64.b64decode(ciphertext)
    ks = (key * ((len(data) // len(key)) + 1))[:len(data)]
    return bytes(a ^ b for a, b in zip(data, ks)).decode()


# ── Master password ───────────────────────────────────────────────────────────

def set_master_password(master: str):
    salt = os.urandom(16)
    key  = derive_key(master, salt)
    h    = hmac.new(key, b"verify", hashlib.sha256).hexdigest()
    with open(MASTER_HASH_FILE, "w") as f:
        json.dump({"salt": base64.b64encode(salt).decode(), "hash": h}, f)


def verify_master(master: str):
    if not os.path.exists(MASTER_HASH_FILE):
        return False, None
    with open(MASTER_HASH_FILE) as f:
        data = json.load(f)
    salt = base64.b64decode(data["salt"])
    key  = derive_key(master, salt)
    h    = hmac.new(key, b"verify", hashlib.sha256).hexdigest()
    return hmac.compare_digest(h, data["hash"]), key


# ── Database ──────────────────────────────────────────────────────────────────

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS passwords (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            site         TEXT NOT NULL,
            username     TEXT NOT NULL,
            password_enc TEXT NOT NULL,
            salt         TEXT NOT NULL,
            created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def add_password(site, username, password, master_key):
    salt = os.urandom(16)
    enc  = encrypt(password, derive_key(base64.b64encode(master_key).decode(), salt))
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        "INSERT INTO passwords (site, username, password_enc, salt) VALUES (?,?,?,?)",
        (site, username, enc, base64.b64encode(salt).decode()),
    )
    conn.commit()
    conn.close()


def get_passwords(master_key):
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute(
        "SELECT id, site, username, password_enc, salt, created_at FROM passwords ORDER BY id DESC"
    ).fetchall()
    conn.close()
    result = []
    for r in rows:
        salt = base64.b64decode(r[4])
        try:
            pw = decrypt(r[3], derive_key(base64.b64encode(master_key).decode(), salt))
        except Exception:
            pw = "***decrypt error***"
        result.append({"id": r[0], "site": r[1], "username": r[2], "password": pw, "created_at": r[5]})
    return result


def delete_password(pid):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("DELETE FROM passwords WHERE id=?", (pid,))
    conn.commit()
    conn.close()


# ── Password generator ────────────────────────────────────────────────────────

def generate_password(length=16, upper=True, digits=True, symbols=True):
    chars = string.ascii_lowercase
    if upper:   chars += string.ascii_uppercase
    if digits:  chars += string.digits
    if symbols: chars += "!@#$%^&*"
    return "".join(secrets.choice(chars) for _ in range(length))


# ── HTTP Server ───────────────────────────────────────────────────────────────

HTML_PAGE = open(os.path.join(BASE_DIR, "index.html")).read()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())
        elif path == "/api/has_master":
            self._json({"exists": os.path.exists(MASTER_HASH_FILE)})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body   = json.loads(self.rfile.read(length))
        path   = urlparse(self.path).path

        if path == "/api/setup_master":
            master = body.get("master", "")
            if len(master) < 6:
                return self._json({"error": "Master password must be at least 6 characters."})
            set_master_password(master)
            self._json({"ok": True})

        elif path == "/api/get_passwords":
            ok, key = verify_master(body.get("master", ""))
            if not ok:
                return self._json({"error": "Wrong master password."})
            self._json({"passwords": get_passwords(key)})

        elif path == "/api/add_password":
            ok, key = verify_master(body.get("master", ""))
            if not ok:
                return self._json({"error": "Wrong master password."})
            site     = body.get("site", "").strip()
            username = body.get("username", "").strip()
            password = body.get("password", "").strip()
            if not site or not username or not password:
                return self._json({"error": "All fields are required."})
            add_password(site, username, password, key)
            self._json({"ok": True})

        elif path == "/api/generate":
            pw = generate_password(
                length  = body.get("length", 16),
                upper   = body.get("upper", True),
                digits  = body.get("digits", True),
                symbols = body.get("symbols", True),
            )
            self._json({"password": pw})

        elif path == "/api/delete":
            ok, _ = verify_master(body.get("master", ""))
            if not ok:
                return self._json({"error": "Wrong master password."})
            delete_password(body.get("id"))
            self._json({"ok": True})

        else:
            self.send_response(404)
            self.end_headers()


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    port = 8003
    print(f"Password Manager -> http://localhost:{port}")
    HTTPServer(("", port), Handler).serve_forever()
