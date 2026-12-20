# Codebase Guide — VendorTrust: Supplier Reliability Intelligence (B02)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **33**

```text
.dockerignore
.env
.env.example
.gitignore
API.md
CHANGELOG.md
DATABASE.md
DECISIONS.md
DEPLOYMENT.md
DEVELOPMENT.md
PROJECT_STATUS.md
README.md
ROADMAP.md
SYSTEM_DESIGN.md
TESTING.md
docker-compose.yml
apps/api/requirements.txt
apps/api/app/main.py
apps/api/app/seed.py
apps/api/app/api/routes.py
apps/api/app/core/config.py
apps/api/app/core/database.py
apps/api/app/core/security.py
apps/api/app/models/entities.py
apps/api/app/schemas/dto.py
apps/api/app/services/scoring.py
apps/api/app/tasks/celery_app.py
apps/api/tests/test_vendortrust.py
apps/web/app.vue
apps/web/nuxt.config.ts
apps/web/package.json
apps/web/pnpm-lock.yaml
apps/web/pnpm-workspace.yaml
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- None detected in static file scan.
- **Test suites:**
- `apps/api/tests/test_vendortrust.py`

## 3. Dependency Management
- **Backend packages:** alembic, bcrypt, celery, email-validator, fastapi, httpx, pandas, passlib[bcrypt], psycopg[binary], pydantic-settings, pyjwt, pytest, redis, scikit-learn, sqlalchemy, uvicorn[standard]
- **Frontend packages:** @nuxtjs/tailwindcss, nuxt, typescript, vue, vue-router
