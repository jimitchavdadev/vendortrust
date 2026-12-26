import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://vendortrust:vendortrust_dev@127.0.0.1:5432/vendortrust_test",
)

from app.core.database import Base, get_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.models.entities import User  # noqa: E402

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    db.add(User(email="qa@vendortrust.local", name="QA", password_hash=hash_password("Vendor123!"), role="LEAD_ANALYST"))
    db.commit()
    db.close()

    def override_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_supplier_scorecard_and_corrective_action_workflow(client: TestClient):
    assert client.get("/api/suppliers").status_code == 401

    login = client.post("/api/auth/login", json={"email": "qa@vendortrust.local", "password": "Vendor123!"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    sup = client.post(
        "/api/suppliers",
        headers=headers,
        json={"code": "SUP-TST", "name": "Test Foundry", "category": "Metals", "compliance_verified": True},
    )
    assert sup.status_code == 201
    sup_id = sup.json()["id"]

    d_res = client.post(
        f"/api/suppliers/{sup_id}/deliveries",
        headers=headers,
        json={"po_reference": "PO-101", "days_late": 5, "units_received": 100, "units_defective": 8},
    )
    assert d_res.status_code == 201
    assert d_res.json()["metrics"]["reliability_score"] < 80

    act = client.post(
        f"/api/suppliers/{sup_id}/actions",
        headers=headers,
        json={"title": "Audit QA gate", "severity": "HIGH", "owner_name": "QA"},
    )
    assert act.status_code == 201
    act_id = act.json()["id"]

    rev = client.patch(
        f"/api/actions/{act_id}/review",
        headers=headers,
        json={"status": "VERIFIED", "review_notes": "Passed"},
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "VERIFIED"

    # Reject defects exceeding received units
    bad_del = client.post(
        f"/api/suppliers/{sup_id}/deliveries",
        headers=headers,
        json={"po_reference": "PO-BAD", "days_late": 0, "units_received": 10, "units_defective": 15},
    )
    assert bad_del.status_code == 422

    # Price variance update & 404 handling
    price_res = client.post(
        f"/api/suppliers/{sup_id}/prices",
        headers=headers,
        json={"item_sku": "SKU-99", "unit_price": 120.0, "baseline_price": 100.0},
    )
    assert price_res.status_code == 201
    assert price_res.json()["metrics"]["price_variance_pct"] == 20.0

    assert client.get("/api/suppliers/999999/scorecard", headers=headers).status_code == 404
    assert client.post("/api/suppliers", headers=headers, json={"code": "SUP-TST", "name": "Dup", "category": "Metals"}).status_code == 409

    # RBAC: standard ANALYST cannot verify/close CAPA actions
    db = TestingSessionLocal()
    db.add(User(email="junior@vendortrust.local", name="Junior", password_hash=hash_password("Vendor123!"), role="ANALYST"))
    db.commit()
    db.close()
    j_login = client.post("/api/auth/login", json={"email": "junior@vendortrust.local", "password": "Vendor123!"})
    j_headers = {"Authorization": f"Bearer {j_login.json()['access_token']}"}
    assert client.patch(f"/api/actions/{act_id}/review", headers=j_headers, json={"status": "CLOSED"}).status_code == 403
