"""
Quote of the Day
-----------------
Run:  python app.py
Open: http://localhost:8006

No API key needed. Uses ZenQuotes API (https://zenquotes.io) — free, no registration.
"""
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
FAVORITES_FILE = os.path.join(BASE_DIR, "favorites.json")

# ── Built-in quote collection (used for keyword search) ───────────────────────

BUILTIN_QUOTES = [
    {"q": "The only way to do great work is to love what you do.", "a": "Steve Jobs"},
    {"q": "In the middle of every difficulty lies opportunity.", "a": "Albert Einstein"},
    {"q": "It does not matter how slowly you go as long as you do not stop.", "a": "Confucius"},
    {"q": "Life is what happens when you're busy making other plans.", "a": "John Lennon"},
    {"q": "The future belongs to those who believe in the beauty of their dreams.", "a": "Eleanor Roosevelt"},
    {"q": "Success is not final, failure is not fatal: it is the courage to continue that counts.", "a": "Winston Churchill"},
    {"q": "You miss 100% of the shots you don't take.", "a": "Wayne Gretzky"},
    {"q": "Whether you think you can or you think you can't, you're right.", "a": "Henry Ford"},
    {"q": "I have not failed. I've just found 10,000 ways that won't work.", "a": "Thomas Edison"},
    {"q": "The way to get started is to quit talking and begin doing.", "a": "Walt Disney"},
    {"q": "Don't watch the clock; do what it does. Keep going.", "a": "Sam Levenson"},
    {"q": "Keep your face always toward the sunshine, and shadows will fall behind you.", "a": "Walt Whitman"},
    {"q": "Believe you can and you're halfway there.", "a": "Theodore Roosevelt"},
    {"q": "Act as if what you do makes a difference. It does.", "a": "William James"},
    {"q": "What you get by achieving your goals is not as important as what you become by achieving your goals.", "a": "Zig Ziglar"},
    {"q": "You are never too old to set another goal or to dream a new dream.", "a": "C.S. Lewis"},
    {"q": "To handle yourself, use your head; to handle others, use your heart.", "a": "Eleanor Roosevelt"},
    {"q": "Too many of us are not living our dreams because we are living our fears.", "a": "Les Brown"},
    {"q": "Remember that not getting what you want is sometimes a wonderful stroke of luck.", "a": "Dalai Lama"},
    {"q": "You only live once, but if you do it right, once is enough.", "a": "Mae West"},
    {"q": "In three words I can sum up everything I've learned about life: it goes on.", "a": "Robert Frost"},
    {"q": "If you want to live a happy life, tie it to a goal, not to people or things.", "a": "Albert Einstein"},
    {"q": "Never let the fear of striking out keep you from playing the game.", "a": "Babe Ruth"},
    {"q": "Life is either a daring adventure or nothing at all.", "a": "Helen Keller"},
    {"q": "Many of life's failures are people who did not realize how close they were to success when they gave up.", "a": "Thomas Edison"},
    {"q": "You have brains in your head. You have feet in your shoes. You can steer yourself any direction you choose.", "a": "Dr. Seuss"},
    {"q": "If life were predictable it would cease to be life, and be without flavor.", "a": "Eleanor Roosevelt"},
    {"q": "If you look at what you have in life, you'll always have more.", "a": "Oprah Winfrey"},
    {"q": "If you set your goals ridiculously high and it's a failure, you will fail above everyone else's success.", "a": "James Cameron"},
    {"q": "Life is not measured by the number of breaths we take, but by the moments that take our breath away.", "a": "Maya Angelou"},
    {"q": "The secret of getting ahead is getting started.", "a": "Mark Twain"},
    {"q": "Your time is limited, so don't waste it living someone else's life.", "a": "Steve Jobs"},
    {"q": "Not everything that is faced can be changed, but nothing can be changed until it is faced.", "a": "James Baldwin"},
    {"q": "It always seems impossible until it's done.", "a": "Nelson Mandela"},
    {"q": "Do not go where the path may lead, go instead where there is no path and leave a trail.", "a": "Ralph Waldo Emerson"},
    {"q": "You will face many defeats in life, but never let yourself be defeated.", "a": "Maya Angelou"},
    {"q": "The greatest glory in living lies not in never falling, but in rising every time we fall.", "a": "Nelson Mandela"},
    {"q": "In the end, it's not the years in your life that count. It's the life in your years.", "a": "Abraham Lincoln"},
    {"q": "Never let the fear of striking out keep you from playing the game.", "a": "Babe Ruth"},
    {"q": "Spread love everywhere you go. Let no one ever come to you without leaving happier.", "a": "Mother Teresa"},
    {"q": "When you reach the end of your rope, tie a knot in it and hang on.", "a": "Franklin D. Roosevelt"},
    {"q": "Always remember that you are absolutely unique. Just like everyone else.", "a": "Margaret Mead"},
    {"q": "Do not wait to strike till the iron is hot, but make it hot by striking.", "a": "William Butler Yeats"},
    {"q": "Great minds discuss ideas; average minds discuss events; small minds discuss people.", "a": "Eleanor Roosevelt"},
    {"q": "I alone cannot change the world, but I can cast a stone across the water to create many ripples.", "a": "Mother Teresa"},
    {"q": "No act of kindness, no matter how small, is ever wasted.", "a": "Aesop"},
    {"q": "How wonderful it is that nobody need wait a single moment before starting to improve the world.", "a": "Anne Frank"},
    {"q": "An unexamined life is not worth living.", "a": "Socrates"},
    {"q": "Spread love everywhere you go.", "a": "Mother Teresa"},
    {"q": "When the going gets tough, the tough get going.", "a": "Joe Kennedy"},
]


