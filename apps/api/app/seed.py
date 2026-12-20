from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.entities import CorrectiveAction, DeliveryRecord, PriceHistory, Supplier, User
from app.services.scoring import compute_supplier_scorecard


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("VendorTrust seed skipped.")
            return
        db.add(User(email="analyst@vendortrust.local", name="Nadia Chen", password_hash=hash_password("Vendor123!"), role="LEAD_ANALYST"))

        s1 = Supplier(code="SUP-PAC", name="Pacific Precision Metals", category="Raw Materials", country="US", compliance_verified=True)
        s2 = Supplier(code="SUP-APEX", name="Apex Packaging Systems", category="Packaging", country="CA", compliance_verified=True)
        s3 = Supplier(code="SUP-ORION", name="Orion Circuitry Ltd.", category="Electronics", country="TW", compliance_verified=False)
        db.add_all([s1, s2, s3])
        db.flush()

        db.add_all([
            DeliveryRecord(supplier_id=s1.id, po_reference="PO-901", days_late=0, units_received=500, units_defective=2),
            DeliveryRecord(supplier_id=s1.id, po_reference="PO-905", days_late=0, units_received=400, units_defective=1),
            DeliveryRecord(supplier_id=s2.id, po_reference="PO-910", days_late=4, units_received=300, units_defective=12),
            DeliveryRecord(supplier_id=s3.id, po_reference="PO-915", days_late=9, units_received=200, units_defective=18),
        ])
        db.add_all([
            PriceHistory(supplier_id=s1.id, item_sku="MTL-44", unit_price=12.40, baseline_price=12.20),
            PriceHistory(supplier_id=s3.id, item_sku="PCB-88", unit_price=29.50, baseline_price=24.00),
        ])
        db.add(CorrectiveAction(supplier_id=s3.id, title="Reduce PCB solder defect rate below 2%", severity="HIGH", status="OPEN", owner_name="Nadia Chen"))
        db.flush()

        for sup in [s1, s2, s3]:
            m = compute_supplier_scorecard(sup, sup.deliveries, sup.prices)
            sup.reliability_score = m["reliability_score"]
            sup.risk_tier = m["risk_tier"]

        db.commit()
        print("VendorTrust seed completed.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
