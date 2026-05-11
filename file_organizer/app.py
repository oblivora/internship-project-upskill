"""
File Organizer
--------------
Run:  python app.py
Open: http://localhost:8002
"""
import json
import os
import shutil
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CATEGORIES = {
    "Images":    [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".odt", ".csv"],
    "Videos":    [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "Audio":     [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"],
    "Archives":  [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2"],
    "Code":      [".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".h", ".json", ".xml", ".sh"],
    "Others":    [],
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_category(ext):
    ext = ext.lower()
    for cat, exts in CATEGORIES.items():
        if ext in exts:
            return cat
    return "Others"


def scan_directory(directory):
    if not os.path.isdir(directory):
        return None, "Directory does not exist."
    files = []
    for name in os.listdir(directory):
        full = os.path.join(directory, name)
        if os.path.isfile(full):
            _, ext = os.path.splitext(name)
            files.append({
                "name":     name,
                "ext":      ext or "(no ext)",
                "category": get_category(ext),
                "size":     os.path.getsize(full),
            })
    return files, None


def organize_directory(directory):
    if not os.path.isdir(directory):
        return None, "Directory does not exist."
    moved, errors = [], []
    for name in os.listdir(directory):
        full = os.path.join(directory, name)
        if not os.path.isfile(full):
            continue
        _, ext = os.path.splitext(name)
        cat = get_category(ext)
        dest_dir = os.path.join(directory, cat)
        os.makedirs(dest_dir, exist_ok=True)
        try:
            shutil.move(full, os.path.join(dest_dir, name))
            moved.append({"file": name, "category": cat})
        except Exception as exc:
            errors.append({"file": name, "error": str(exc)})
    return {"moved": moved, "errors": errors}, None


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
        if urlparse(self.path).path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        path = urlparse(self.path).path

        if path == "/api/scan":
            files, err = scan_directory(body.get("directory", "").strip())
            self._json({"error": err} if err else {"files": files})

        elif path == "/api/organize":
            result, err = organize_directory(body.get("directory", "").strip())
            self._json({"error": err} if err else result)

        else:
            self.send_response(404)
            self.end_headers()


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = 8002
    print(f"File Organizer -> http://localhost:{port}")
    HTTPServer(("", port), Handler).serve_forever()
