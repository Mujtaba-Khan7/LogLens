import os
import psycopg
from fastapi.responses import JSONResponse
from psycopg_pool import ConnectionPool

def setup_db(app, log):
    # at most 5 connections; wait 2 seconds for a free one, then fail
    pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=5,
                          timeout=2, open=True)

    @app.exception_handler(psycopg.OperationalError)     # database down or pool full
    def database_error(request, error):
        log.error(f"database error={type(error).__name__}")
        return JSONResponse(status_code=503, content={"detail": "database unavailable"})

    return pool