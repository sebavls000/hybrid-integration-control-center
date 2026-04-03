from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from typing import Optional
import random

app = FastAPI(title="SaaS API")

API_KEY = "supersecretkey"

class IncomingOrder(BaseModel):
    external_id: int
    client: str
    total_amount: float
    currency: str
    source_system: str

received_orders = []

@app.get("/health")
def health():
    return {"service": "saas_api", "status": "UP"}

@app.get("/received-orders")
def get_received_orders():
    return {"received_orders": received_orders}

@app.post("/receive-order")
def receive_order(order: IncomingOrder, x_api_key: Optional[str] = Header(default=None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    if random.random() < 0.1:
        raise HTTPException(status_code=503, detail="Temporary SaaS failure")

    received_orders.append(order.model_dump())
    return {"message": "Order received", "order": order.model_dump()}
