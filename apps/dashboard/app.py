import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Hybrid Integration Control Center", layout="wide")

ERP_HEALTH_URL = "http://127.0.0.1:8001/health"
SAAS_HEALTH_URL = "http://127.0.0.1:8002/health"
INTEGRATION_HEALTH_URL = "http://127.0.0.1:8003/health"

METRICS_URL = "http://127.0.0.1:8003/metrics"
TRANSACTIONS_URL = "http://127.0.0.1:8003/transactions"
INCIDENTS_URL = "http://127.0.0.1:8003/incidents"

def fetch_json(url):
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.json(), None
    except Exception as e:
        return None, str(e)

def fetch_health(url, label):
    data, error = fetch_json(url)
    if error:
        return {
            "service_label": label,
            "status": "DOWN",
            "detail": error,
        }
    return {
        "service_label": label,
        "status": data.get("status", "UNKNOWN"),
        "detail": "OK",
    }

def status_badge(status):
    if status == "UP":
        return "🟢 UP"
    if status == "DOWN":
        return "🔴 DOWN"
    return "🟡 UNKNOWN"

def prepare_transactions_df(transactions):
    if not transactions:
        return pd.DataFrame(columns=[
            "transaction_id",
            "order_id",
            "status",
            "response_time_ms",
            "error",
            "created_at",
        ])

    df = pd.DataFrame(transactions)

    expected_cols = ["transaction_id", "order_id", "status", "response_time_ms", "error", "created_at"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None

    df = df[expected_cols].copy()
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["response_time_ms"] = pd.to_numeric(df["response_time_ms"], errors="coerce")
    df = df.sort_values(by="transaction_id", ascending=False)
    return df

def prepare_incidents_df(incidents):
    if not incidents:
        return pd.DataFrame(columns=[
            "incident_id",
            "order_id",
            "type",
            "detail",
            "created_at",
        ])

    df = pd.DataFrame(incidents)

    expected_cols = ["incident_id", "order_id", "type", "detail", "created_at"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None

    df = df[expected_cols].copy()
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df = df.sort_values(by="incident_id", ascending=False)
    return df

st.title("Hybrid Integration Control Center")
st.caption("Enterprise-style monitoring dashboard for hybrid integrations")

top_left, top_right = st.columns([4, 1])

with top_left:
    st.write("Monitoreo operativo de integración entre ERP, servicio de integración y SaaS.")

with top_right:
    if st.button("Actualizar ahora"):
        st.rerun()

st.caption(f"Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

erp_health = fetch_health(ERP_HEALTH_URL, "ERP API")
saas_health = fetch_health(SAAS_HEALTH_URL, "SaaS API")
integration_health = fetch_health(INTEGRATION_HEALTH_URL, "Integration Service")

metrics_data, metrics_error = fetch_json(METRICS_URL)
transactions_data, transactions_error = fetch_json(TRANSACTIONS_URL)
incidents_data, incidents_error = fetch_json(INCIDENTS_URL)

st.subheader("Estado de servicios")
s1, s2, s3 = st.columns(3)
s1.markdown(f"**ERP API**  \n{status_badge(erp_health['status'])}")
s2.markdown(f"**SaaS API**  \n{status_badge(saas_health['status'])}")
s3.markdown(f"**Integration Service**  \n{status_badge(integration_health['status'])}")

service_details = pd.DataFrame([
    {
        "service": erp_health["service_label"],
        "status": erp_health["status"],
        "detail": erp_health["detail"],
    },
    {
        "service": saas_health["service_label"],
        "status": saas_health["status"],
        "detail": saas_health["detail"],
    },
    {
        "service": integration_health["service_label"],
        "status": integration_health["status"],
        "detail": integration_health["detail"],
    },
])
st.dataframe(service_details, use_container_width=True, hide_index=True)

if metrics_error or transactions_error or incidents_error:
    st.error("Hay un problema consultando una o más APIs del sistema.")
    if metrics_error:
        st.write(f"Metrics error: {metrics_error}")
    if transactions_error:
        st.write(f"Transactions error: {transactions_error}")
    if incidents_error:
        st.write(f"Incidents error: {incidents_error}")
    st.stop()

metrics = metrics_data
transactions = transactions_data.get("transactions", [])
incidents = incidents_data.get("incidents", [])

transactions_df = prepare_transactions_df(transactions)
incidents_df = prepare_incidents_df(incidents)

st.subheader("Métricas operativas")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Transacciones", metrics["total_transactions"])
m2.metric("Éxitos", metrics["success"])
m3.metric("Fallidas", metrics["failed"])
m4.metric("Incidentes", metrics["open_incidents"])
m5.metric("Latencia promedio (ms)", metrics["avg_latency_ms"])

left_col, right_col = st.columns([1, 2])

with left_col:
    st.subheader("Resumen por estado")
    status_summary = pd.DataFrame({
        "status": ["success", "failed"],
        "count": [metrics["success"], metrics["failed"]],
    }).set_index("status")
    st.bar_chart(status_summary)

with right_col:
    st.subheader("Últimas transacciones")
    if transactions_df.empty:
        st.info("Sin transacciones por ahora")
    else:
        st.dataframe(
            transactions_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "transaction_id": "Transaction ID",
                "order_id": "Order ID",
                "status": "Status",
                "response_time_ms": st.column_config.NumberColumn("Response Time (ms)", format="%.2f"),
                "error": "Error",
                "created_at": st.column_config.DatetimeColumn("Created At", format="YYYY-MM-DD HH:mm:ss"),
            },
        )

st.subheader("Incidentes")
if incidents_df.empty:
    st.success("Sin incidentes por ahora")
else:
    st.dataframe(
        incidents_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "incident_id": "Incident ID",
            "order_id": "Order ID",
            "type": "Type",
            "detail": "Detail",
            "created_at": st.column_config.DatetimeColumn("Created At", format="YYYY-MM-DD HH:mm:ss"),
        },
    )

with st.expander("Ver datos crudos de métricas"):
    st.json(metrics)

with st.expander("Ver datos crudos de transacciones"):
    st.json(transactions)

with st.expander("Ver datos crudos de incidentes"):
    st.json(incidents)
