from os import getenv
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StrictInt
from sqlmodel import Field, Session, SQLModel, create_engine, select


# Models: all prices and totals are whole INR.
class Product(SQLModel, table=True):
    id: str = Field(primary_key=True)
    name: str
    price: int
    stock: int


class Order(SQLModel, table=True):
    id: str = Field(primary_key=True)
    product_id: str
    quantity: int
    total: int
    status: str = "PLACED"
    customer: str = "Alice"


class OrderRequest(BaseModel):
    model_config = {"extra": "forbid"}
    product_id: str
    quantity: StrictInt = Field(gt=0)


# Database: one shared session for sequential, single-user classroom requests.
DATABASE_URL = getenv("AMAZON_DATABASE_URL", "sqlite:///nano_amazon_simple.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SQLModel.metadata.create_all(engine)
db = Session(engine)


def seed_data():
    if db.get(Product, "P101") is None:
        db.add_all([
            Product(id="P101", name="Wireless Mouse", price=500, stock=10),
            Product(id="P102", name="Keyboard", price=1000, stock=5),
            Product(id="P103", name="USB Cable", price=300, stock=20),
            Product(id="P104", name="Notebook", price=250, stock=15),
            Product(id="P105", name="Laptop Stand", price=750, stock=0),
            Order(id="ORD101", product_id="P101", quantity=1, total=500),
            Order(id="ORD102", product_id="P102", quantity=1, total=1000, status="SHIPPED"),
            Order(id="ORD103", product_id="P103", quantity=2, total=600, status="DELIVERED"),
        ])  # Stock is the inventory remaining after these existing orders.
        db.commit()


seed_data()
app = FastAPI(title="Nano Amazon")


@app.get("/products")
def list_products():
    return db.exec(select(Product).order_by(Product.id)).all()


@app.get("/orders")
def list_orders():
    return db.exec(select(Order).order_by(Order.id)).all()


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "Order not found")
    return order


@app.post("/orders")
def place_order(request: OrderRequest):
    product = db.get(Product, request.product_id)
    if product is None:
        raise HTTPException(404, "Product not found")
    if request.quantity > product.stock:
        raise HTTPException(409, "Insufficient stock")
    product.stock -= request.quantity
    order = Order(id=f"ORD-{uuid4().hex[:12]}", product_id=product.id,
                  quantity=request.quantity, total=product.price * request.quantity)
    db.add_all([product, order])
    db.commit()
    db.refresh(order)
    return order


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: str):
    order = get_order(order_id)
    if order.status == "CANCELLED":
        return order  # Repeated cancellation must not restore stock again.
    if order.status != "PLACED":
        raise HTTPException(409, "Only PLACED orders can be cancelled")
    product = db.get(Product, order.product_id)
    product.stock += order.quantity
    order.status = "CANCELLED"
    db.add_all([product, order])
    db.commit()
    db.refresh(order)
    return order


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
