# Quote of the Day

Discover inspiring quotes, search by keyword, and build your personal favorites collection.

## Files

```
quote_of_day/
├── app.py          # Server + quote logic + favorites store
├── index.html      # Browser UI (4 tabs)
├── favorites.json  # Your saved favorites (auto-created)
└── README.md
```

## Run

```bash
python app.py
```

Then open: **http://localhost:8006**

## API Used: ZenQuotes

This app uses the **ZenQuotes API** (https://zenquotes.io).

### No API Key Needed!

ZenQuotes is completely **free** and **requires no registration or API key**.
The app connects to it automatically — just run it and it works.

- **Today's quote**: https://zenquotes.io/api/today
- **Random quote**: https://zenquotes.io/api/random
- **Rate limit**: ~5 requests per 30 seconds (the app handles this gracefully)

If the API is unreachable (no internet), the app automatically falls back to a built-in collection of 50 curated quotes.

## Features

| Tab | What it does |
|-----|-------------|
| **Quote of the Day** | Shows today's quote from ZenQuotes API |
| **Random Quote** | Fetches a new random quote on demand |
| **Search** | Keyword search through the built-in quote collection |
| **Favorites** | View and manage your saved quotes |

## Requirements

Python 3.6+ — **standard library only**, no pip installs needed.
