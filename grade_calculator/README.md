# Grade Calculator

Calculates class statistics (mean, median, standard deviation, min, max) from student grades using NumPy.

## Files

```
grade_calculator/
├── app.py            # Server + calculator logic
├── index.html        # Browser UI
├── requirements.txt  # pip dependencies
└── README.md
```

## Install & Run

```bash
# Install numpy (one time only)
pip install numpy

# Run the app
python app.py
```

Then open: **http://localhost:8007**

## Features

- Accept grades as a list (comma, space, or newline separated)
- Uses NumPy for efficient statistical calculations
- Displays Count, Mean, Median, Standard Deviation, Max, and Min
- Detects if NumPy is missing and provides clear instructions

## Requirements

- Python 3.6+
- `pip install numpy`
