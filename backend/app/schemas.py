from datetime import date
from pydantic import BaseModel, Field

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str
    password: str = Field(min_length=6)
    role: str = "analyst"

class LoginRequest(BaseModel):
    email: str
    password: str

class ProductRequest(BaseModel):
    sku: str
    name: str
    category: str
    brand: str = ""
    unit_cost: float = Field(default=0, ge=0)
    selling_price: float = Field(default=0, ge=0)
    supplier: str = ""
    lead_time: int = Field(default=7, ge=0)
    minimum_stock: int = Field(default=0, ge=0)
    maximum_stock: int = Field(default=1000, ge=0)
    safety_stock: int = Field(default=0, ge=0)
    expiry_date: str | None = None

class SalesRequest(BaseModel):
    date: date
    sku: str
    store_code: str
    units_sold: float = Field(ge=0)
    selling_price: float = Field(ge=0)
    discount: float = Field(default=0, ge=0)
    promotion: bool = False
    holiday: bool = False
    inventory_level: float = Field(default=0, ge=0)

class InventoryRequest(BaseModel):
    sku: str
    store_code: str
    quantity: int = Field(ge=0)

class ForecastRequest(BaseModel):
    sku: str
    store_code: str = "S001"
    horizon: int = Field(default=14, ge=1, le=28)
    model: str = "moving_average"

class TrainingRequest(BaseModel):
    sku: str | None = None
    store_code: str | None = None
    horizon: int = Field(default=14, ge=1, le=28)
    model: str = "moving_average"
