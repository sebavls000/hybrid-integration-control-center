from fastapi import FastAPI, HTTPException
import requests
import time

from apps.integration_service.db import (
    init_db,
    insert_transaction,
    insert_incident,
    list_transactions,
    list_incidents,
    get_metrics,
)
from apps.integration_service.logger_config import setup_logger

app = FastAPI(title="Integration Service")

ERP_URL = "http://127.0.0.1:8001"
SAAS_URL = "http://127.0.0.1:8002"
SAAS_API_KEY = "supersecretkey"
MAX_RETRIES = 1
RETRY_DELAY_SECONDS = 1

logger = setup_logger()

@app.on_event("startup")
def startup():
    init_db()
    logger.info("Integration Service iniciado correctamente y base de datos verificada")

@app.get("/health")
def health():
    return {"service": "integration_service", "status": "UP"}

@app.get("/transactions")
def get_transactions():
    return {"transactions": list_transactions()}

@app.get("/incidents")
def get_incidents():
    return {"incidents": list_incidents()}

@app.get("/metrics")
def metrics():
    return get_metrics()

@app.post("/sync/orders/{order_id}")
def sync_order(order_id: int):
    start = time.time()
    logger.info(f"Iniciando sincronización para order_id={order_id}")

    try:
        erp_response = requests.get(f"{ERP_URL}/orders/{order_id}", timeout=5)
        erp_response.raise_for_status()
        order = erp_response.json()
        logger.info(f"Orden obtenida desde ERP correctamente | order_id={order_id}")
    except Exception as e:
        logger.error(f"Error leyendo orden desde ERP | order_id={order_id} | error={str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to read ERP order: {str(e)}")

    payload = {
        "external_id": order["id"],
        "client": order["customer_name"],
        "total_amount": order["amount"],
        "currency": order["currency"],
        "source_system": "erp_api",
    }

    last_error = None
    total_attempts = MAX_RETRIES + 1

    for attempt in range(1, total_attempts + 1):
        logger.info(f"Enviando orden a SaaS | order_id={order_id} | intento={attempt}/{total_attempts}")

        try:
            saas_response = requests.post(
                f"{SAAS_URL}/receive-order",
                json=payload,
                headers={"X-API-Key": SAAS_API_KEY},
                timeout=5,
            )
            saas_response.raise_for_status()

            elapsed_ms = round((time.time() - start) * 1000, 2)

            tx = insert_transaction(
                order_id=order_id,
                status="success",
                response_time_ms=elapsed_ms,
                error=None,
            )

            logger.info(
                f"Sincronización exitosa | order_id={order_id} | "
                f"transaction_id={tx['transaction_id']} | attempts_used={attempt} | "
                f"response_time_ms={elapsed_ms}"
            )

            return {
                "message": "Order synced successfully",
                "transaction": tx,
                "attempts_used": attempt,
            }

        except Exception as e:
            last_error = str(e)
            logger.warning(
                f"Fallo enviando a SaaS | order_id={order_id} | "
                f"intento={attempt}/{total_attempts} | error={last_error}"
            )

            if attempt < total_attempts:
                logger.info(
                    f"Reintentando envío | order_id={order_id} | "
                    f"espera_segundos={RETRY_DELAY_SECONDS}"
                )
                time.sleep(RETRY_DELAY_SECONDS)
                continue

    elapsed_ms = round((time.time() - start) * 1000, 2)

    tx = insert_transaction(
        order_id=order_id,
        status="failed",
        response_time_ms=elapsed_ms,
        error=last_error,
    )

    incident = insert_incident(
        order_id=order_id,
        incident_type="integration_error",
        detail=last_error,
    )

    logger.error(
        f"Sincronización fallida definitiva | order_id={order_id} | "
        f"transaction_id={tx['transaction_id']} | incident_id={incident['incident_id']} | "
        f"attempts_used={total_attempts} | error={last_error}"
    )

    raise HTTPException(
        status_code=502,
        detail={
            "transaction": tx,
            "incident": incident,
            "attempts_used": total_attempts,
        },
    )

@app.post("/sync/all")
def sync_all_orders():
    logger.info("Iniciando sincronización masiva de órdenes")

    try:
        response = requests.get(f"{ERP_URL}/orders", timeout=5)
        response.raise_for_status()
        orders = response.json()["orders"]
        logger.info(f"Órdenes obtenidas para sync masivo | total={len(orders)}")
    except Exception as e:
        logger.error(f"Error obteniendo órdenes para sync masivo | error={str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch ERP orders: {str(e)}")

    results = []

    for order in orders:
        try:
            result = sync_order(order["id"])
            results.append(result)
        except HTTPException as e:
            logger.warning(f"Orden con error en sync masivo | order_id={order['id']}")
            results.append({"order_id": order["id"], "error": e.detail})

    logger.info("Finalizó sincronización masiva")
    return {"results": results}
