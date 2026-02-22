from fastapi import FastAPI, HTTPException
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import socket
import os
import time

from app.db import get_conn
from app.metrics import http_requests_total, http_request_duration_seconds, db_query_duration_seconds, uptime

app = FastAPI()
VERSION = "1.0.0"

@app.get("/health")
def health():
    start = time.time()
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        http_requests_total.inc()
        http_request_duration_seconds.observe(time.time() - start)
        return {"status": "ok"}
    except Exception:
        raise HTTPException(status_code=500)

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/api/v1/get-status")
def get_status():
    start = time.time()
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, created_at, status FROM service_status")
            rows = cur.fetchall()
    db_query_duration_seconds.observe(time.time() - start)
    return [{"id": r[0], "created_at": str(r[1]), "status": r[2]} for r in rows]

@app.post("/api/v1/set-status")
def set_status(payload: dict):
    start = time.time()
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO service_status(status) VALUES (%s)", (payload["status"],))
            conn.commit()
    db_query_duration_seconds.observe(time.time() - start)
    return {"result": "ok"}

@app.get("/info")
def info():
    return {
        "version": VERSION,
        "hostname": socket.gethostname(),
        "environment": os.getenv("ENVIRONMENT", "dev"),
        "uptime": uptime()
    }
