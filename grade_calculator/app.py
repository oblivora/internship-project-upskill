"""
Grade Calculator
----------------
Run:  python app.py
Open: http://localhost:8007

Requires: pip install numpy
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

try:
    import numpy as np
except ImportError:
    np = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Calculator Logic ──────────────────────────────────────────────────────────

def calculate_statistics(grades):
    if not grades:
        return None, "No grades provided."
    if np is None:
        return None, "NumPy is not installed. Please run: pip install numpy"
    
    try:
        grades_array = np.array(grades, dtype=float)
        stats = {
            "count": len(grades_array),
            "mean": round(float(np.mean(grades_array)), 2),
            "median": round(float(np.median(grades_array)), 2),
            "std_dev": round(float(np.std(grades_array)), 2),
            "min": round(float(np.min(grades_array)), 2),
            "max": round(float(np.max(grades_array)), 2),
        }
        return stats, None
    except Exception as e:
        return None, f"Error calculating statistics: {e}"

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
        elif path == "/api/status":
            self._json({"numpy_installed": np is not None})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body   = json.loads(self.rfile.read(length))
        path   = urlparse(self.path).path

        if path == "/api/calculate":
            grades = body.get("grades", [])
            stats, err = calculate_statistics(grades)
            if err:
                self._json({"error": err})
            else:
                self._json({"stats": stats})
        else:
            self.send_response(404)
            self.end_headers()

# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = 8007
    print(f"Grade Calculator -> http://localhost:{port}")
    if np is None:
        print("WARNING: NumPy is not installed. The calculator will not work until you run: pip install numpy")
    HTTPServer(("", port), Handler).serve_forever()
