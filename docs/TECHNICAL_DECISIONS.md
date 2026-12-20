# Technical Decisions — VendorTrust: Supplier Reliability Intelligence (B02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## Recorded Architectural & Implementation Decisions
# VendorTrust — Architecture Decisions

- **ADR-001**: FastAPI + SQLAlchemy 2.0 + Pandas/scikit-learn for native Python data science and ML risk scoring.
- **ADR-002**: Celery + Redis for asynchronous batch scorecard recalculation.
- **ADR-003**: Nuxt 3 + Vue 3 Composition API for reactive supplier scorecards.

- Local Docker networking uses `docker-compose.host.yml` alongside `docker-compose.yml` on hosts where bridge `veth` creation is restricted.
