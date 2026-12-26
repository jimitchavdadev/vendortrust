from pydantic import BaseModel, Field, model_validator


class LoginRequest(BaseModel):
    email: str = Field(min_length=3)
    password: str = Field(min_length=6)


class SupplierCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=160)
    category: str = Field(min_length=2, max_length=80)
    country: str = "US"
    contact_email: str | None = None
    compliance_verified: bool = True


class DeliveryCreate(BaseModel):
    po_reference: str = Field(min_length=2, max_length=64)
    days_late: int = Field(ge=0, le=365)
    units_received: int = Field(gt=0)
    units_defective: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_defects_lte_received(self) -> "DeliveryCreate":
        if self.units_defective > self.units_received:
            raise ValueError("units_defective cannot exceed units_received")
        return self


class PriceCreate(BaseModel):
    item_sku: str = Field(min_length=2, max_length=64)
    unit_price: float = Field(gt=0)
    baseline_price: float = Field(gt=0)


class CorrectiveActionCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    severity: str = Field(pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    owner_name: str = Field(min_length=2, max_length=120)


class CorrectiveActionReview(BaseModel):
    status: str = Field(pattern="^(IN_REVIEW|VERIFIED|CLOSED)$")
    review_notes: str | None = None
