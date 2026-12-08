from datetime import timedelta
from pathlib import Path
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
import joblib
from app.models import Sales, Product, Inventory
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

ARTIFACT_DIR = Path(__file__).resolve().parents[2] / "model_artifacts"
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

SUPPORTED_MODELS = {"moving_average", "naive", "seasonal_naive", "random_forest", "xgboost", "arima", "sarima"}

def evaluation_metrics(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mae = float(mean_absolute_error(actual, predicted))
    rmse = float(np.sqrt(mean_squared_error(actual, predicted)))
    nonzero = actual != 0
    mape = float(np.mean(np.abs((actual[nonzero] - predicted[nonzero]) / actual[nonzero])) * 100) if nonzero.any() else None
    denominator = float(np.abs(actual).sum())
    wape = float(np.abs(actual - predicted).sum() / denominator * 100) if denominator > 0 else None
    return {"mae": mae, "rmse": rmse, "mape": mape, "wape": wape}

def _sales_frame(db: Session, sku: str | None = None, store_code: str | None = None):
    query = db.query(Sales)
    if sku:
        query = query.filter(Sales.sku == sku)
    if store_code:
        query = query.filter(Sales.store_code == store_code)
    frame = pd.read_sql(query.statement, db.bind)
    if frame.empty:
        return pd.DataFrame(columns=["date", "units_sold", "selling_price", "discount", "promotion", "holiday"])
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values("date")
    frame = frame.groupby("date", as_index=False).agg(
        units_sold=("units_sold", "sum"),
        selling_price=("selling_price", "mean"),
        discount=("discount", "mean"),
        promotion=("promotion", "max"),
        holiday=("holiday", "max"),
    )
    return frame

def _add_ml_features(frame: pd.DataFrame):
    frame = frame.copy().set_index("date").sort_index()
    # Reindexing identifies missing dates; target values stay NaN so missing dates are not assumed to be zeros.
    frame = frame.asfreq("D")
    frame["lag_1"] = frame["units_sold"].shift(1)
    frame["lag_7"] = frame["units_sold"].shift(7)
    frame["lag_14"] = frame["units_sold"].shift(14)
    frame["lag_28"] = frame["units_sold"].shift(28)
    frame["rolling_mean_7"] = frame["units_sold"].shift(1).rolling(7, min_periods=7).mean()
    frame["rolling_std_7"] = frame["units_sold"].shift(1).rolling(7, min_periods=7).std(ddof=0)
    frame["rolling_mean_28"] = frame["units_sold"].shift(1).rolling(28, min_periods=28).mean()
    frame["day_of_week"] = frame.index.dayofweek
    frame["month"] = frame.index.month
    frame["weekend"] = (frame.index.dayofweek >= 5).astype(int)
    frame["promotion"] = frame["promotion"].fillna(0)
    frame["holiday"] = frame["holiday"].fillna(0)
    frame["selling_price"] = frame["selling_price"].ffill()
    frame["discount"] = frame["discount"].fillna(0)
    return frame

def ml_feature_names():
    return ["lag_1","lag_7","lag_14","lag_28","rolling_mean_7","rolling_std_7","rolling_mean_28",
            "day_of_week","month","weekend","promotion","holiday","selling_price","discount"]

def chronological_evaluation(db: Session, model_name: str, sku: str | None = None, store_code: str | None = None,
                            horizon: int = 14):
    frame = _sales_frame(db, sku, store_code)
    if len(frame) < 14:
        raise ValueError("At least 14 dated sales observations are required for chronological validation")

    if model_name in {"moving_average", "naive", "seasonal_naive"}:
        daily = frame.set_index("date")["units_sold"].sort_index()
        daily = daily.asfreq("D")
        observed = daily.dropna()
        split = max(7, int(len(observed) * 0.8))
        train = observed.iloc[:split]
        validation = observed.iloc[split:]
        if len(validation) == 0:
            raise ValueError("Not enough data for a chronological validation period")
        if model_name == "naive":
            pred = np.repeat(float(train.iloc[-1]), len(validation))
        elif model_name == "seasonal_naive":
            season = min(7, len(train))
            pred = np.array([float(train.iloc[-season + (i % season)]) for i in range(len(validation))])
        else:
            pred = np.repeat(float(train.tail(min(14, len(train))).mean()), len(validation))
        metrics = evaluation_metrics(validation.values, pred)
        return metrics, len(train), len(validation), train.index[0].date(), train.index[-1].date(), validation.index[0].date(), validation.index[-1].date(), None

    if model_name in {"random_forest", "xgboost"}:
        engineered = _add_ml_features(frame)
        columns = ml_feature_names()
        usable = engineered.dropna(subset=columns + ["units_sold"])
        if len(usable) < 28:
            raise ValueError("At least 28 usable daily observations are required for machine-learning training")
        split = max(14, int(len(usable) * 0.8))
        train = usable.iloc[:split]
        validation = usable.iloc[split:]
        if len(validation) == 0:
            raise ValueError("Not enough data for a chronological validation period")
        if model_name == "random_forest":
            model = RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=42, n_jobs=-1)
        else:
            try:
                from xgboost import XGBRegressor
            except Exception as exc:
                raise ValueError(f"XGBoost is unavailable: {exc}")
            model = XGBRegressor(n_estimators=250, max_depth=5, learning_rate=0.05, subsample=0.9,
                                 colsample_bytree=0.9, objective="reg:squarederror", random_state=42, n_jobs=-1)
        model.fit(train[columns].fillna(0), train["units_sold"])
        pred = np.maximum(model.predict(validation[columns].fillna(0)), 0)
        metrics = evaluation_metrics(validation["units_sold"].values, pred)
        safe_name = f"{model_name}_{sku or 'all'}_{store_code or 'all'}"
        artifact = ARTIFACT_DIR / f"{safe_name}.joblib"
        joblib.dump({"model": model, "features": columns, "trained_through": str(usable.index[-1].date())}, artifact)
        return metrics, len(train), len(validation), train.index[0].date(), train.index[-1].date(), validation.index[0].date(), validation.index[-1].date(), str(artifact)

    if model_name in {"arima", "sarima"}:
        from statsmodels.tsa.statespace.sarimax import SARIMAX
        daily = frame.set_index("date")["units_sold"].sort_index().asfreq("D").dropna()
        if len(daily) < 28:
            raise ValueError("At least 28 dated sales observations are required for ARIMA/SARIMA")
        split = max(14, int(len(daily) * 0.8))
        train, validation = daily.iloc[:split], daily.iloc[split:]
        order = (1, 1, 1)
        seasonal = (1, 1, 1, 7) if model_name == "sarima" else (0, 0, 0, 0)
        fitted = SARIMAX(train, order=order, seasonal_order=seasonal, enforce_stationarity=False,
                         enforce_invertibility=False).fit(disp=False)
        pred = np.maximum(fitted.forecast(steps=len(validation)), 0)
        metrics = evaluation_metrics(validation.values, pred)
        safe_name = f"{model_name}_{sku or 'all'}_{store_code or 'all'}"
        artifact = ARTIFACT_DIR / f"{safe_name}.joblib"
        joblib.dump({"model": fitted, "trained_through": str(daily.index[-1].date())}, artifact)
        return metrics, len(train), len(validation), train.index[0].date(), train.index[-1].date(), validation.index[0].date(), validation.index[-1].date(), str(artifact)

    raise ValueError(f"Unsupported model: {model_name}")

