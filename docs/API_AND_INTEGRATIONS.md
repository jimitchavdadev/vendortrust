# API and Integrations — VendorTrust: Supplier Reliability Intelligence (B02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. API Architecture
JSON-over-HTTP REST API serving the frontend application and automated test clients.

## 2. Detected Endpoints
- `GET /health`
- `POST /auth/login`
- `GET /suppliers`
- `POST /suppliers`
- `GET /suppliers/{supplier_id}/scorecard`
- `POST /suppliers/{supplier_id}/deliveries`
- `POST /suppliers/{supplier_id}/prices`
- `POST /suppliers/{supplier_id}/actions`
- `PATCH /actions/{action_id}/review`

## 3. Validation & Error Responses
- Malformed JSON or missing required parameters return `400 Bad Request` or `422 Unprocessable Entity`.
- Missing resources return `404 Not Found`.
