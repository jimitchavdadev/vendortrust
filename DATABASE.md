# VendorTrust — Database Design

- `users`: Analyst accounts with bcrypt password hashes.
- `suppliers`: Supplier profiles with cached `reliability_score` and `risk_tier`.
- `delivery_records`: PO delivery timeliness (`days_late`) and quality (`units_received`, `units_defective`).
- `price_history`: Unit price vs baseline price variance records.
- `corrective_actions`: CAPA items (`OPEN` -> `IN_REVIEW` -> `VERIFIED` -> `CLOSED`).
