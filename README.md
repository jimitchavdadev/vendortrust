# VendorTrust (`B02`) — Supplier Reliability Intelligence

VendorTrust evaluates supplier reliability using delivery timeliness, defect rates, price variance, and compliance verification—combining a Pandas + scikit-learn `LogisticRegression` risk scoring engine, Celery background recalculations, and a Nuxt 3 CAPA review console.

---

## Table of Contents

1. [Problem & Value Proposition](#problem--value-proposition)
2. [Key Capabilities](#key-capabilities)
3. [Application Screenshots](#application-screenshots)
4. [Technology Stack](#technology-stack)
5. [System Architecture](#system-architecture)
6. [Database & Data Model](#database--data-model)
7. [API Overview](#api-overview)
8. [Authentication & Security](#authentication--security)
9. [Local Setup & Running](#local-setup--running)
10. [Automated Tests & Verification](#automated-tests--verification)
11. [Limitations & Roadmap](#limitations--roadmap)
12. [Documentation Index](#documentation-index)

---

## Problem & Value Proposition

Procurement teams often discover supplier quality degradation only after production delays occur. VendorTrust scores every delivery and price record automatically, flags high-risk suppliers via an ML probability model, and tracks Corrective and Preventive Actions (CAPA) through verification and closure.

## Key Capabilities

- **Supplier Registry & Scorecards**: Create and rank suppliers by reliability score (`0–100`) and risk tier (`LOW`, `MEDIUM`, `HIGH`).
- **ML Risk Scoring (`app/services/scoring.py`)**: Pandas metric aggregation (`on_time_rate`, `defect_rate`, `price_variance`) paired with scikit-learn `LogisticRegression` risk probability.
- **Delivery & Price Variance Tracking**: Validates `units_defective <= units_received` and recalculates supplier scorecards on every event.
- **Role-Gated CAPA Workflow**: Open corrective actions (`LOW`–`CRITICAL`) and transition `OPEN -> VERIFIED -> CLOSED` (verification/closure restricted to `LEAD_ANALYST` / `ADMIN`).
- **Celery Batch Recalculation**: `vendortrust.recalculate_all_scorecards` task backed by Redis.

## Application Screenshots

| Screenshot | Screen / Workflow | Verified By |
|---|---|---|
| `login.png` | JWT Analyst Sign-In Screen | Live Playwright E2E + `test_vendortrust.py` |
| `scorecards.png` | Supplier List, ML Scorecard KPIs, Delivery/Price Forms & CAPA | Live Playwright E2E + `test_vendortrust.py` |
| `mobile-scorecards.png` | Responsive Mobile Scorecard View (`390x844`) | Live Playwright E2E |

![VendorTrust Login](docs/assets/screenshots/login.png)
![VendorTrust Scorecards](docs/assets/screenshots/scorecards.png)
![VendorTrust Mobile Scorecards](docs/assets/screenshots/mobile-scorecards.png)

## Technology Stack

- **Frontend**: Nuxt 3, Vue 3 Composition API, TypeScript, Tailwind CSS
- **Backend**: FastAPI, SQLAlchemy 2.0, Pydantic v2, Pandas, scikit-learn, PyJWT, Passlib/bcrypt
- **Async Worker**: Celery 5, Redis
- **Database**: PostgreSQL 16 (`psycopg`)

## System Architecture

```mermaid
flowchart LR
    Web["Nuxt 3 UI (5103)"] -->|REST / JSON + Bearer JWT| API["FastAPI API (5102)"]
    API -->|SQLAlchemy 2.0| PG[("PostgreSQL 16")]
    Worker["Celery Worker"] -->|Broker / Backend| Redis[("Redis")]
    Worker --> PG
```

## Database & Data Model

Defined in [entities.py](apps/api/app/models/entities.py):
- `users`: Analyst and lead accounts (`role`, `password_hash`, `active`).
- `suppliers`: Supplier profiles with cached `reliability_score` and `risk_tier`.
- `delivery_records`: PO delivery timeliness and defect counts.
- `price_history`: Unit price vs. baseline price records.
- `corrective_actions`: CAPA items (`OPEN`, `IN_REVIEW`, `VERIFIED`, `CLOSED`).

## API Overview

OpenAPI Swagger UI available at `http://127.0.0.1:5102/docs`.
- `GET /api/health`
- `POST /api/auth/login`
- `GET /api/suppliers`, `POST /api/suppliers`
- `GET /api/suppliers/{supplier_id}/scorecard`
- `POST /api/suppliers/{supplier_id}/deliveries`, `POST /api/suppliers/{supplier_id}/prices`
- `POST /api/suppliers/{supplier_id}/actions`, `PATCH /api/actions/{action_id}/review` (`LEAD_ANALYST` / `ADMIN` only)

## Authentication & Security

- Bearer JWT authentication (`HS256`) required on all supplier/CAPA endpoints.
- RBAC dependency `require_roles("LEAD_ANALYST", "ADMIN")` protects CAPA verification/closure.
- Explicit `CORS_ORIGINS` allowlist configured via `.env`.

## Local Setup & Running

```bash
cp .env.example .env
set -a && source .env && set +a

cd apps/api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 5102

# Separate terminal (Nuxt 3 web console):
cd apps/web
pnpm install && NUXT_TELEMETRY_DISABLED=1 pnpm build
PORT=5103 HOST=127.0.0.1 node .output/server/index.mjs
```

Demo login: `analyst@vendortrust.local` / `Vendor123!`.

## Automated Tests & Verification

```bash
cd apps/api && PYTHONPATH=. .venv/bin/pytest -v
```

- **Pytest Integration (`test_vendortrust.py`)**: `1/1` comprehensive workflow test passed (auth, 401/403 RBAC, 404/409/422 validation, delivery/price scoring, CAPA review).
- **Nuxt Production Build**: Passed (`NUXT_TELEMETRY_DISABLED=1 pnpm build`).
- **Live Browser Playwright E2E**: Passed against live FastAPI + Nuxt 3 + PostgreSQL.

## Limitations & Roadmap

- `LogisticRegression` risk model is calibrated on a small synthetic baseline dataset in `scoring.py`; production deployments should retrain on historical supplier outcomes.
- Celery worker requires an active Redis instance and separate worker process (`celery -A app.tasks.celery_app worker`).

## Documentation Index

- [Audit Report](docs/AUDIT_REPORT.md) | [Feature Matrix](docs/FEATURE_VERIFICATION_MATRIX.md) | [Defect Register](docs/DEFECT_REGISTER.md) | [Final Quality Report](docs/FINAL_QUALITY_REPORT.md)
- [API Contract](API.md) | [Database Design](DATABASE.md) | [System Design](SYSTEM_DESIGN.md) | [Security Audit](docs/SECURITY_AUDIT.md)

## Contribution Guidelines

Branch from `dev`, keep source files `<= 200` lines, and verify `pytest` and `nuxt build` before submitting changes.

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
