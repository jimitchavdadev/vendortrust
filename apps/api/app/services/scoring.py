import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from app.models.entities import DeliveryRecord, PriceHistory, Supplier

# Synthetic calibration dataset for supplier risk probability (on_time_rate, defect_rate, price_var)
_TRAIN_X = np.array([
    [0.98, 0.005, 0.01],
    [0.95, 0.010, 0.02],
    [0.90, 0.020, 0.03],
    [0.75, 0.045, 0.08],
    [0.65, 0.070, 0.12],
    [0.50, 0.100, 0.18],
])
_TRAIN_Y = np.array([0, 0, 0, 1, 1, 1])
_RISK_MODEL = LogisticRegression().fit(_TRAIN_X, _TRAIN_Y)


def compute_supplier_scorecard(
    supplier: Supplier,
    deliveries: list[DeliveryRecord],
    prices: list[PriceHistory],
) -> dict:
    if deliveries:
        df = pd.DataFrame([
            {
                "days_late": d.days_late,
                "received": d.units_received,
                "defective": min(d.units_defective, d.units_received),
            }
            for d in deliveries
        ])
        on_time_rate = float((df["days_late"] == 0).mean())
        avg_days_late = float(df["days_late"].mean())
        defect_rate = float(df["defective"].sum() / max(int(df["received"].sum()), 1))
    else:
        on_time_rate = 1.0
        avg_days_late = 0.0
        defect_rate = 0.0

    if prices:
        pdf = pd.DataFrame([
            {"variance": (p.unit_price - p.baseline_price) / max(p.baseline_price, 0.01)}
            for p in prices
        ])
        price_variance = float(pdf["variance"].mean())
    else:
        price_variance = 0.0

    compliance_bonus = 100.0 if supplier.compliance_verified else 60.0
    score = (
        0.40 * (on_time_rate * 100.0)
        + 0.30 * max(0.0, (1.0 - defect_rate * 10.0) * 100.0)
        + 0.15 * max(0.0, (1.0 - abs(price_variance) * 4.0) * 100.0)
        + 0.15 * compliance_bonus
    )
    score = round(max(0.0, min(100.0, score)), 2)

    risk_prob = float(_RISK_MODEL.predict_proba(np.array([[on_time_rate, defect_rate, abs(price_variance)]]))[0][1])
    risk_tier = "HIGH" if score < 70 or risk_prob >= 0.65 else ("MEDIUM" if score < 85 else "LOW")

    return {
        "reliability_score": score,
        "risk_tier": risk_tier,
        "risk_probability": round(risk_prob, 3),
        "on_time_rate": round(on_time_rate * 100.0, 1),
        "avg_days_late": round(avg_days_late, 2),
        "defect_rate_pct": round(defect_rate * 100.0, 2),
        "price_variance_pct": round(price_variance * 100.0, 2),
    }
