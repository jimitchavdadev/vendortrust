# VendorTrust — API Contract

Base URL: `http://localhost:5102/api` | OpenAPI: `http://localhost:5102/docs`

- `GET /api/health` — DB health check
- `POST /api/auth/login` — JWT login
- `GET /api/suppliers`, `POST /api/suppliers` — Supplier profiles
- `GET /api/suppliers/{id}/scorecard` — Live Pandas + scikit-learn scorecard
- `POST /api/suppliers/{id}/deliveries` — Log delivery & recompute score
- `POST /api/suppliers/{id}/prices` — Log price variance & recompute score
- `POST /api/suppliers/{id}/actions`, `PATCH /api/actions/{id}/review` — CAPA workflow
