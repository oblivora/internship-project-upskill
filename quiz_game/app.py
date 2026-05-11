"""
Quiz Game
---------
Run:  python app.py
Open: http://localhost:8004
"""
import json
import os
import random
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(BASE_DIR, "questions.json")

DEFAULT_QUESTIONS = [
    {"id":  1, "topic": "Python",           "question": "What is the output of print(type([]))?",                    "options": ["<class 'list'>", "<class 'array'>", "<class 'tuple'>", "<class 'dict'>"],                       "answer": 0},
    {"id":  2, "topic": "Python",           "question": "Which keyword is used to define a function in Python?",     "options": ["func", "define", "def", "function"],                                                           "answer": 2},
    {"id":  3, "topic": "Python",           "question": "What does len('hello') return?",                            "options": ["4", "5", "6", "Error"],                                                                       "answer": 1},
    {"id":  4, "topic": "Python",           "question": "Which of these is a mutable data type in Python?",          "options": ["tuple", "string", "list", "int"],                                                             "answer": 2},
    {"id":  5, "topic": "Python",           "question": "What is the result of 3 ** 2 in Python?",                   "options": ["6", "9", "8", "3.2"],                                                                        "answer": 1},
    {"id":  6, "topic": "General Science",  "question": "What is the chemical symbol for water?",                    "options": ["WA", "H2O", "HO2", "OW"],                                                                    "answer": 1},
    {"id":  7, "topic": "General Science",  "question": "How many planets are in our solar system?",                 "options": ["7", "8", "9", "10"],                                                                          "answer": 1},
    {"id":  8, "topic": "General Science",  "question": "What gas do plants absorb from the atmosphere?",            "options": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"],                                          "answer": 2},
    {"id":  9, "topic": "History",          "question": "In which year did World War II end?",                        "options": ["1943", "1944", "1945", "1946"],                                                               "answer": 2},
    {"id": 10, "topic": "History",          "question": "Who was the first person to walk on the Moon?",             "options": ["Buzz Aldrin", "Yuri Gagarin", "Neil Armstrong", "John Glenn"],                               "answer": 2},
    {"id": 11, "topic": "Mathematics",      "question": "What is the square root of 144?",                           "options": ["11", "12", "13", "14"],                                                                       "answer": 1},
    {"id": 12, "topic": "Mathematics",      "question": "What is 15% of 200?",                                        "options": ["25", "30", "35", "20"],                                                                       "answer": 1},
    {"id": 13, "topic": "Geography",        "question": "What is the capital of Japan?",                              "options": ["Seoul", "Beijing", "Tokyo", "Bangkok"],                                                      "answer": 2},
    {"id": 14, "topic": "Geography",        "question": "Which is the largest ocean on Earth?",                       "options": ["Atlantic", "Indian", "Arctic", "Pacific"],                                                    "answer": 3},
    {"id": 15, "topic": "Technology",       "question": "What does 'CPU' stand for?",                                 "options": ["Central Processing Unit", "Computer Personal Unit", "Central Program Utility", "Core Processing Unit"], "answer": 0},
]


# ── Questions store ───────────────────────────────────────────────────────────

def init_questions():
    if not os.path.exists(QUESTIONS_FILE):
        with open(QUESTIONS_FILE, "w") as f:
            json.dump(DEFAULT_QUESTIONS, f, indent=2)


def load_questions():
    with open(QUESTIONS_FILE) as f:
        return json.load(f)


def get_topics():
    return ["All"] + sorted(set(q["topic"] for q in load_questions()))


def get_quiz(topic=None, count=10):
    qs = load_questions()
    if topic and topic != "All":
        qs = [q for q in qs if q["topic"] == topic]
    random.shuffle(qs)
    return qs[:count]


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
        elif path == "/api/topics":
            self._json({"topics": get_topics()})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body   = json.loads(self.rfile.read(length))
        path   = urlparse(self.path).path

        if path == "/api/start_quiz":
            topic = body.get("topic", "All")
            count = min(int(body.get("count", 10)), 15)
            quiz  = get_quiz(topic, count)
            # Strip answers before sending to client
            safe  = [{"id": q["id"], "topic": q["topic"], "question": q["question"], "options": q["options"]} for q in quiz]
            self._json({"questions": safe})

        elif path == "/api/check_answer":
            qid    = body.get("id")
            chosen = body.get("chosen")
            q      = next((x for x in load_questions() if x["id"] == qid), None)
            if not q:
                return self._json({"error": "Question not found."})
            correct = q["answer"]
            self._json({
                "correct":       chosen == correct,
                "correct_index": correct,
                "explanation":   f"The correct answer is: {q['options'][correct]}",
            })

        else:
            self.send_response(404)
            self.end_headers()


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_questions()
    port = 8004
    print(f"Quiz Game -> http://localhost:{port}")
    HTTPServer(("", port), Handler).serve_forever()
