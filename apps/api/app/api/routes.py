from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import create_access_token, get_current_user, require_roles, verify_password
from app.models.entities import CorrectiveAction, DeliveryRecord, PriceHistory, Supplier, User
from app.schemas.dto import (
    CorrectiveActionCreate,
    CorrectiveActionReview,
    DeliveryCreate,
    LoginRequest,
    PriceCreate,
    SupplierCreate,
)
from app.services.scoring import compute_supplier_scorecard

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "vendortrust-api"}


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {
        "access_token": create_access_token(user.id, user.role),
        "user": {"id": user.id, "email": user.email, "name": user.name, "role": user.role},
    }


@router.get("/suppliers")
def list_suppliers(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    suppliers = db.query(Supplier).order_by(Supplier.reliability_score.asc()).all()
    return [
        {
            "id": s.id,
            "code": s.code,
            "name": s.name,
            "category": s.category,
            "country": s.country,
            "compliance_verified": s.compliance_verified,
            "reliability_score": s.reliability_score,
            "risk_tier": s.risk_tier,
        }
        for s in suppliers
    ]


@router.post("/suppliers", status_code=201)
def create_supplier(payload: SupplierCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if db.query(Supplier).filter(Supplier.code == payload.code.upper()).first():
        raise HTTPException(status_code=409, detail="Supplier code already exists")
    sup = Supplier(
        code=payload.code.upper(),
        name=payload.name.strip(),
        category=payload.category.strip(),
        country=payload.country.strip(),
        contact_email=payload.contact_email,
        compliance_verified=payload.compliance_verified,
    )
    db.add(sup)
    db.commit()
    db.refresh(sup)
    return sup


@router.get("/suppliers/{supplier_id}/scorecard")
def get_scorecard(supplier_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    sup = db.get(Supplier, supplier_id)
    if not sup:
        raise HTTPException(status_code=404, detail="Supplier not found")
    metrics = compute_supplier_scorecard(sup, sup.deliveries, sup.prices)
    return {
        "supplier": {"id": sup.id, "code": sup.code, "name": sup.name, "category": sup.category},
        "metrics": metrics,
        "deliveries": [
            {"id": d.id, "po_reference": d.po_reference, "days_late": d.days_late, "units_received": d.units_received, "units_defective": d.units_defective}
            for d in sup.deliveries[-10:]
        ],
        "prices": [
            {"id": p.id, "item_sku": p.item_sku, "unit_price": p.unit_price, "baseline_price": p.baseline_price}
            for p in sup.prices[-10:]
        ],
        "actions": [
            {"id": a.id, "title": a.title, "severity": a.severity, "status": a.status, "owner_name": a.owner_name, "review_notes": a.review_notes}
            for a in sup.actions
        ],
    }


@router.post("/suppliers/{supplier_id}/deliveries", status_code=201)
def record_delivery(supplier_id: int, payload: DeliveryCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    sup = db.get(Supplier, supplier_id)
    if not sup:
        raise HTTPException(status_code=404, detail="Supplier not found")
    rec = DeliveryRecord(supplier_id=supplier_id, **payload.model_dump())
    db.add(rec)
    db.flush()
    metrics = compute_supplier_scorecard(sup, sup.deliveries, sup.prices)
    sup.reliability_score = metrics["reliability_score"]
    sup.risk_tier = metrics["risk_tier"]
    db.commit()
    return {"delivery_id": rec.id, "metrics": metrics}


@router.post("/suppliers/{supplier_id}/prices", status_code=201)
def record_price(supplier_id: int, payload: PriceCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    sup = db.get(Supplier, supplier_id)
    if not sup:
        raise HTTPException(status_code=404, detail="Supplier not found")
    rec = PriceHistory(supplier_id=supplier_id, **payload.model_dump())
    db.add(rec)
    db.flush()
    metrics = compute_supplier_scorecard(sup, sup.deliveries, sup.prices)
    sup.reliability_score = metrics["reliability_score"]
    sup.risk_tier = metrics["risk_tier"]
    db.commit()
    return {"price_id": rec.id, "metrics": metrics}


@router.post("/suppliers/{supplier_id}/actions", status_code=201)
def create_action(supplier_id: int, payload: CorrectiveActionCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    sup = db.get(Supplier, supplier_id)
    if not sup:
        raise HTTPException(status_code=404, detail="Supplier not found")
    action = CorrectiveAction(supplier_id=supplier_id, **payload.model_dump())
    db.add(action)
    db.commit()
    db.refresh(action)
    return action


@router.patch("/actions/{action_id}/review")
def review_action(
    action_id: int,
    payload: CorrectiveActionReview,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("LEAD_ANALYST", "ADMIN")),
):
    action = db.get(CorrectiveAction, action_id)
    if not action:
        raise HTTPException(status_code=404, detail="Corrective action not found")
    action.status = payload.status
    if payload.review_notes is not None:
        action.review_notes = payload.review_notes
    db.commit()
    db.refresh(action)
    return action
