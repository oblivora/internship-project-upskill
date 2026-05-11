# Weather App with API Integration

Displays current weather conditions for any city using the OpenWeatherMap API.

## Files

```
weather_app/
├── app.py            # Server + Weather class + API logic
├── index.html        # Browser UI
├── requirements.txt  # pip dependencies
├── config.json       # Stores your API key (auto-created when you save it)
└── README.md
```

## How to Get the OpenWeatherMap API Key

1. Go to **https://openweathermap.org/**
2. Click **Sign Up** (it's free — no credit card needed)
3. After signing up and logging in, go to: **My Account → API Keys**
4. Copy the **Default** API key (it looks like: `a1b2c3d4e5f6...`)
5. Paste it into the app when prompted

> **Note:** New API keys can take up to 10 minutes to activate after signup.
> If you get an "Invalid API key" error right after signup, wait a few minutes and try again.

## Install & Run

```bash
# Install the requests library (one time only)
pip install requests

# Run the app
python app.py
```

Then open: **http://localhost:8005**

## Features

- Search weather for any city worldwide
- Displays: temperature, feels-like, condition, humidity, wind speed
- Weather icon from OpenWeatherMap
- Personalized suggestions based on temperature and weather condition
- API key is saved locally so you only enter it once

## Code Structure

| Component | Description |
|-----------|-------------|
| `Weather` class | Stores all weather data fields and auto-generates suggestions |
| `parse_api_response(data)` | Parses raw OpenWeatherMap JSON into a `Weather` object |
| `format_output(weather)` | Returns a formatted text summary of the weather |
| `get_weather(city, api_key)` | Makes the API call using `requests` and returns a `Weather` object |

## Requirements

- Python 3.6+
- `pip install requests` (only external dependency)
