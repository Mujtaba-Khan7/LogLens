import json
import logging
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path

request_id = ContextVar("request_id", default="-")   # ID of the current request


def setup_logging(app, service):
    class JsonFormatter(logging.Formatter):
        def format(self, record):
            return json.dumps({
                "time": datetime.now(timezone.utc).isoformat(),
                "service": service,
                "level": record.levelname,
                "request_id": request_id.get(),
                "message": record.getMessage(),
            })

    Path("logs").mkdir(exist_ok=True)
    log = logging.getLogger(service)
    log.setLevel(logging.INFO)
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(f"logs/{service}.log")):
        handler.setFormatter(JsonFormatter())
        log.addHandler(handler)

    @app.middleware("http")                 # runs around every request
    async def track(request, call_next):
        request_id.set(request.headers.get("X-Request-ID") or str(uuid.uuid4()))
        start = time.time()
        try:
            response = await call_next(request)
        except Exception as error:          # a crash in our code
            log.error(f"{request.url.path} crashed: {error!r}")
            raise
        ms = round((time.time() - start) * 1000)
        log.info(f"{request.method} {request.url.path} status={response.status_code} took_ms={ms}")
        return response

    return log