def predict_trained_or_baseline(db: Session, sku: str, store_code: str, horizon: int, model_name: str):
    frame = _sales_frame(db, sku, store_code)
    if frame.empty:
        raise ValueError("No sales history found for this product and store")
    daily = frame.set_index("date")["units_sold"].sort_index().asfreq("D")
    observed = daily.dropna()
    if len(observed) < 1:
        raise ValueError("No usable sales history found for this product and store")
    last_date = observed.index[-1]

    if model_name in {"naive", "seasonal_naive", "moving_average"}:
        if model_name == "naive":
            base = float(observed.iloc[-1])
        elif model_name == "seasonal_naive":
            if len(observed) < 7:
                raise ValueError("At least 7 dated observations are required for seasonal naive forecasting")
            base = float(observed.iloc[-7])
        else:
            base = float(observed.tail(min(14, len(observed))).mean())
        std = float(observed.tail(min(28, len(observed))).std(ddof=0)) if len(observed) > 1 else 0.0
        pred = np.repeat(base, horizon)
    elif model_name in {"arima", "sarima"}:
        safe_name = f"{model_name}_{sku}_{store_code}"
        artifact = ARTIFACT_DIR / f"{safe_name}.joblib"
        if not artifact.exists():
            raise ValueError(f"No trained {model_name} artifact exists. Train the model first.")
        payload = joblib.load(artifact)
        pred = np.maximum(payload["model"].forecast(steps=horizon), 0)
        std = float(np.std(observed.tail(min(28, len(observed))).values, ddof=0)) if len(observed) > 1 else 0.0
    elif model_name in {"random_forest", "xgboost"}:
        safe_name = f"{model_name}_{sku}_{store_code}"
        artifact = ARTIFACT_DIR / f"{safe_name}.joblib"
        if not artifact.exists():
            raise ValueError(f"No trained {model_name} artifact exists. Train the model first.")
        payload = joblib.load(artifact)
        model = payload["model"]
        columns = payload["features"]
        work = frame.copy().set_index("date").sort_index().asfreq("D")
        work["units_sold"] = work["units_sold"]
        work.index.name = "date"
        pred = []
        for i in range(horizon):
            current_date = work.index[-1] + timedelta(days=1) if i == 0 else current_date + timedelta(days=1)
            row = pd.DataFrame(index=[current_date])
            row["lag_1"] = work["units_sold"].shift(1).iloc[-1] if len(work) else np.nan
            row["lag_7"] = work["units_sold"].shift(7).iloc[-1] if len(work) else np.nan
            row["lag_14"] = work["units_sold"].shift(14).iloc[-1] if len(work) else np.nan
            row["lag_28"] = work["units_sold"].shift(28).iloc[-1] if len(work) else np.nan
            row["rolling_mean_7"] = work["units_sold"].shift(1).rolling(7, min_periods=1).mean().iloc[-1]
            row["rolling_std_7"] = work["units_sold"].shift(1).rolling(7, min_periods=1).std(ddof=0).iloc[-1]
            row["rolling_mean_28"] = work["units_sold"].shift(1).rolling(28, min_periods=1).mean().iloc[-1]
            row["day_of_week"] = current_date.dayofweek
            row["month"] = current_date.month
            row["weekend"] = int(current_date.dayofweek >= 5)
            row["promotion"] = 0
            row["holiday"] = 0
            row["selling_price"] = work["selling_price"].dropna().iloc[-1] if work["selling_price"].notna().any() else 0
            row["discount"] = 0
            features = row[columns].fillna(0)
            value = max(0.0, float(model.predict(features)[0]))
            pred.append(value)
            work = pd.concat([work, pd.DataFrame([{"units_sold": value,
                                                   "selling_price": work["selling_price"].dropna().iloc[-1] if work["selling_price"].notna().any() else 0,
                                                   "discount": 0, "promotion": 0, "holiday": 0}],
                                                 index=[current_date])])
        pred = np.asarray(pred)
        std = float(np.std(observed.tail(min(28, len(observed))).values, ddof=0)) if len(observed) > 1 else 0.0
    else:
        raise ValueError(f"Unsupported model: {model_name}")

    return [
        {
            "date": (last_date + timedelta(days=i)).date().isoformat(),
            "point": round(max(0.0, float(pred[i-1])), 2),
            "lower": round(max(0.0, float(pred[i-1]) - 1.96 * std), 2),
            "upper": round(max(0.0, float(pred[i-1]) + 1.96 * std), 2),
        }
        for i in range(1, horizon + 1)
    ]

