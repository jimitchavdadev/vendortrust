# Remediation Report — VendorTrust (`B02`)

## Changes Applied
- **VTR-001 (P1) — Fixed**: No RBAC enforcement on CAPA review endpoint -> Added `require_roles('LEAD_ANALYST', 'ADMIN')` dependency in `security.py` & `routes.py`.
- **VTR-002 (P2) — Fixed**: `DeliveryCreate` allowed `units_defective > units_received` -> Added Pydantic `@model_validator` enforcing `units_defective <= units_received`.
- **VTR-003 (P2) — Fixed**: UI lacked supplier creation, price logging, error alerts, and localStorage sign-out cleanup -> Added forms, `errorMsg` alert banner, `logout()`, and extracted `ScorecardPanel.vue`.
- **VTR-004 (P2) — Fixed**: `app.vue` exceeded 200-line guideline (289 lines) -> Extracted `ScorecardPanel.vue` and `composables/useVendorApi.ts`.

## Post-Remediation Regression Verification
- Pytest integration: 1/1 passed (`apps/api/tests/test_vendortrust.py`, expanded with RBAC, 422, 409, 404, price variance checks)
- Playwright live browser verification: passed (`VendorTrust E2E: OK`, login, supplier creation, delivery/price/CAPA lifecycle, reload, 390px mobile)
