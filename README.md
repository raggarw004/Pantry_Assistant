# Pantry Assistant

An Alexa-enabled smart pantry assistant designed to simplify grocery management, monitor expiration dates, and forecast household consumption.

## Key Features

- Voice-controlled pantry management
- Inventory tracking and expiry recommendations
- Rule-based consumption forecasting
- Cloud deployment support

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Access the API at http://127.0.0.1:8000/docs