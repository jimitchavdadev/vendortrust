from celery import Celery
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.entities import Supplier
from app.services.scoring import compute_supplier_scorecard

celery_app = Celery("vendortrust", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="vendortrust.recalculate_all_scorecards")
def recalculate_all_scorecards() -> dict:
    db = SessionLocal()
    try:
        suppliers = db.query(Supplier).all()
        for sup in suppliers:
            metrics = compute_supplier_scorecard(sup, sup.deliveries, sup.prices)
            sup.reliability_score = metrics["reliability_score"]
            sup.risk_tier = metrics["risk_tier"]
        db.commit()
        return {"recalculated": len(suppliers)}
    finally:
        db.close()
