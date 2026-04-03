from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ERP API")

class OrderCreate(BaseModel):
    customer_name: str
    amount: float
    currency: str = "ARS"

orders = [
    {"id": 1, "customer_name": "Cliente Demo", "amount": 150000.0, "currency": "ARS", "status": "new"},
    {"id": 2, "customer_name": "Empresa ABC", "amount": 320000.0, "currency": "ARS", "status": "new"},
]

@app.get("/health")
def health():
    return {"service": "erp_api", "status": "UP"}

@app.get("/orders")
def get_orders():
    return {"orders": orders}

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    for order in orders:
        if order["id"] == order_id:
            return order
    raise HTTPException(status_code=404, detail="Order not found")

@app.post("/orders")
def create_order(order: OrderCreate):
    new_id = max([o["id"] for o in orders], default=0) + 1
    new_order = {
        "id": new_id,
        "customer_name": order.customer_name,
        "amount": order.amount,
        "currency": order.currency,
        "status": "new",
    }
    orders.append(new_order)
    return {"message": "Order created", "order": new_order}
