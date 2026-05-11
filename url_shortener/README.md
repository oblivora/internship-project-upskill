# URL Shortener

Converts long URLs into short 6-character links. Built with Python standard library only.

## Files

```
url_shortener/
├── app.py       # Server + all logic
├── index.html   # Browser UI
├── urls.db      # SQLite database (auto-created on first run)
└── README.md
```

## Run

```bash
python app.py
```

Then open: http://localhost:8001

## Features

- Paste any URL → get a short `/s/<code>` link
- Duplicate URLs return the same short code
- Tracks click counts per link
- Redirect works via `/s/<code>`

## Requirements

Python 3.6+ — no external packages needed.