def dashboard_stats(db: Session):
    products = db.query(Product).count()
    sales = pd.read_sql(db.query(Sales).statement, db.bind)
    inventories = db.query(Inventory).all()
    total_inventory = sum(i.quantity for i in inventories)
    inventory_value = sum(
        i.quantity * (db.query(Product).filter(Product.sku == i.sku).first().unit_cost if db.query(Product).filter(Product.sku == i.sku).first() else 0)
        for i in inventories
    )
    forecasted = float(sales["units_sold"].tail(28).sum()) if not sales.empty else 0.0
    return {
        "products": products,
        "stores": len({i.store_code for i in inventories}) if inventories else 0,
        "total_inventory": total_inventory,
        "inventory_value": inventory_value,
        "forecasted_demand": forecasted,
        "stockout_risk": sum(1 for i in inventories if i.quantity <= 0),
        "overstock": 0,
        "forecast_accuracy": None,
    }

def forecast_series(db: Session, sku: str, store_code: str, horizon: int, model_name: str):
    query = db.query(Sales).filter(Sales.sku == sku, Sales.store_code == store_code)
    frame = pd.read_sql(query.statement, db.bind)
    if frame.empty:
        raise ValueError("No sales history found for this product and store")
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values("date").groupby("date", as_index=False)["units_sold"].sum()
    series = frame["units_sold"].astype(float)
    if model_name == "naive":
        base = float(series.iloc[-1])
    elif model_name == "seasonal_naive":
        base = float(series.iloc[-7])
    elif model_name == "moving_average":
        base = float(series.tail(min(14, len(series))).mean())
    else:
        base = float(series.tail(min(28, len(series))).mean())
    std = float(series.tail(min(28, len(series))).std(ddof=0)) if len(series) > 1 else 0
    last_date = frame["date"].iloc[-1]
    return [
        {
            "date": (last_date + timedelta(days=i)).date().isoformat(),
            "point": round(max(0, base), 2),
            "lower": round(max(0, base - 1.96 * std), 2),
            "upper": round(max(0, base + 1.96 * std), 2),
        }
        for i in range(1, horizon + 1)
    ]

