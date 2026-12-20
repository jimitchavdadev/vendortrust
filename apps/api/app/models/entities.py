from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32), default="ANALYST")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Supplier(Base):
    __tablename__ = "suppliers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    category: Mapped[str] = mapped_column(String(80))
    country: Mapped[str] = mapped_column(String(80), default="US")
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    compliance_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    reliability_score: Mapped[float] = mapped_column(Float, default=100.0)
    risk_tier: Mapped[str] = mapped_column(String(24), default="LOW")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    deliveries: Mapped[list["DeliveryRecord"]] = relationship(back_populates="supplier", cascade="all, delete-orphan")
    prices: Mapped[list["PriceHistory"]] = relationship(back_populates="supplier", cascade="all, delete-orphan")
    actions: Mapped[list["CorrectiveAction"]] = relationship(back_populates="supplier", cascade="all, delete-orphan")


class DeliveryRecord(Base):
    __tablename__ = "delivery_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), index=True)
    po_reference: Mapped[str] = mapped_column(String(64))
    days_late: Mapped[int] = mapped_column(Integer, default=0)
    units_received: Mapped[int] = mapped_column(Integer, default=100)
    units_defective: Mapped[int] = mapped_column(Integer, default=0)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    supplier: Mapped["Supplier"] = relationship(back_populates="deliveries")


class PriceHistory(Base):
    __tablename__ = "price_history"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), index=True)
    item_sku: Mapped[str] = mapped_column(String(64))
    unit_price: Mapped[float] = mapped_column(Float)
    baseline_price: Mapped[float] = mapped_column(Float)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    supplier: Mapped["Supplier"] = relationship(back_populates="prices")


class CorrectiveAction(Base):
    __tablename__ = "corrective_actions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    severity: Mapped[str] = mapped_column(String(24), default="MEDIUM")
    status: Mapped[str] = mapped_column(String(32), default="OPEN")
    owner_name: Mapped[str] = mapped_column(String(120))
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    supplier: Mapped["Supplier"] = relationship(back_populates="actions")
