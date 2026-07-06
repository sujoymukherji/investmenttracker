from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

from investment_tracker.privacy import validate_pan


class ProfileModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class InvestorProfileInput(ProfileModel):
    legal_name: str = Field(min_length=1)
    pan: str = Field(min_length=10, max_length=16)
    relationship: str = Field(min_length=1)
    date_of_birth: date | None = None
    residency: str = "IN"
    tax_profile: str = "individual"
    metadata_json: dict[str, Any] | None = None

    @field_validator("pan")
    @classmethod
    def pan_must_be_valid(cls, value: str) -> str:
        return validate_pan(value)


class UserRegistrationRequest(ProfileModel):
    profile_name: str = Field(min_length=1, max_length=120)
    timezone: str = "Asia/Kolkata"
    base_currency: str = "INR"
    primary_investor: InvestorProfileInput
    family_members: list[InvestorProfileInput] = Field(default_factory=list)


class FamilyMemberCreate(ProfileModel):
    member: InvestorProfileInput


class InvestorProfileUpdate(ProfileModel):
    legal_name: str | None = None
    pan: str | None = Field(default=None, min_length=10, max_length=16)
    relationship: str | None = None
    date_of_birth: date | None = None
    residency: str | None = None
    tax_profile: str | None = None
    status: str | None = None
    metadata_json: dict[str, Any] | None = None

    @field_validator("pan")
    @classmethod
    def optional_pan_must_be_valid(cls, value: str | None) -> str | None:
        return validate_pan(value) if value else value


class InvestorProfileRead(ProfileModel):
    id: str
    user_id: str
    legal_name: str
    relationship: str
    pan_last4: str | None = None
    date_of_birth: date | None = None
    residency: str
    tax_profile: str
    status: str
    metadata_json: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class UserProfileRead(ProfileModel):
    id: str
    profile_name: str
    timezone: str
    base_currency: str
    status: str
    created_at: datetime
    updated_at: datetime
    investors: list[InvestorProfileRead]


class UserProfileSummary(ProfileModel):
    id: str
    profile_name: str
    investor_count: int


class InvestmentCreate(ProfileModel):
    investor_id: str
    asset_class: str
    name: str = Field(min_length=1)
    account_type: str = "custom"
    provider_name: str | None = None
    masked_reference: str | None = None
    symbol: str | None = None
    exchange: str | None = None
    isin: str | None = None
    scheme_code: str | None = None
    sfin: str | None = None
    invested_amount: Decimal = Decimal("0")
    current_value: Decimal = Decimal("0")
    quantity: Decimal = Decimal("1")
    purchase_date: date | None = None


class PortfolioInvestmentRead(ProfileModel):
    instrument_id: str
    instrument_name: str
    asset_class: str
    investor_id: str
    investor_name: str
    account_id: str | None = None
    account_label: str | None = None
    invested_amount: Decimal
    current_value: Decimal
    unrealized_pnl: Decimal
    transaction_count: int


class PortfolioSummaryRead(ProfileModel):
    user_id: str
    profile_name: str
    total_invested: Decimal
    total_current_value: Decimal
    total_unrealized_pnl: Decimal
    investments: list[PortfolioInvestmentRead]


def request_id() -> str:
    return str(uuid4())
