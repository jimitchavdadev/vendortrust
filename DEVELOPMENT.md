# VendorTrust — Development Guide

```bash
cp .env.example .env
cd apps/api
.venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --port 5102 --reload

# Separate terminal
cd apps/web
pnpm dev
```
Demo login: `analyst@vendortrust.local` / `Vendor123!`
