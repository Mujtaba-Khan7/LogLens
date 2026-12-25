import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from app.common.logs import setup_logging, request_id

app = FastAPI()
log = setup_logging(app, "gateway")

ORDER_URL = "http://127.0.0.1:8001/order"


@app.post("/checkout")
def checkout(body: dict):
    headers = {"X-Request-ID": request_id.get()}
    try:
        response = httpx.post(ORDER_URL, json=body, headers=headers, timeout=10)
    except httpx.RequestError as error:
        log.error(f"order unreachable error={type(error).__name__}")
        raise HTTPException(status_code=503, detail="order is not reachable")
    return JSONResponse(status_code=response.status_code, content=response.json())