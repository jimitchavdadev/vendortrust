# Defect Register — VendorTrust (`B02`)

| ID | Priority | Description | Remediation | Final Status |
|---|---|---|---|---|
| VTR-001 | P1 | No RBAC enforcement on CAPA review endpoint | Added `require_roles('LEAD_ANALYST', 'ADMIN')` dependency in `security.py` & `routes.py` | **Fixed** |
| VTR-002 | P2 | `DeliveryCreate` allowed `units_defective > units_received` | Added Pydantic `@model_validator` enforcing `units_defective <= units_received` | **Fixed** |
| VTR-003 | P2 | UI lacked supplier creation, price logging, error alerts, and localStorage sign-out cleanup | Added forms, `errorMsg` alert banner, `logout()`, and extracted `ScorecardPanel.vue` | **Fixed** |
| VTR-004 | P2 | `app.vue` exceeded 200-line guideline (289 lines) | Extracted `ScorecardPanel.vue` and `composables/useVendorApi.ts` | **Fixed** |
