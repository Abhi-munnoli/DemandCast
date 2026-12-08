from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
from app.models import Store, Product, Sales
from datetime import date, timedelta

engine = create_engine("sqlite://", connect_args={"check_same_thread":False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_db
client = TestClient(app)

def auth_headers():
    response = client.post("/auth/register", json={"name":"Test User","email":"test@example.com","password":"secret12","role":"admin"})
    if response.status_code == 409:
        response = client.post("/auth/login", json={"email":"test@example.com","password":"secret12"})
    return {"Authorization": f"Bearer {response.json()['token']}"}

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_register_login_and_me():
    headers = auth_headers()
    assert client.get("/auth/me", headers=headers).status_code == 200

def test_product_crud():
    headers = auth_headers()
    created = client.post("/products", headers=headers, json={"sku":"TEST-1","name":"Test Product","category":"Test","unit_cost":10,"selling_price":20})
    assert created.status_code == 201
    product_id = created.json()["id"]
    assert client.put(f"/products/{product_id}", headers=headers, json={"sku":"TEST-1","name":"Updated","category":"Test","unit_cost":12,"selling_price":22}).status_code == 200
    assert client.delete(f"/products/{product_id}", headers=headers).status_code == 200

def seed_forecast_history():
    db = TestingSession()
    if not db.query(Sales).first():
        if not db.query(Store).filter(Store.code == "S001").first():
            db.add(Store(code="S001", name="Test Store"))
        if not db.query(Product).filter(Product.sku == "TEST-SKU").first():
            db.add(Product(sku="TEST-SKU", name="Test Forecast", category="Test",
                          unit_cost=5, selling_price=10, lead_time=7))
        db.commit()
        for day in range(40):
            db.add(Sales(date=date(2026, 1, 1) + timedelta(days=day), sku="TEST-SKU",
                         store_code="S001", units_sold=10 + day % 7,
                         selling_price=10, discount=0, promotion=day % 5 == 0,
                         holiday=False, inventory_level=100))
        db.commit()
    db.close()

def test_chronological_model_training_and_forecast():
    headers = auth_headers()
    seed_forecast_history()
    trained = client.post("/models/train", headers=headers, json={
        "model": "moving_average", "sku": "TEST-SKU", "store_code": "S001", "horizon": 7
    })
    assert trained.status_code == 200
    body = trained.json()
    assert body["training_rows"] > 0
    assert body["validation_rows"] > 0
    assert body["mae"] is not None
    forecast = client.post("/forecast/predict", headers=headers, json={
        "sku": "TEST-SKU", "store_code": "S001", "horizon": 7, "model": "moving_average"
    })
    assert forecast.status_code == 200
    assert len(forecast.json()["points"]) == 7

def test_what_if_and_monitoring_endpoints():
    headers = auth_headers()
    scenario = client.post("/what-if", headers=headers, json={
        "baseline_demand": 100, "demand_change_percent": 10, "promotion": True,
        "inventory_adjustment": 50
    })
    assert scenario.status_code == 200
    assert scenario.json()["assumption"]
    assert client.get("/monitoring", headers=headers).status_code == 200
