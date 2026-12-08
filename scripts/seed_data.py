import sys
from pathlib import Path
from datetime import date, timedelta
import random
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.database import Base, engine, SessionLocal
from app.models import Store, Product, Sales, Inventory

Base.metadata.create_all(engine)
db = SessionLocal()
if db.query(Product).count() == 0:
    products = [
        ("SKU-1001","Wireless Earbuds","Electronics","Volt",2400,3499,4,25,180),
        ("SKU-1002","Protein Bar Box","Health","Nourish",320,499,3,40,220),
        ("SKU-1003","Cold Brew Coffee","Beverages","Roast",95,149,5,35,190),
        ("SKU-1004","Desk Organizer","Home","Nova",280,599,7,20,100),
        ("SKU-1005","Cotton T-Shirt","Apparel","Urban",450,899,10,30,150),
        ("SKU-1006","Face Moisturizer","Personal Care","Glow",220,399,6,25,130),
    ]
    for sku,name,category,brand,cost,price,lead,min_stock,max_stock in products:
        db.add(Product(sku=sku,name=name,category=category,brand=brand,unit_cost=cost,
                       selling_price=price,lead_time=lead,minimum_stock=min_stock,
                       maximum_stock=max_stock,safety_stock=max_stock//8))
    db.add(Store(code="S001", name="Central Store"))
    db.add(Store(code="S002", name="Downtown Store"))
    db.commit()

if db.query(Sales).count() == 0:
    random.seed(42)
    start = date.today() - timedelta(days=180)
    products = db.query(Product).all()
    stores = db.query(Store).all()
    for product in products:
        for store in stores:
            trend = random.uniform(0.6, 1.4)
            inventory = 220
            for day in range(180):
                current = start + timedelta(days=day)
                seasonal = 1.18 if current.weekday() >= 5 else 1
                holiday = day % 37 == 0
                units = max(0, int(random.gauss(18 * trend * seasonal, 4) + (10 if holiday else 0)))
                inventory = max(0, inventory + random.randint(-3, 12) - units)
                db.add(Sales(date=current,sku=product.sku,store_code=store.code,units_sold=units,
                             selling_price=product.selling_price,discount=0.05 if day % 23 == 0 else 0,
                             promotion=day % 23 == 0,holiday=holiday,inventory_level=inventory))
    db.commit()

if db.query(Inventory).count() == 0:
    for product in db.query(Product).all():
        for store in db.query(Store).all():
            db.add(Inventory(sku=product.sku, store_code=store.code, quantity=random.randint(15,280)))
    db.commit()
print("DemandCast sample data is ready.")
