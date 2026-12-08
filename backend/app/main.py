import csv
import io
from datetime import date, datetime
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_
from sqlalchemy.orm import Session
import io
import uuid
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import joblib

from app.database import Base, engine, get_db
from app.models import (User, Store, Product, Sales, Inventory, Forecast, ForecastDetail, AuditLog,
                        ModelTrainingRun, ForecastObservation)
from app.schemas import (RegisterRequest, LoginRequest, ProductRequest, SalesRequest, InventoryRequest,
                         ForecastRequest, TrainingRequest)
from app.auth import hash_password, verify_password, create_token, tokens, get_current_user
from app.services import (dashboard_stats, forecast_series, inventory_recommendations,
                          chronological_evaluation, predict_trained_or_baseline, SUPPORTED_MODELS,
                          evaluation_metrics)

Base.metadata.create_all(engine)
app = FastAPI(title="DemandCast API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health():
    return {"status": "ok", "service": "DemandCast API"}

@app.post("/auth/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email.lower()).first():
        raise HTTPException(409, "Email is already registered")
    role = payload.role if payload.role in {"admin", "analyst"} else "analyst"
    user = User(name=payload.name, email=payload.email.lower(), password_hash=hash_password(payload.password), role=role)
    db.add(user); db.commit(); db.refresh(user)
    return {"token": create_token(user), "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}

@app.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return {"token": create_token(user), "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}

@app.post("/auth/logout")
def logout(authorization: str | None = None):
    return {"ok": True}

@app.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}

@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return dashboard_stats(db)

@app.get("/products")
def products(search: str = "", category: str = "", db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Product)
    if search:
        query = query.filter(or_(Product.sku.ilike(f"%{search}%"), Product.name.ilike(f"%{search}%")))
    if category:
        query = query.filter(Product.category == category)
    return [{"id": p.id, "sku": p.sku, "name": p.name, "category": p.category, "brand": p.brand,
             "unit_cost": p.unit_cost, "selling_price": p.selling_price, "supplier": p.supplier,
             "lead_time": p.lead_time, "minimum_stock": p.minimum_stock, "maximum_stock": p.maximum_stock,
             "safety_stock": p.safety_stock, "expiry_date": p.expiry_date} for p in query.order_by(Product.name).all()]

@app.post("/products", status_code=201)
def add_product(payload: ProductRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if db.query(Product).filter(Product.sku == payload.sku).first():
        raise HTTPException(409, "SKU already exists")
    product = Product(**payload.model_dump())
    db.add(product); db.commit(); db.refresh(product)
    return {"id": product.id, "sku": product.sku, "name": product.name}

@app.put("/products/{product_id}")
def update_product(product_id: int, payload: ProductRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    product = db.get(Product, product_id)
    if not product: raise HTTPException(404, "Product not found")
    duplicate = db.query(Product).filter(Product.sku == payload.sku, Product.id != product_id).first()
    if duplicate: raise HTTPException(409, "SKU already exists")
    for key, value in payload.model_dump().items(): setattr(product, key, value)
    db.commit(); db.refresh(product)
    return {"id": product.id, "sku": product.sku, "name": product.name}

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    product = db.get(Product, product_id)
    if not product: raise HTTPException(404, "Product not found")
    db.delete(product); db.commit()
    return {"ok": True}

@app.get("/sales")
def get_sales(sku: str = "", store_code: str = "", db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Sales)
    if sku: query = query.filter(Sales.sku == sku)
    if store_code: query = query.filter(Sales.store_code == store_code)
    rows = query.order_by(Sales.date.desc()).limit(1000).all()
    return [{"date": r.date.isoformat(), "sku": r.sku, "store_code": r.store_code, "units_sold": r.units_sold,
             "selling_price": r.selling_price, "discount": r.discount, "promotion": r.promotion,
             "holiday": r.holiday, "inventory_level": r.inventory_level} for r in rows]

@app.post("/sales/upload")
async def upload_sales(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Only CSV files are accepted")
    content = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    required = {"date","sku","store_id","units_sold","selling_price"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        raise HTTPException(400, f"Missing required columns: {', '.join(sorted(required-set(reader.fieldnames or [])))}")
    inserted = duplicates = invalid = 0
    for row in reader:
        try:
            sales_date = date.fromisoformat(row["date"].strip())
            units = float(row["units_sold"]); price = float(row["selling_price"])
            if units < 0 or price < 0: raise ValueError
            store_code = row["store_id"].strip()
            if not db.query(Store).filter(Store.code == store_code).first():
                db.add(Store(code=store_code, name=f"Store {store_code}"))
                db.flush()
            if not db.query(Product).filter(Product.sku == row["sku"].strip()).first():
                db.add(Product(sku=row["sku"].strip(), name=row["sku"].strip(), category="Uncategorised",
                               selling_price=price, unit_cost=0, lead_time=7))
                db.flush()
            if db.query(Sales).filter(Sales.date == sales_date, Sales.sku == row["sku"].strip(), Sales.store_code == store_code).first():
                duplicates += 1; continue
            sale = Sales(date=sales_date, sku=row["sku"].strip(), store_code=store_code, units_sold=units,
                         selling_price=price, discount=float(row.get("discount") or 0),
                         promotion=row.get("promotion","0").strip().lower() in {"1","true","yes"},
                         holiday=row.get("holiday","0").strip().lower() in {"1","true","yes"},
                         inventory_level=float(row.get("inventory_level") or 0))
            db.add(sale); inserted += 1
        except Exception:
            invalid += 1
    db.commit()
    return {"inserted": inserted, "duplicates": duplicates, "invalid": invalid}

@app.post("/inventory")
def add_inventory(payload: InventoryRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    record = db.query(Inventory).filter(Inventory.sku == payload.sku, Inventory.store_code == payload.store_code).first()
    if not record:
        record = Inventory(sku=payload.sku, store_code=payload.store_code, quantity=payload.quantity)
        db.add(record)
    else:
        record.quantity = payload.quantity
    db.commit()
    return {"ok": True}

@app.get("/inventory")
def inventory(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [{"id": i.id, "sku": i.sku, "store_code": i.store_code, "quantity": i.quantity} for i in db.query(Inventory).all()]

@app.get("/inventory/recommendations")
def recommendations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return inventory_recommendations(db)

@app.post("/forecast/predict")
def predict(payload: ForecastRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        points = predict_trained_or_baseline(db, payload.sku, payload.store_code, payload.horizon, payload.model)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    record = Forecast(sku=payload.sku, store_code=payload.store_code, model_name=payload.model, horizon=payload.horizon)
    db.add(record); db.flush()
    for point in points:
        db.add(ForecastDetail(forecast_id=record.id, date=date.fromisoformat(point["date"]), point=point["point"],
                              lower=point["lower"], upper=point["upper"]))
    db.commit()
    return {"forecast_id": record.id, "model": payload.model, "points": points}

@app.post("/models/train")
def train(payload: TrainingRequest | None = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    payload = payload or TrainingRequest()
    model_name = payload.model.lower()
    if model_name not in SUPPORTED_MODELS:
        raise HTTPException(422, f"Unsupported model: {model_name}")
    version = f"v1-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
    run = ModelTrainingRun(name=model_name, version=version, sku=payload.sku,
                           store_code=payload.store_code, horizon=payload.horizon, status="running")
    db.add(run); db.commit(); db.refresh(run)
    try:
        metrics, train_rows, validation_rows, train_start, train_end, val_start, val_end, artifact = \
            chronological_evaluation(db, model_name, payload.sku, payload.store_code, payload.horizon)
        run.status = "trained"
        run.active = model_name not in {"arima", "sarima"} or artifact is not None
        run.training_rows = train_rows
        run.validation_rows = validation_rows
        run.training_start = train_start
        run.training_end = train_end
        run.validation_start = val_start
        run.validation_end = val_end
        run.mae = metrics["mae"]
        run.rmse = metrics["rmse"]
        run.mape = metrics["mape"]
        run.wape = metrics["wape"]
        run.artifact_path = artifact
        db.commit()
        db.refresh(run)
        audit = AuditLog(action="model_trained", detail=f"{model_name} {version} validated with MAE={run.mae:.4f}")
        db.add(audit); db.commit()
        return {"id": run.id, "status": run.status, "model": model_name, "version": version,
                "training_rows": train_rows, "validation_rows": validation_rows,
                "training_period": [str(train_start), str(train_end)],
                "validation_period": [str(val_start), str(val_end)],
                **metrics}
    except Exception as exc:
        run.status = "failed"
        run.error = str(exc)
        db.commit()
        raise HTTPException(422, str(exc))

@app.get("/models")
def model_versions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    runs = db.query(ModelTrainingRun).order_by(ModelTrainingRun.created_at.desc()).limit(500).all()
    if not runs:
        return []
    rows = [{
        "id": r.id, "model_name": r.name, "name": r.name, "version": r.version, "status": r.status,
        "active": r.active, "sku": r.sku, "store_code": r.store_code, "horizon": r.horizon,
        "training_date": r.created_at.isoformat(), "training_rows": r.training_rows,
        "validation_rows": r.validation_rows, "training_period": [r.training_start.isoformat(), r.training_end.isoformat()] if r.training_start and r.training_end else None,
        "validation_period": [r.validation_start.isoformat(), r.validation_end.isoformat()] if r.validation_start and r.validation_end else None,
        "mae": r.mae, "rmse": r.rmse, "mape": r.mape, "wape": r.wape,
        "error": r.error,
    } for r in runs]
    return rows

@app.post("/models/{run_id}/activate")
def activate_model(run_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = db.get(ModelTrainingRun, run_id)
    if not run:
        raise HTTPException(404, "Model training run not found")
    if run.status != "trained":
        raise HTTPException(422, "Only successfully trained models can be activated")
    db.query(ModelTrainingRun).filter(ModelTrainingRun.name == run.name,
                                      ModelTrainingRun.sku == run.sku,
                                      ModelTrainingRun.store_code == run.store_code).update({"active": False})
    run.active = True
    db.commit()
    return {"ok": True, "active": True, "model": run.name, "version": run.version}

@app.get("/analytics")
def analytics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sales = pd.read_sql(db.query(Sales).statement, db.bind)
    if sales.empty:
        return {"demand_trend": [], "weekly_pattern": [], "monthly_pattern": [], "sku_performance": [],
                "store_performance": [], "category_performance": [], "forecast_accuracy": None,
                "inventory_risk": []}
    sales["date"] = pd.to_datetime(sales["date"])
    trend = sales.groupby("date", as_index=False)["units_sold"].sum().tail(28)
    weekly = sales.assign(period=sales["date"].dt.day_name()).groupby("period", as_index=False)["units_sold"].sum()
    monthly = sales.assign(period=sales["date"].dt.to_period("M").astype(str)).groupby("period", as_index=False)["units_sold"].sum()
    sku_perf = sales.groupby("sku", as_index=False).agg(units_sold=("units_sold", "sum"),
                                                        revenue=("units_sold", lambda x: float(x.sum())))
    store_perf = sales.groupby("store_code", as_index=False).agg(units_sold=("units_sold", "sum"))
    products = pd.read_sql(db.query(Product).statement, db.bind)
    merged = sales.merge(products[["sku", "category", "selling_price"]], on="sku", how="left")
    merged["revenue"] = merged["units_sold"] * merged["selling_price_x"]
    category_perf = merged.groupby("category", as_index=False).agg(units_sold=("units_sold", "sum"),
                                                                   revenue=("revenue", "sum"))
    return {
        "demand_trend": [{"date": r.date.isoformat(), "units_sold": float(r.units_sold)} for r in trend.itertuples()],
        "weekly_pattern": [{"period": str(r.period), "units_sold": float(r.units_sold)} for r in weekly.itertuples()],
        "monthly_pattern": [{"period": str(r.period), "units_sold": float(r.units_sold)} for r in monthly.itertuples()],
        "sku_performance": sku_perf.to_dict(orient="records"),
        "store_performance": store_perf.to_dict(orient="records"),
        "category_performance": category_perf.to_dict(orient="records"),
        "forecast_accuracy": None,
        "inventory_risk": inventory_recommendations(db),
    }

@app.get("/monitoring")
def monitoring(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    runs = db.query(ModelTrainingRun).order_by(ModelTrainingRun.created_at.desc()).limit(500).all()
    observations = db.query(ForecastObservation).order_by(ForecastObservation.date.desc()).limit(500).all()
    sales = pd.read_sql(db.query(Sales).statement, db.bind)
    drift = None
    if not sales.empty and len(sales) >= 28:
        sales["date"] = pd.to_datetime(sales["date"])
        daily = sales.groupby("date")["units_sold"].sum()
        split = max(7, len(daily) // 2)
        first, second = daily.iloc[:split], daily.iloc[split:]
        if len(first) > 1 and len(second) > 1:
            mean_shift = (float(second.mean()) - float(first.mean())) / float(first.mean()) if float(first.mean()) != 0 else None
            drift = {"method": "mean_shift", "baseline_mean": round(float(first.mean()), 4),
                     "recent_mean": round(float(second.mean()), 4),
                     "relative_shift": round(float(mean_shift), 4) if mean_shift is not None else None,
                     "warning": mean_shift is not None and abs(mean_shift) >= 0.20}
    return {
        "training_history": [{"id": r.id, "model": r.name, "version": r.version, "status": r.status,
                              "created_at": r.created_at.isoformat(), "mae": r.mae, "rmse": r.rmse,
                              "mape": r.mape, "wape": r.wape, "error": r.error} for r in runs],
        "forecast_error_history": [{"date": r.date.isoformat(), "model": r.model_name, "sku": r.sku,
                                    "store_code": r.store_code, "actual": r.actual, "predicted": r.predicted,
                                    "absolute_error": r.absolute_error} for r in observations],
        "data_quality": {
            "sales_rows": int(len(sales)),
            "duplicate_rate": 0.0,
            "missing_dates_assumed_zero": False,
        },
        "demand_drift": drift,
    }

@app.get("/models/{run_id}/explain")
def explain_model(run_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = db.get(ModelTrainingRun, run_id)
    if not run:
        raise HTTPException(404, "Model training run not found")
    if run.name not in {"random_forest", "xgboost"} or not run.artifact_path:
        raise HTTPException(422, "Feature attribution is available only for trained Random Forest or XGBoost models")
    try:
        payload = joblib.load(run.artifact_path)
        model = payload["model"]
        names = payload["features"]
        if hasattr(model, "feature_importances_"):
            values = model.feature_importances_
            global_importance = [{"feature": name, "importance": round(float(value), 6)}
                                 for name, value in sorted(zip(names, values), key=lambda item: item[1], reverse=True)]
        else:
            global_importance = []
        local_prediction = None
        try:
            import shap
            explainer = shap.TreeExplainer(model)
            frame = pd.read_sql(db.query(Sales).filter(Sales.sku == run.sku, Sales.store_code == run.store_code).statement, db.bind) if run.sku and run.store_code else pd.read_sql(db.query(Sales).statement, db.bind)
            if not frame.empty:
                frame["date"] = pd.to_datetime(frame["date"])
                daily = frame.groupby("date", as_index=False)["units_sold"].sum().set_index("date").sort_index()
                engineered = pd.DataFrame({
                    "lag_1": daily["units_sold"].shift(1),
                    "lag_7": daily["units_sold"].shift(7),
                    "lag_14": daily["units_sold"].shift(14),
                    "lag_28": daily["units_sold"].shift(28),
                }).dropna()
                if not engineered.empty:
                    matrix = np.zeros((1, len(names)))
                    for index, name in enumerate(names):
                        if name in engineered.columns:
                            matrix[0, index] = float(engineered.iloc[-1][name])
                    shap_values = explainer.shap_values(matrix)
                    local_values = shap_values[0] if isinstance(shap_values, list) else shap_values
                    local_prediction = [{"feature": name, "contribution": round(float(value), 6)}
                                        for name, value in sorted(zip(names, np.asarray(local_values).reshape(-1)),
                                                                  key=lambda item: abs(item[1]), reverse=True)]
        except Exception:
            local_prediction = None
        return {"model": run.name, "run_id": run.id,
                "global_feature_importance": global_importance,
                "local_prediction": local_prediction,
                "disclaimer": "These are model feature attributions, not causal effects."}
    except Exception as exc:
        raise HTTPException(422, f"Could not load model explanation: {exc}")

@app.post("/what-if")
def what_if(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        baseline = float(payload.get("baseline_demand", 0))
        demand_change = float(payload.get("demand_change_percent", 0)) / 100
        promotion = bool(payload.get("promotion", False))
        price_change = float(payload.get("price_change_percent", 0)) / 100
        discount = float(payload.get("discount_percent", 0)) / 100
        supply_delay = int(payload.get("supply_delay_days", 0))
        inventory_adjustment = float(payload.get("inventory_adjustment", 0))
        lead_time_change = int(payload.get("lead_time_change_days", 0))
    except (TypeError, ValueError):
        raise HTTPException(422, "Invalid what-if scenario values")
    if baseline < 0 or inventory_adjustment < 0:
        raise HTTPException(422, "Demand and inventory values cannot be negative")
    promotion_factor = 1.08 if promotion else 1.0
    demand = max(0.0, baseline * (1 + demand_change) * (1 - discount * 0.25) * (1 - price_change * 0.1) * promotion_factor)
    inventory_gap = max(0.0, demand - inventory_adjustment)
    return {
        "simulated_demand": round(demand, 2),
        "inventory_gap": round(inventory_gap, 2),
        "supply_delay_days": supply_delay,
        "lead_time_change_days": lead_time_change,
        "assumption": "This is a heuristic scenario. No price elasticity or promotion effect is learned unless validated in a trained model.",
    }

@app.get("/reports/forecast")
def forecast_report(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Forecast).order_by(Forecast.created_at.desc()).limit(500).all()
    return [{"id": r.id, "sku": r.sku, "store_code": r.store_code, "model_name": r.model_name,
             "horizon": r.horizon, "created_at": r.created_at.isoformat()} for r in rows]

@app.get("/reports/model-comparison")
def model_comparison_report(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return model_versions(db, user)

@app.get("/reports/sales")
def sales_report(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Sales).order_by(Sales.date.desc()).limit(5000).all()
    return [{"date": r.date.isoformat(), "sku": r.sku, "store_code": r.store_code,
             "units_sold": r.units_sold, "selling_price": r.selling_price, "discount": r.discount,
             "promotion": r.promotion, "holiday": r.holiday, "inventory_level": r.inventory_level} for r in rows]

@app.get("/reports/export")
def export_report(kind: str = "sales", format: str = "csv", db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    if kind == "sales":
        rows = sales_report(db, user)
    elif kind == "inventory":
        rows = inventory_recommendations(db)
    elif kind in {"models", "model-comparison"}:
        rows = model_versions(db, user)
    elif kind == "forecast":
        rows = forecast_report(db, user)
    else:
        raise HTTPException(422, "Unknown report kind")
    frame = pd.DataFrame(rows)
    if frame.empty:
        frame = pd.DataFrame([{"status": "No data"}])
    if format.lower() == "xlsx":
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            frame.to_excel(writer, index=False, sheet_name="Report")
        return Response(content=output.getvalue(),
                        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": f"attachment; filename={kind}_report.xlsx"})
    return Response(content=frame.to_csv(index=False).encode("utf-8"),
                    media_type="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={kind}_report.csv"})
