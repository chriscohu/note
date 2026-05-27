# AWS Resource Manager Dashboard (Flask)

A modern, responsive Flask web application running on port `19191` that serves as a cloud resource manager simulation.

## Project Structure

```text
├── src/
│   ├── app.py              # Flask server and API endpoints
│   ├── templates/
│   │   └── index.html      # Glassmorphic HTML5 web page
│   └── static/
│       ├── css/
│       │   └── style.css   # Modern dark theme styles
│       └── js/
│           └── app.js      # Interactive dashboard logic
├── test/
│   ├── __init__.py
│   └── test_app.py         # Automated pytest test cases
├── requirements.txt        # Project dependencies
└── README.md               # Setup and usage guide
```

## Setup Instructions

### 1. Install Dependencies

It is recommended to run this in a Python virtual environment. Install the packages listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 2. Run the Application

Start the Flask development server on port `19191`:

```bash
python src/app.py
```

Open your browser and navigate to:
[http://localhost:19191](http://localhost:19191)

### 3. Run Automated Tests

To run the test suite:

```bash
pytest
```
