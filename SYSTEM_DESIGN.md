# VendorTrust — System Design

1. **Nuxt 3 Frontend (`apps/web`)**: Reactive Vue 3 Composition API client communicating with FastAPI over REST/JSON with JWT Bearer auth.
2. **FastAPI Backend (`apps/api`)**: Modular routers, Pydantic v2 DTOs, SQLAlchemy 2.0 ORM, and `compute_supplier_scorecard` using Pandas + scikit-learn.
3. **Celery Worker (`app/tasks/celery_app.py`)**: Executes `vendortrust.recalculate_all_scorecards` via Redis broker.