def inventory_recommendations(db: Session):
    result = []
    for inventory in db.query(Inventory).all():
        product = db.query(Product).filter(Product.sku == inventory.sku).first()
        if not product:
            continue
        sales = pd.read_sql(db.query(Sales).filter(Sales.sku == inventory.sku, Sales.store_code == inventory.store_code).statement, db.bind)
        if not sales.empty:
            sales["date"] = pd.to_datetime(sales["date"])
            sales = sales.sort_values("date")
            daily = sales.groupby("date", as_index=False)["units_sold"].sum().set_index("date")["units_sold"].asfreq("D")
            # Existing records are observed demand; missing dates are not converted to zero without evidence.
            observed = daily.dropna()
            avg_daily = float(observed.tail(28).mean()) if not observed.empty else 0.0
            demand_std = float(observed.tail(28).std(ddof=0)) if len(observed) > 1 else 0.0
        else:
            avg_daily = 0.0
            demand_std = 0.0
        lead_demand = avg_daily * product.lead_time
        safety = max(product.safety_stock, round(1.65 * demand_std * np.sqrt(max(product.lead_time, 1)), 2))
        reorder = lead_demand + safety
        target_stock = reorder + avg_daily * 28
        order_qty = max(0, int(np.ceil(target_stock - inventory.quantity)))
        days_remaining = round(inventory.quantity / avg_daily, 1) if avg_daily > 0 else None
        inventory_turnover = round((avg_daily * 365) / inventory.quantity, 2) if inventory.quantity > 0 else None
        inventory_value = round(inventory.quantity * product.unit_cost, 2)
        stockout_probability = min(1.0, max(0.0, avg_daily * product.lead_time / reorder)) if reorder > 0 else 0.0
        stockout_status = "Stockout risk" if inventory.quantity <= reorder else ("Overstock risk" if inventory.quantity > target_stock else "Healthy")
        category_total = 0.0
        result.append({
            "sku": inventory.sku,
            "store_code": inventory.store_code,
            "current_stock": inventory.quantity,
            "avg_daily_demand": round(avg_daily, 2),
            "demand_std_dev": round(demand_std, 2),
            "expected_lead_time_demand": round(lead_demand, 2),
            "safety_stock": round(safety, 2),
            "reorder_point": round(reorder, 2),
            "recommended_order_quantity": order_qty,
            "days_of_inventory_remaining": days_remaining,
            "inventory_turnover": inventory_turnover,
            "inventory_value": inventory_value,
            "lead_time_days": product.lead_time,
            "supplier": product.supplier,
            "stockout_risk_score": round(stockout_probability, 3),
            "status": stockout_status,
        })
    # Classify SKU/location rows by inventory valuation. This is additive and does not alter stock quantities.
    ranked = sorted(result, key=lambda row: row["inventory_value"], reverse=True)
    total_value = sum(row["inventory_value"] for row in ranked)
    cumulative = 0.0
    for row in ranked:
        cumulative += row["inventory_value"]
        share = cumulative / total_value if total_value > 0 else 0.0
        row["abc_class"] = "A" if share <= 0.80 else ("B" if share <= 0.95 else "C")
    return result
