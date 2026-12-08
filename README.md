# DemandCast

DemandCast is a local-first, full-stack demand forecasting and inventory intelligence application built with FastAPI, SQLAlchemy, Streamlit, Plotly, scikit-learn-compatible workflows, and optional XGBoost/TFT integrations.

> Synthetic seed data is generated for local demonstration. It is not real retail or external market data.

## Features

- User registration and login with hashed passwords and bearer sessions
- Product and SKU CRUD
- Sales CSV upload with validation and duplicate detection
- Persistent SQLite database
- Executive dashboard from database values
- Inventory reorder and alert recommendations
- Naive, seasonal-naive, and moving-average forecasts
- Optional XGBoost integration path
- Clearly marked TFT/Fallback status
- What-if simulation with explicit assumptions
- CSV report exports
- Docker Compose deployment

## Windows setup

```powershell
cd "A:\glowlogics p4\DemandCast"
py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:PYTHONPATH = "$PWD\backend"
python scripts\seed_data.py
```

Start the API:

```powershell
$env:PYTHONPATH = "$PWD\backend"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8081
```

Start the dashboard in another PowerShell window:

```powershell
cd "A:\glowlogics p4\DemandCast"
.venv\Scripts\Activate.ps1
$env:API_URL = "http://127.0.0.1:8081"
streamlit run frontend\app.py --server.address 127.0.0.1 --server.port 8503
```

Open http://127.0.0.1:8503.

## CSV format

```csv
date,sku,store_id,units_sold,selling_price,discount,promotion,holiday,inventory_level
2026-01-01,SKU-1001,S001,12,3499,0,false,false,150
```

## Tests

```powershell
$env:PYTHONPATH = "$PWD\backend"
python -m pytest tests -q
```

## Docker

```powershell
docker compose up --build
```

The API runs at http://127.0.0.1:8081 and dashboard at http://127.0.0.1:8503.

## API documentation

Open http://127.0.0.1:8081/docs.

## Forecasting status

- Working baseline forecasts: moving average, naive, and seasonal naive.
- XGBoost/TFT training and model persistence require additional implementation or compatible optional dependencies. The UI never presents baseline output as trained XGBoost or TFT.
