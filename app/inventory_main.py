from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.common.db import setup_db
from app.common.logs import setup_logging

app = FastAPI()
log = setup_logging(app, "inventory")
pool = setup_db(app, log)


class Inventory(BaseModel):
    item: str
    quantity: int


def reject(code, reason):
    log.warning(reason)
    raise HTTPException(status_code=code, detail=reason)


@app.post("/reserve")
def reserve(req: Inventory):
    if req.quantity <= 0:
        reject(400, "Quantity must be greater than 0")

    with pool.connection() as conn:
        # check and reduce in one step, so two orders can't take the same stock
        row = conn.execute(
            "UPDATE stock SET quantity = quantity - %s "
            "WHERE item = %s AND quantity >= %s RETURNING quantity",
            (req.quantity, req.item, req.quantity)).fetchone()
        exists = row or conn.execute("SELECT 1 FROM stock WHERE item = %s",
                                     (req.item,)).fetchone()

    if not exists:
        reject(404, f"Item not found item={req.item}")
    if row is None:
        reject(409, f"Not enough stock item={req.item}")

    log.info(f"stock reserved item={req.item} remaining={row[0]}")
    return {"status": "ok", "item": req.item, "remaining": row[0]}