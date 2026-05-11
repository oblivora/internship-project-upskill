
import json
import os
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")


# ── Weather class ──────────────────────────────────────────────────────────────

class Weather:
    """Stores all weather data and generates personalized suggestions."""

    def __init__(self, city, country, temperature, feels_like,
                 humidity, description, wind_speed, icon):
        self.city        = city
        self.country     = country
        self.temperature = temperature   # Celsius
        self.feels_like  = feels_like
        self.humidity    = humidity
        self.description = description
        self.wind_speed  = wind_speed
        self.icon        = icon
        self.suggestions = self._get_suggestions()

    def _get_suggestions(self):
        """Return personalized tips based on weather conditions."""
        tips = []
        desc = self.description.lower()
        temp = self.temperature

        # Condition-based tips
        if any(w in desc for w in ("rain", "drizzle")):
            tips.append("Carry an umbrella today.")
        if any(w in desc for w in ("storm", "thunder")):
            tips.append("Stay indoors if possible — storm warning.")
        if "snow" in desc:
            tips.append("Dress warmly and drive carefully on icy roads.")
        if any(w in desc for w in ("fog", "mist", "haze")):
            tips.append("Drive with caution — low visibility conditions.")
        if "clear" in desc:
            tips.append("Clear skies — great day to be outdoors!")
        if "cloud" in desc and not tips:
            tips.append("Partly cloudy — good conditions for a walk.")

        # Temperature-based tips
        if temp > 35:
            tips.append("Extreme heat — stay hydrated and avoid midday sun.")
        elif temp > 28:
            tips.append("Warm day — wear light clothing and drink water.")
        elif temp > 18:
            tips.append("Comfortable temperature. Enjoy the day!")
        elif temp > 8:
            tips.append("A bit cool — consider wearing a light jacket.")
        elif temp > 0:
            tips.append("Cold outside — bundle up warmly.")
        else:
            tips.append("Freezing temperatures — stay warm and limit time outside.")

        # Humidity tips
        if self.humidity > 80:
            tips.append("High humidity — it may feel hotter than it is.")
        elif self.humidity < 20:
            tips.append("Low humidity — stay hydrated to avoid dry skin.")

        return tips

    def to_dict(self):
        return {
            "city":        self.city,
            "country":     self.country,
            "temperature": self.temperature,
            "feels_like":  self.feels_like,
            "humidity":    self.humidity,
            "description": self.description,
            "wind_speed":  self.wind_speed,
            "icon":        self.icon,
            "suggestions": self.suggestions,
        }


# ── API functions ─────────────────────────────────────────────────────────────

def parse_api_response(data: dict) -> Weather:
    """Parse raw OpenWeatherMap API JSON response into a Weather object."""
    main    = data["main"]
    wind    = data.get("wind", {})
    weather = data["weather"][0]
    return Weather(
        city        = data["name"],
        country     = data["sys"]["country"],
        temperature = round(main["temp"], 1),
        feels_like  = round(main["feels_like"], 1),
        humidity    = main["humidity"],
        description = weather["description"].title(),
        wind_speed  = round(wind.get("speed", 0), 1),
        icon        = weather["icon"],
    )


def format_output(weather: Weather) -> str:
    """Return a human-readable formatted text summary of the weather."""
    lines = [
        f"Weather in {weather.city}, {weather.country}",
        f"  Temperature : {weather.temperature}C (feels like {weather.feels_like}C)",
        f"  Condition   : {weather.description}",
        f"  Humidity    : {weather.humidity}%",
        f"  Wind Speed  : {weather.wind_speed} m/s",
        "",
        "Suggestions:",
    ] + [f"  - {tip}" for tip in weather.suggestions]
    return "\n".join(lines)


def get_weather(city: str, api_key: str) -> Weather:
    """Fetch current weather data from the OpenWeatherMap API."""
    url = (
        "https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={api_key}&units=metric"
    )
    resp = requests.get(url, timeout=8)
    if resp.status_code == 401:
        raise ValueError("Invalid API key. Please check your OpenWeatherMap key.")
    if resp.status_code == 404:
        raise ValueError(f"City '{city}' not found. Check the spelling and try again.")
    resp.raise_for_status()
    return parse_api_response(resp.json())


# ── API key config ────────────────────────────────────────────────────────────

def load_api_key() -> str:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f).get("api_key", "")
    return ""


def save_api_key(key: str):
    with open(CONFIG_FILE, "w") as f:
        json.dump({"api_key": key}, f)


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
        elif path == "/api/has_key":
            self._json({"has_key": bool(load_api_key())})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body   = json.loads(self.rfile.read(length))
        path   = urlparse(self.path).path

        if path == "/api/save_key":
            key = body.get("api_key", "").strip()
            if not key:
                return self._json({"error": "API key cannot be empty."})
            save_api_key(key)
            self._json({"ok": True})

        elif path == "/api/weather":
            city    = body.get("city", "").strip()
            api_key = load_api_key()
            if not city:
                return self._json({"error": "Please enter a city name."})
            if not api_key:
                return self._json({"error": "No API key configured. Please save your OpenWeatherMap key first."})
            try:
                weather = get_weather(city, api_key)
                self._json({"weather": weather.to_dict()})
            except ValueError as e:
                self._json({"error": str(e)})
            except requests.exceptions.ConnectionError:
                self._json({"error": "No internet connection. Please check your network."})
            except requests.exceptions.Timeout:
                self._json({"error": "Request timed out. Try again."})
            except Exception as e:
                self._json({"error": f"Unexpected error: {e}"})

        else:
            self.send_response(404)
            self.end_headers()


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = 8005
    print(f"Weather App -> http://localhost:{port}")
    HTTPServer(("", port), Handler).serve_forever()
