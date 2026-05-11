# Python Internship Projects

A collection of 7 self-contained Python web application projects. Each runs independently — no shared code or dependencies between them.

---

## Projects

| # | Project | Port | Description | Requires |
|---|---------|------|-------------|---------|
| 1 | URL Shortener | 8001 | Convert long URLs into short links | stdlib only |
| 2 | File Organizer | 8002 | Scan & sort files into category folders | stdlib only |
| 3 | Password Manager | 8003 | Encrypted local password vault | stdlib only |
| 4 | Quiz Game | 8004 | Multi-topic quiz with scoring | stdlib only |
| 5 | Weather App | 8005 | Live weather with OpenWeatherMap API | `requests` |
| 6 | Quote of the Day | 8006 | Daily quotes, search & favorites | stdlib only |
| 7 | Grade Calculator | 8007 | Class statistics using NumPy | `numpy` |

---

## How to Run

Each project is fully self-contained. Open a terminal inside the project folder and run:

```bash
cd url_shortener    && python app.py   # http://localhost:8001
cd file_organizer   && python app.py   # http://localhost:8002
cd password_manager && python app.py   # http://localhost:8003
cd quiz_game        && python app.py   # http://localhost:8004
cd weather_app      && python app.py   # http://localhost:8005
cd quote_of_day     && python app.py   # http://localhost:8006
cd grade_calculator && python app.py   # http://localhost:8007
```

> **Weather App only:** Run `pip install requests` before first use.
> **Grade Calculator only:** Run `pip install numpy` before first use.

---

## Structure

```
PythonProjects/
├── url_shortener/
│   ├── app.py  index.html  README.md
├── file_organizer/
│   ├── app.py  index.html  README.md
├── password_manager/
│   ├── app.py  index.html  README.md
├── quiz_game/
│   ├── app.py  index.html  README.md
├── weather_app/
│   ├── app.py  index.html  requirements.txt  README.md
├── quote_of_day/
│   ├── app.py  index.html  README.md
└── grade_calculator/
    ├── app.py  index.html  requirements.txt  README.md
```

---

## Requirements

- Python 3.6+
- Standard library only for most projects, **except**:
  - `weather_app` needs: `pip install requests`
  - `grade_calculator` needs: `pip install numpy`
