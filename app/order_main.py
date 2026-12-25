import uuid
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.common.logs import setup_logging, request_id

app = FastAPI()
log = setup_logging(app, "order")

INVENTORY_URL = "http://127.0.0.1:8003/reserve"
PAYMENT_URL = "http://127.0.0.1:8002/pay"


class Order(BaseModel):
    item: str
    quantity: int
    amount: float


def call(name, url, body):
    headers = {"X-Request-ID": request_id.get()}     # pass the ID on
    try:
        response = httpx.post(url, json=body, headers=headers, timeout=3)
    except httpx.RequestError as error:
        log.error(f"{name} unreachable error={type(error).__name__}")
        raise HTTPException(status_code=503, detail=f"{name} is not reachable")
    if response.status_code != 200:
        log.warning(f"{name} failed status={response.status_code}")
        raise HTTPException(status_code=response.status_code,
                            detail=f"{name} failed: {response.text}")
    return response.json()


@app.post("/order")
def create_order(req: Order):
    order_id = str(uuid.uuid4())
    log.info(f"order started order_id={order_id} item={req.item}")
    call("inventory", INVENTORY_URL, {"item": req.item, "quantity": req.quantity})
    call("payment", PAYMENT_URL, {"order_id": order_id, "amount": req.amount})
    log.info(f"order confirmed order_id={order_id}")
    return {"status": "confirmed", "order_id": order_id}