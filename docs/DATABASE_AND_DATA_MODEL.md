# Database and Data Model — VendorTrust: Supplier Reliability Intelligence (B02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: postgres:16-alpine, redis:7-alpine

## 2. Detected Entities / Tables
- `users`
- `suppliers`
- `delivery_records`
- `price_history`
- `corrective_actions`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    users {
        int id PK
    }
    suppliers {
        int id PK
    }
    delivery_records {
        int id PK
    }
    price_history {
        int id PK
    }
    corrective_actions {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