# ── Favorites ─────────────────────────────────────────────────────────────────

def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        with open(FAVORITES_FILE) as f:
            return json.load(f)
    return []


def save_favorite(quote, author):
    favs = load_favorites()
    entry = {"q": quote, "a": author}
    if entry not in favs:
        favs.append(entry)
        with open(FAVORITES_FILE, "w") as f:
            json.dump(favs, f, indent=2)
        return True
    return False  # already saved


def remove_favorite(quote, author):
    favs = load_favorites()
    entry = {"q": quote, "a": author}
    if entry in favs:
        favs.remove(entry)
        with open(FAVORITES_FILE, "w") as f:
            json.dump(favs, f, indent=2)
        return True
    return False


# ── ZenQuotes API ─────────────────────────────────────────────────────────────

def fetch_random_quote():
    """Fetch one random quote from ZenQuotes API."""
    try:
        req = urllib.request.Request(
            "https://zenquotes.io/api/random",
            headers={"User-Agent": "QuoteOfTheDay/1.0"}
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode())
            return {"q": data[0]["q"], "a": data[0]["a"]}
    except Exception:
        # Fall back to a random built-in quote
        import random
        return random.choice(BUILTIN_QUOTES)


def fetch_quote_of_day():
    """Fetch today's quote from ZenQuotes API."""
    try:
        req = urllib.request.Request(
            "https://zenquotes.io/api/today",
            headers={"User-Agent": "QuoteOfTheDay/1.0"}
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode())
            return {"q": data[0]["q"], "a": data[0]["a"]}
    except Exception:
        import random
        return random.choice(BUILTIN_QUOTES)


def search_quotes(keyword: str):
    """Search quotes by keyword from the built-in collection."""
    kw = keyword.lower()
    results = [
        q for q in BUILTIN_QUOTES
        if kw in q["q"].lower() or kw in q["a"].lower()
    ]
    return results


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
        elif path == "/api/today":
            self._json({"quote": fetch_quote_of_day()})
        elif path == "/api/random":
            self._json({"quote": fetch_random_quote()})
        elif path == "/api/favorites":
            self._json({"favorites": load_favorites()})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body   = json.loads(self.rfile.read(length))
        path   = urlparse(self.path).path

        if path == "/api/search":
            keyword = body.get("keyword", "").strip()
            if not keyword:
                return self._json({"error": "Please enter a search keyword."})
            results = search_quotes(keyword)
            self._json({"results": results, "count": len(results)})

        elif path == "/api/save_favorite":
            quote  = body.get("q", "").strip()
            author = body.get("a", "").strip()
            if not quote:
                return self._json({"error": "Invalid quote."})
            added = save_favorite(quote, author)
            self._json({"ok": True, "added": added})

        elif path == "/api/remove_favorite":
            quote  = body.get("q", "").strip()
            author = body.get("a", "").strip()
            removed = remove_favorite(quote, author)
            self._json({"ok": True, "removed": removed})

        else:
            self.send_response(404)
            self.end_headers()


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = 8006
    print(f"Quote of the Day -> http://localhost:{port}")
    HTTPServer(("", port), Handler).serve_forever()
