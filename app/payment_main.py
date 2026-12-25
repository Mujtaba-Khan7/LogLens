from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.common.db import setup_db
from app.common.logs import setup_logging

app = FastAPI()
log = setup_logging(app, "payment")
pool = setup_db(app, log)


class Payment(BaseModel):
    order_id: str
    amount: float


@app.post("/pay")
def pay(req: Payment):
    if req.amount <= 0:
        log.warning(f"payment rejected order_id={req.order_id} amount={req.amount}")
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")

    with pool.connection() as conn:       # borrow a connection, give it back after
        conn.execute("INSERT INTO payments (order_id, amount) VALUES (%s, %s)",
                     (req.order_id, req.amount))

    log.info(f"payment success order_id={req.order_id} amount={req.amount}")
    return {"status": "ok", "order_id": req.order_id}