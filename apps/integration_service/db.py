import os
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL no está definida en el archivo .env")

def get_conn():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS integration_transactions (
                    transaction_id SERIAL PRIMARY KEY,
                    order_id INTEGER NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    response_time_ms NUMERIC(10,2) NOT NULL,
                    error TEXT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS incidents (
                    incident_id SERIAL PRIMARY KEY,
                    order_id INTEGER NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    detail TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
            """)
        conn.commit()

def normalize_row(row):
    if row is None:
        return None
    data = dict(row)
    for key, value in data.items():
        if isinstance(value, Decimal):
            data[key] = float(value)
    return data

def insert_transaction(order_id: int, status: str, response_time_ms: float, error: str | None = None):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO integration_transactions (order_id, status, response_time_ms, error)
                VALUES (%s, %s, %s, %s)
                RETURNING transaction_id, order_id, status, response_time_ms, error, created_at;
            """, (order_id, status, response_time_ms, error))
            row = cur.fetchone()
        conn.commit()
    return normalize_row(row)

def insert_incident(order_id: int, incident_type: str, detail: str):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO incidents (order_id, type, detail)
                VALUES (%s, %s, %s)
                RETURNING incident_id, order_id, type, detail, created_at;
            """, (order_id, incident_type, detail))
            row = cur.fetchone()
        conn.commit()
    return normalize_row(row)

def list_transactions():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT transaction_id, order_id, status, response_time_ms, error, created_at
                FROM integration_transactions
                ORDER BY transaction_id ASC;
            """)
            rows = cur.fetchall()
    return [normalize_row(row) for row in rows]

def list_incidents():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT incident_id, order_id, type, detail, created_at
                FROM incidents
                ORDER BY incident_id ASC;
            """)
            rows = cur.fetchall()
    return [normalize_row(row) for row in rows]

def get_metrics():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    COUNT(*) AS total_transactions,
                    COUNT(*) FILTER (WHERE status = 'success') AS success,
                    COUNT(*) FILTER (WHERE status = 'failed') AS failed,
                    COALESCE(AVG(response_time_ms), 0) AS avg_latency_ms
                FROM integration_transactions;
            """)
            metrics = normalize_row(cur.fetchone())

            cur.execute("""
                SELECT COUNT(*) AS open_incidents
                FROM incidents;
            """)
            incidents = cur.fetchone()

    return {
        "total_transactions": int(metrics["total_transactions"]),
        "success": int(metrics["success"]),
        "failed": int(metrics["failed"]),
        "open_incidents": int(incidents["open_incidents"]),
        "avg_latency_ms": round(float(metrics["avg_latency_ms"]), 2),
    }
