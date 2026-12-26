# Feature Verification Matrix — VendorTrust (`B02`)

| Feature | Requirement | UI | Backend | Database | Tests | Result |
|---|---|---|---|---|---|---|
| JWT Auth & RBAC | Login & role-checked CAPA review | `app.vue` | `routes.py, security.py` | `User` | `test_vendortrust.py` | **Pass** |
| Supplier Profiles | List & create suppliers with unique code | `app.vue` | `routes.py` | `Supplier` | `test_vendortrust.py, live E2E` | **Pass** |
| ML Reliability Scoring | Pandas + LogisticRegression scorecard | `ScorecardPanel.vue` | `scoring.py` | `DeliveryRecord, PriceHistory` | `test_vendortrust.py` | **Pass** |
| CAPA Workflow | Open, verify, and close corrective actions | `ScorecardPanel.vue` | `routes.py` | `CorrectiveAction` | `test_vendortrust.py, live E2E` | **Pass** |
