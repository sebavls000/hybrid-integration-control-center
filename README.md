# Hybrid Integration Control Center

Enterprise-style monitoring and integration project that simulates a hybrid architecture between an on-premise ERP, an integration service, and a SaaS platform.

This project was built to demonstrate practical skills in:

- system integration
- hybrid architecture concepts
- technical observability
- retry logic
- incident handling
- PostgreSQL persistence
- operational dashboards
- technical logging and traceability

---

## Overview

**Hybrid Integration Control Center** simulates a real-world integration environment where an internal ERP sends orders through an integration layer to an external SaaS platform.

The system includes:

- a simulated **ERP API**
- a simulated **SaaS API**
- an **Integration Service** with retry and persistence
- **PostgreSQL** for transaction and incident storage
- **technical logs** for traceability
- a **Streamlit dashboard** for operational monitoring

The goal of this project is not just to expose APIs, but to model the kind of behavior expected in enterprise integration environments: connectivity, resilience, persistence, monitoring, and visibility.

---

## Architecture

### Components

- **ERP API**  
  Simulates an internal system exposing business orders.

- **SaaS API**  
  Simulates an external cloud platform receiving orders.

- **Integration Service**  
  Orchestrates the integration flow:
  - fetches orders from ERP
  - transforms payloads
  - sends data to SaaS
  - retries failed requests
  - stores transactions and incidents in PostgreSQL
  - writes operational logs

- **PostgreSQL**  
  Stores:
  - integration transactions
  - incidents

- **Streamlit Dashboard**  
  Displays:
  - service health
  - transaction metrics
  - incidents
  - response times
  - latest transaction history

---

## Main Features

- Simulated hybrid integration flow
- ERP → Integration Service → SaaS processing
- PostgreSQL persistence
- Retry mechanism for transient SaaS failures
- Incident creation after definitive failure
- Technical logs written to file
- Service health checks
- Operational monitoring dashboard
- Transaction traceability with timestamps

---

## Reliability and Observability

This project includes several operational features commonly expected in technical integration contexts.

### Retry logic
If the SaaS endpoint fails, the integration service retries automatically before marking the operation as failed.

### Incident handling
If all attempts fail, the system:
- records a failed transaction
- creates an incident entry
- exposes the incident in the dashboard

### Logging
Every relevant event is written to `logs/integration_service.log`, including:
- sync start
- ERP retrieval
- SaaS delivery attempts
- retry events
- success or definitive failure

### Persistence
Transactions and incidents are stored in PostgreSQL, so data survives service restarts.

---

## Tech Stack

- **Python**
- **FastAPI**
- **PostgreSQL**
- **psycopg**
- **Streamlit**
- **Pandas**
- **Requests**
- **Uvicorn**

---

## Project Structure

```bash
hybrid-integration-control-center/
│
├── apps/
│   ├── __init__.py
│   ├── erp_api/
│   │   └── main.py
│   ├── saas_api/
│   │   └── main.py
│   ├── integration_service/
│   │   ├── __init__.py
│   │   ├── db.py
│   │   ├── logger_config.py
│   │   └── main.py
│   └── dashboard/
│       └── app.py
│
├── images/
│   ├── dashboard-overview.png
│   ├── dashboard-metrics.png
│   └── dashboard-incidents.png
│
├── logs/
│   └── integration_service.log
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Screenshots

### Dashboard Overview
![Dashboard Overview](images/dashboard-overview.png)

### Operational Metrics
![Operational Metrics](images/dashboard-metrics.png)

### Incident and Monitoring View
![Incident Monitoring](images/dashboard-incidents.png)

---

## End-to-End Flow

1. The ERP API exposes available orders.
2. The Integration Service retrieves an order from the ERP.
3. The payload is transformed into the format expected by the SaaS API.
4. The Integration Service sends the order to the SaaS platform.
5. If the first attempt fails, the service retries automatically.
6. If the operation succeeds:
   - the transaction is stored in PostgreSQL
   - the event is logged
7. If the operation fails definitively:
   - the failed transaction is stored
   - an incident is created
   - the failure is logged
8. The dashboard reflects the current operational state.

---

## API Endpoints

### ERP API
- `GET /health`
- `GET /orders`
- `GET /orders/{order_id}`
- `POST /orders`

### SaaS API
- `GET /health`
- `GET /received-orders`
- `POST /receive-order`

### Integration Service
- `GET /health`
- `GET /metrics`
- `GET /transactions`
- `GET /incidents`
- `POST /sync/orders/{order_id}`
- `POST /sync/all`

---

## Local Setup

### 1. Clone the repository

```bash
git clone <YOUR_REPO_URL>
cd hybrid-integration-control-center
```

### 2. Create and activate virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file with:

```env
DATABASE_URL=postgresql://hybrid_user:hybrid_pass@127.0.0.1:5432/hybrid_integration
```

### 5. Start PostgreSQL

Make sure PostgreSQL is installed and running locally.

### 6. Start services

#### ERP API
```bash
uvicorn apps.erp_api.main:app --reload --port 8001
```

#### SaaS API
```bash
uvicorn apps.saas_api.main:app --reload --port 8002
```

#### Integration Service
```bash
uvicorn apps.integration_service.main:app --reload --port 8003
```

#### Dashboard
```bash
streamlit run apps/dashboard/app.py
```

---

## URLs

### Services
- ERP API: `http://127.0.0.1:8001`
- SaaS API: `http://127.0.0.1:8002`
- Integration Service: `http://127.0.0.1:8003`

### Swagger
- Integration Service Docs: `http://127.0.0.1:8003/docs`

### Dashboard
- `http://localhost:8501`

---

## Example Operational Scenario

A typical execution looks like this:

- an order is requested from the ERP
- the integration service sends it to the SaaS platform
- if SaaS is temporarily unavailable, retry logic is triggered
- the final result is stored in PostgreSQL
- logs are written to file
- the dashboard updates metrics and recent transaction history

This allows the project to demonstrate not only API communication, but also operational behavior under partial failure.

---

## Example Log Events

The log file captures events such as:

- integration service startup
- order retrieval from ERP
- delivery attempt to SaaS
- retry after temporary failure
- successful synchronization
- definitive failure and incident creation

Log file location:

```bash
logs/integration_service.log
```

---

## Why This Project Matters

This project was designed to go beyond a simple CRUD demo.

It focuses on concepts that are highly relevant in enterprise technical environments:

- integration between systems
- operational resilience
- service monitoring
- persistence
- failure handling
- technical traceability

That makes it useful as a portfolio project for roles related to:

- technical analyst
- systems integration
- support engineering
- platform operations
- backend development
- technical monitoring and observability

---

## Current Limitations

- services run locally
- authentication is simplified
- incident lifecycle is basic
- retry strategy is minimal
- dashboard is operational, but not yet role-based or production-ready

---

## Future Improvements

- Docker Compose orchestration
- role-based authentication
- structured JSON logging
- alerting system
- richer retry strategy
- incident resolution workflow
- deployment configuration
- SLA / latency percentile metrics
- API key management via environment variables

---

## Author

Built as a practical portfolio project to demonstrate technical integration, monitoring, resilience, and observability in a hybrid architecture scenario.
