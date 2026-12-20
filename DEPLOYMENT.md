# VendorTrust — Deployment

- API: `uvicorn app.main:app --host 0.0.0.0 --port 5102`
- Worker: `celery -A app.tasks.celery_app worker --loglevel=info`
- Web: `pnpm build && node .output/server/index.mjs`
