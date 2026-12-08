<div align="center">

# DemandCast

### Multi-Horizon Demand Forecasting & Inventory Intelligence Platform

**Turn historical sales into actionable demand and replenishment insights.**

<p>
  <a href="https://scrutiny-antics-cytoplasm.ngrok-free.dev"><img src="https://img.shields.io/badge/🚀_Live_Demo-Open_DemandCast-16A6C8?style=for-the-badge" alt="Live Demo"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-REST_API-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
</p>
<p>
  <img src="https://img.shields.io/badge/SQLAlchemy-ORM-D71F00?style=flat-square" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/scikit--learn-ML-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn">
  <img src="https://img.shields.io/badge/XGBoost-ML-EC6B23?style=flat-square" alt="XGBoost">
  <img src="https://img.shields.io/badge/Docker-Containerization-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker">
</p>

</div>

---

## 🔗 Live Application

<div align="center">

### [🚀 Open DemandCast Live Demo](https://scrutiny-antics-cytoplasm.ngrok-free.dev)

</div>

> **Demo availability:** This URL is currently an ngrok tunnel to a locally running instance. It is available only while the host computer, internet connection, FastAPI backend, Streamlit frontend, and ngrok tunnel are running. The ngrok URL may change when the tunnel is restarted. This is a demonstration link, not permanent cloud hosting.

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Objectives](#-project-objectives)
- [Key Features](#-key-features)
- [Application Screenshots](#-application-screenshots)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Forecasting and Machine Learning](#-forecasting-and-machine-learning)
- [Inventory Intelligence](#-inventory-intelligence-and-replenishment)
- [Model Evaluation](#-model-comparison-and-evaluation)
- [Explainability](#-explainability)
- [What-If Simulator](#-what-if-scenario-simulator)
- [Database Design](#-database-design)
- [Project Structure](#-project-structure)
- [Windows Installation](#-installation-and-setup-on-windows)
- [Run the Application](#-running-the-application)
- [API Reference](#-api-documentation)
- [CSV Format](#-sales-csv-format)
- [Docker](#-docker-setup)
- [Tests](#-testing)
- [Security and Data Safety](#-security-and-data-safety)
- [Deployment](#-deployment-information)
- [Future Enhancements](#-future-enhancements)
- [Credits](#-author-and-project-credits)
- [License](#-license)

## 📖 Overview

DemandCast is a full-stack demand forecasting and inventory intelligence application. It helps users explore historical sales, generate SKU/store-level forecasts, inspect model evaluation results, monitor inventory exposure, and calculate replenishment recommendations.

The application is organized as a Streamlit user interface communicating with a FastAPI REST backend. SQLAlchemy provides database access, while Pandas, NumPy, scikit-learn, XGBoost, and Plotly support data processing, forecasting workflows, and interactive analysis.

The repository includes synthetic demonstration-data utilities. **Synthetic seed data is for local demonstration and is not real retail or external market data.**

## 🎯 Problem Statement

Static replenishment decisions and limited visibility into sales patterns can lead to excess stock, stockouts, and inefficient inventory allocation. DemandCast provides a consolidated workspace for reviewing demand history, comparing supported forecasting approaches, and translating recent demand into inventory recommendations.

## 🎯 Project Objectives

- Centralize product, sales, store, and inventory information.
- Explore historical demand at SKU and store level.
- Generate configurable short-term demand forecasts.
- Train and chronologically evaluate supported machine-learning models.
- Compare forecast errors using standard regression metrics.
- Explain tree-model predictions using SHAP feature contributions.
- Estimate reorder points and suggested replenishment quantities.
- Support scenario exploration through an assumption-driven simulator.
- Export report data for further analysis.

## ✨ Key Features

| Module | Capability |
|---|---|
| Authentication | User registration, sign-in, and bearer-token-protected API routes |
| Executive Dashboard | Product, store, inventory, demand, and risk summaries |
| Product Catalogue | Search, create, update, and delete SKU records |
| Sales Data | CSV upload, preview, validation, and duplicate detection |
| Inventory Control | Store-level stock records and inventory recommendations |
| Forecast Studio | Baseline and trained-model forecasts with configurable horizons |
| Model Comparison | Train Random Forest/XGBoost and review saved evaluation runs |
| Explainability | SHAP feature contributions for supported trained tree models |
| What-If Simulator | Explore user-defined demand, promotion, price, inventory, and supply-delay assumptions |
| Alerts | Identify inventory records with stockout-risk status |
| Reports | Review forecast history, sales, inventory recommendations, and model runs |

## 🖼️ Application Screenshots

The following gallery contains all 18 supplied application screenshots, retained in their supplied order.

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-01.webp" width="100%" alt="DemandCast sign-in screen">
      <b>01 · Authentication</b><br>Sign-in and account registration.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-02.webp" width="100%" alt="DemandCast executive dashboard">
      <b>02 · Executive Dashboard</b><br>Key performance indicators and demand overview.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-03.webp" width="100%" alt="Dashboard analytics">
      <b>03 · Dashboard Analytics</b><br>Category demand and inventory alerts.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-04.webp" width="100%" alt="Product catalogue">
      <b>04 · Product Catalogue</b><br>SKU catalogue and product summary.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-05.webp" width="100%" alt="Product management form">
      <b>05 · Product Management</b><br>Product attributes, pricing, and stock settings.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-06.webp" width="100%" alt="Sales CSV import">
      <b>06 · Sales Data Import</b><br>CSV upload, preview, and validation.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-07.webp" width="100%" alt="Inventory control centre">
      <b>07 · Inventory Control Centre</b><br>Inventory health and stock distribution.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-08.webp" width="100%" alt="Inventory recommendations table">
      <b>08 · Inventory Recommendations</b><br>Demand, reorder point, and suggested order quantity.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-09.webp" width="100%" alt="Forecast configuration">
      <b>09 · Forecast Configuration</b><br>SKU, store, horizon, and model selection.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-10.webp" width="100%" alt="Forecast results">
      <b>10 · Forecast Results</b><br>Forecast points, uncertainty range, and detail table.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-11.webp" width="100%" alt="Model comparison">
      <b>11 · Model Comparison</b><br>Training controls and chronological evaluation runs.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-12.webp" width="100%" alt="Explainability centre">
      <b>12 · Explainability Centre</b><br>SHAP feature attribution and historical patterns.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-13.webp" width="100%" alt="Explainability details">
      <b>13 · Explainability Details</b><br>Feature contribution and weekday analysis.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-14.webp" width="100%" alt="What-if simulator">
      <b>14 · What-If Simulator</b><br>Scenario assumptions and simulated outcomes.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-15.webp" width="100%" alt="Alerts and notifications">
      <b>15 · Alerts & Notifications</b><br>SKU/store inventory risk review.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-16.webp" width="100%" alt="Reports and exports">
      <b>16 · Reports & Exports</b><br>Forecast history and inventory recommendation reports.
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-17.webp" width="100%" alt="Sales and model reports">
      <b>17 · Sales & Model Reports</b><br>Sales history and model comparison tables.
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/screenshot-18.webp" width="100%" alt="Sales analysis report">
      <b>18 · Report Analysis</b><br>Sales analysis and downloadable report sections.
    </td>
  </tr>
</table>

## 🏗️ System Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]
    UI -->|HTTP requests + bearer token| API[FastAPI REST API]
    API --> AUTH[Authentication]
    API --> SVC[Business Services]
    API --> ML[Forecasting and ML Engine]
    SVC --> ORM[SQLAlchemy ORM]
    ML --> ORM
    ORM --> DB[(SQLite Database)]
    ML --> ART[Saved Joblib Model Artifacts]
    SVC --> INV[Inventory Recommendation Logic]
    API --> RESP[JSON Responses]
    RESP --> UI
```

### Main components

- **Streamlit frontend:** Presents dashboard pages, forms, tables, charts, and user interactions.
- **FastAPI backend:** Exposes authentication, product, sales, inventory, forecasting, model-training, explanation, and report endpoints.
- **SQLAlchemy:** Maps application entities to relational database tables.
- **Database:** SQLite is the default local database configured by the project.
- **ML engine:** Builds lag/rolling/calendar features, trains supported estimators, evaluates them chronologically, and saves model artifacts.
- **Plotly:** Renders interactive charts in the Streamlit interface.

## 🧰 Technology Stack

| Layer | Technologies |
|---|---|
| Programming language | Python |
| Frontend | Streamlit |
| Backend | FastAPI, Uvicorn |
| API | REST, JSON, HTTPX/Requests |
| ORM and database | SQLAlchemy, SQLite |
| Data processing | Pandas, NumPy |
| Machine learning | scikit-learn, XGBoost |
| Explainability | SHAP |
| Statistical utilities | Statsmodels dependency; no ARIMA/SARIMA forecasting pipeline is implemented in this source package |
| Visualization | Plotly |
| Model persistence | Joblib |
| Containerization | Docker, Docker Compose |
| Testing | Pytest, FastAPI TestClient |

## 📈 Forecasting and Machine Learning

### Baseline forecasting methods

The forecasting service implements these baseline methods:

- **Naive:** Uses the most recent observed demand as the forecast value.
- **Seasonal Naive:** Uses the observation from seven positions back; at least seven observations are required.
- **Moving Average:** Uses the mean of up to the most recent 14 observations.

The baseline service creates lower and upper estimates using the standard deviation of up to the latest 28 observations. These are simple historical-variability bands; they are **not calibrated prediction intervals or P10/P50/P90 quantiles**.

### Supervised machine-learning models

The ML engine implements and trains:

- **Random Forest Regressor**
- **XGBoost Regressor**

The supervised feature set includes:

| Feature family | Features |
|---|---|
| Demand lags | `lag_1`, `lag_7`, `lag_14`, `lag_28` |
| Rolling statistics | 7-, 14-, and 28-day means; 7-day standard deviation |
| Calendar features | Day of week, day of month, month, day of year |
| Weekend indicator | `is_weekend` |

The model engine builds a daily series for a selected SKU/store pair. Missing calendar dates within an observed series are reindexed as zero demand for that known active SKU/store. At least 70 daily observations are required for model training, and the feature builder requires 28 days of history.

### Training and forecasting workflow

1. Select a SKU and store, or train across available SKU/store combinations.
2. Build lag, rolling-statistic, and calendar features.
3. Split the series chronologically into training and validation portions.
4. Fit the selected estimator on the training period.
5. Generate recursive validation predictions.
6. Calculate evaluation metrics.
7. Refit the estimator on all available history.
8. Save the fitted artifact under `ml_models/saved_models/`.
9. Use the saved artifact for subsequent ML forecasts.

The forecast request schema accepts horizons from 1 to 28 days. A model must be trained for the selected SKU/store before its Random Forest or XGBoost forecast can be generated.

> **Implementation boundary:** Random Forest and XGBoost are the implemented supervised ML models in the supplied upgrade source. ARIMA, SARIMA, and Temporal Fusion Transformer (TFT) are not implemented forecasting pipelines in this package and are not represented as working models.

## 📦 Inventory Intelligence and Replenishment

Inventory recommendations are calculated for each inventory SKU/store record using recent sales and product lead-time settings.

The current service calculates:

- Average daily demand from the latest 28 sales observations.
- Expected lead-time demand.
- Safety stock from the product record.
- Reorder point.
- Target stock and suggested order quantity.
- A status classification: `Stockout risk`, `Overstock risk`, or `Healthy`.

The implemented calculation is:

```text
Expected lead-time demand = Average daily demand × Lead time

Reorder point = Expected lead-time demand + Safety stock

Target stock = Reorder point + (Average daily demand × 28)

Recommended order quantity =
    max(0, ceil(Target stock − Current inventory))
```

These are rule-based operational recommendations, not purchase orders sent to an external ERP or supplier system.

## 📊 Model Comparison and Evaluation

Training runs are stored in the `model_training_runs` table. The evaluation workflow uses chronological validation rather than random shuffling.

Metrics implemented by the ML engine:

| Metric | Meaning |
|---|---|
| MAE | Mean Absolute Error |
| RMSE | Root Mean Squared Error |
| MAPE | Mean Absolute Percentage Error, calculated over non-zero actual values |
| WAPE | Weighted Absolute Percentage Error, guarded when the actual-value denominator is zero |

The validation holdout is selected from the end of the time series, with the code choosing a holdout between 14 and 28 observations based on the available series length. The saved production estimator is then refitted using all available observations.

Metric values depend on the selected SKU/store data and training run. No universal accuracy score is claimed in this documentation.

## 🔍 Explainability

The Explainability Centre requests explanations for trained Random Forest or XGBoost models. The ML engine uses SHAP to calculate feature contributions for a selected next-day prediction and exposes feature-attribution output through the API.

SHAP contributions describe how model features contribute to a particular fitted model prediction. They do not establish causation and should not be interpreted as causal effects.

## 🧪 What-If Scenario Simulator

The simulator provides an assumption-driven interface for exploring hypothetical changes, including demand change, promotion, supply delay, inventory adjustment, price change, and discount.

The displayed outcomes are scenario calculations based on the selected assumptions. The current source explicitly indicates that no trained price-response or causal demand-response model is used by the simulator. Results should therefore be interpreted as scenario arithmetic, not as causal forecasts.

## 🗄️ Database Design

The SQLAlchemy models in the supplied source define the following main entities:

| Table | Purpose |
|---|---|
| `users` | User identity, password hash, and role |
| `stores` | Store codes and names |
| `products` | SKU attributes, price, supplier, lead time, and stock settings |
| `sales` | Dated SKU/store sales observations and related attributes |
| `inventory` | Current quantity by SKU and store |
| `forecasts` | Forecast request history |
| `forecast_details` | Individual forecast dates and values |
| `model_versions` | Model version metadata |
| `model_training_runs` | Model training status, validation periods, metrics, and artifact references |
| `audit_logs` | Application audit event records |

SQLite is the default local database. The application creates missing tables through SQLAlchemy metadata at startup. Schema evolution for an existing production database should be handled with a controlled migration process; `create_all()` is not a substitute for a schema migration tool.

## 📁 Project Structure

```text
DemandCast/
├── backend/
│   └── app/
│       ├── core/
│       │   └── config.py
│       ├── auth.py
│       ├── database.py
│       ├── main.py
│       ├── ml_engine.py
│       ├── models.py
│       ├── schemas.py
│       └── services.py
├── frontend/
│   ├── api_client.py
│   ├── app.py
│   └── styles.css
├── scripts/
│   ├── init_db.py
│   └── seed_data.py
├── tests/
│   └── test_api.py
├── data/
│   └── sample/
│       └── sales_template.csv
├── docs/
│   └── screenshots/
│       ├── screenshot-01.webp
│       └── ... screenshot-18.webp
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

Runtime-generated files such as the SQLite database and saved model artifacts are not included in this repository package.

## 💻 Installation and Setup on Windows

### Prerequisites

- Windows 10/11
- Python 3.10 or compatible version
- Git
- GitHub account (for cloning or contributing)

### 1. Clone the repository

Replace the placeholder with your actual GitHub repository URL:

```powershell
git clone https://github.com/<your-username>/<your-repository>.git
cd DemandCast
```

### 2. Create and activate a virtual environment

```powershell
py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for the current session, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

For local development, configure the values to match the ports used below:

```dotenv
DATABASE_URL=sqlite:///./demandcast.db
AUTH_SECRET=replace-with-a-long-random-secret
API_URL=http://127.0.0.1:8081
```

The backend reads `DATABASE_URL` and `AUTH_SECRET`. The Streamlit API client reads `API_URL`. Keep `.env` out of source control.

### 5. Initialize a new local database only when needed

For a new, empty local setup:

```powershell
$env:PYTHONPATH = "$PWD\backend"
python scripts\init_db.py
```

The initialization script creates missing tables. It does not populate the demonstration dataset.

To populate a **new demonstration database only**, review `scripts/seed_data.py` before running it:

```powershell
python scripts\seed_data.py
```

**Do not run the seed script against an existing database containing records you need to preserve.** Back up an existing database before any schema or data operation.

## ▶️ Running the Application

Open two PowerShell terminals from the project root and activate the virtual environment in each.

### Terminal 1 — FastAPI backend

```powershell
cd "A:\glowlogics p4\DemandCast"
.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "$PWD\backend"
$env:DATABASE_URL = "sqlite:///$PWD/demandcast.db"
$env:AUTH_SECRET = "replace-with-a-long-random-secret"
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8081
```

Backend health check:

```text
http://127.0.0.1:8081/health
```

### Terminal 2 — Streamlit frontend

```powershell
cd "A:\glowlogics p4\DemandCast"
.venv\Scripts\Activate.ps1
$env:API_URL = "http://127.0.0.1:8081"
streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8503
```

Open the application:

```text
http://127.0.0.1:8503
```

For ngrok demonstration access, the frontend can be bound to `0.0.0.0` and exposed through a tunnel to port `8503`. Keep the backend, frontend, and tunnel running during the demonstration.

## 📚 API Documentation

When the backend is running, FastAPI provides interactive API documentation at:

- **Swagger UI:** `http://127.0.0.1:8081/docs`
- **ReDoc:** `http://127.0.0.1:8081/redoc`
- **Health check:** `http://127.0.0.1:8081/health`

### Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health status |
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate a user |
| POST | `/auth/logout` | Logout acknowledgement |
| GET | `/auth/me` | Get current authenticated user |
| GET | `/dashboard` | Dashboard summary |
| GET / POST | `/products` | List and create products |
| PUT / DELETE | `/products/{product_id}` | Update or delete a product |
| GET | `/sales` | Retrieve sales records |
| POST | `/sales/upload` | Upload sales CSV |
| GET / POST | `/inventory` | Retrieve or update inventory |
| GET | `/inventory/recommendations` | Calculate replenishment recommendations |
| POST | `/forecast/predict` | Generate a forecast |
| POST | `/models/train` | Train supported ML models |
| GET | `/models/evaluations` | Retrieve training/evaluation runs |
| GET | `/models/explain` | Retrieve SHAP explanation |
| GET | `/reports/forecast` | Retrieve forecast history |

Most business endpoints require the bearer token returned by registration or login.

## 📄 Sales CSV Format

The CSV upload endpoint expects these required column names:

```csv
date,sku,store_id,units_sold,selling_price,discount,promotion,holiday,inventory_level
2026-01-01,SKU-1001,S001,12,3499,0.05,false,false,150
```

| Column | Required | Description |
|---|---:|---|
| `date` | Yes | Sales date in `YYYY-MM-DD` format |
| `sku` | Yes | Product SKU |
| `store_id` | Yes | Store code |
| `units_sold` | Yes | Units sold; must be non-negative |
| `selling_price` | Yes | Selling price; must be non-negative |
| `discount` | No | Discount value |
| `promotion` | No | Promotion flag (`true`/`false`) |
| `holiday` | No | Holiday flag (`true`/`false`) |
| `inventory_level` | No | Inventory level associated with the record |

The upload handler reports inserted, duplicate, and invalid row counts. It identifies duplicates using the date/SKU/store combination.

A sample template is available at `data/sample/sales_template.csv`.

## 🐳 Docker Setup

The repository includes `Dockerfile` and `docker-compose.yml`.

From the project root:

```powershell
docker compose up --build
```

The supplied Compose configuration maps:

- Dashboard: `http://localhost:8502`
- API: `http://localhost:8080`
- API health: `http://localhost:8080/health`

The Compose file defines named volumes for the database directory and saved ML artifacts. Review volume mount paths and environment configuration before using it with important data.

To stop the containers:

```powershell
docker compose down
```

Do not add `-v` when stopping a deployment that contains data you want to retain; `-v` removes Compose-managed volumes.

## 🧪 Testing

Install the dependencies, then run tests from the project root:

```powershell
$env:PYTHONPATH = "$PWD\backend"
python -m pytest tests -v
```

The included test suite covers health, authentication, product CRUD, and a Random Forest training/forecast workflow. Run the tests in your environment before publishing changes.

## 🔐 Security and Data Safety

- Never commit `.env`, API tokens, passwords, database files, or database backups.
- Use a unique, strong `AUTH_SECRET` outside local development.
- The default local secret in configuration is for development only; override it in hosted environments.
- Restrict public access to administrative endpoints and protect the API with authentication.
- Back up the SQLite database before schema changes, migration, or deployment.
- Do not run seed scripts against a database containing valuable records.
- Treat model artifacts as runtime data and provide persistent storage or a retraining workflow when hosting.
- Review CORS and network exposure settings before production use.

## ☁️ Deployment Information

The linked demo currently uses **ngrok to expose a locally running Streamlit frontend**. It is useful for short-term reviews and college demonstrations, but it depends on the local computer and active services.

For an always-available hosted deployment, deploy the frontend and backend to a cloud application platform and use a managed persistent database such as PostgreSQL. The current source configuration defaults to SQLite; PostgreSQL hosting requires a compatible database driver, connection configuration, and a verified data migration. Do not assume that a PostgreSQL deployment or production migration is already configured by this repository.

A production deployment should also provide persistent storage for trained model artifacts or a reliable model-retraining process.

## 🚀 Future Enhancements

Potential future work, not represented as completed functionality:

- Managed PostgreSQL integration and automated migration tooling.
- Permanent cloud deployment with persistent model artifact storage.
- Scheduled retraining and model-drift monitoring.
- Additional statistical and deep-learning forecasting pipelines.
- Calibrated probabilistic forecasts and prediction intervals.
- External holiday and promotion calendars.
- Supplier integrations and purchase-order workflows.
- Role-based access control with finer-grained permissions.
- Automated deployment and continuous integration.

## 👨‍💻 Author and Project Credits

**Project:** DemandCast — Multi-Horizon Demand Forecasting & Inventory Intelligence Platform

**Maintainer:** Abhinandan Babu Munnoli

Built as a full-stack software and machine-learning project demonstrating demand analytics, forecasting workflows, model evaluation, inventory recommendations, and interactive reporting.

## 📜 License

No license file was included in the supplied project source. Until a license is added, the repository should be treated as **all rights reserved**. Add a `LICENSE` file if you intend to grant others permission to use, modify, or distribute the project.

---

<div align="center">

**DemandCast · Demand Intelligence for Better Inventory Decisions**

<sub>Built with Python, FastAPI, Streamlit, SQLAlchemy, and machine-learning tools.</sub>

</div>
