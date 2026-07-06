from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class UserCreate(ApiModel):
    email: str
    timezone: str = "Asia/Kolkata"
    base_currency: str = "INR"
    status: str = "active"
    preferences_json: dict[str, Any] | None = None


class UserUpdate(ApiModel):
    email: str | None = None
    timezone: str | None = None
    base_currency: str | None = None
    status: str | None = None
    preferences_json: dict[str, Any] | None = None


class UserRead(UserCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class InvestorCreate(ApiModel):
    user_id: str
    pan_fingerprint: str | None = None
    pan_ciphertext: str | None = None
    pan_last4: str | None = None
    legal_name: str
    relationship: str
    date_of_birth: date | None = None
    residency: str = "IN"
    tax_profile: str = "individual"
    status: str = "active"
    metadata_json: dict[str, Any] | None = None


class InvestorUpdate(ApiModel):
    pan_fingerprint: str | None = None
    pan_ciphertext: str | None = None
    pan_last4: str | None = None
    legal_name: str | None = None
    relationship: str | None = None
    date_of_birth: date | None = None
    residency: str | None = None
    tax_profile: str | None = None
    status: str | None = None
    metadata_json: dict[str, Any] | None = None


class InvestorRead(InvestorCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class AccountCreate(ApiModel):
    investor_id: str
    account_type: str
    provider_name: str | None = None
    masked_reference: str | None = None
    currency: str = "INR"
    status: str = "active"
    metadata_json: dict[str, Any] | None = None


class AccountUpdate(ApiModel):
    account_type: str | None = None
    provider_name: str | None = None
    masked_reference: str | None = None
    currency: str | None = None
    status: str | None = None
    metadata_json: dict[str, Any] | None = None


class AccountRead(AccountCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class InstrumentCreate(ApiModel):
    asset_class: str
    name: str
    isin: str | None = None
    symbol: str | None = None
    exchange: str | None = None
    scheme_code: str | None = None
    sfin: str | None = None
    issuer: str | None = None
    status: str = "active"
    metadata_json: dict[str, Any] | None = None


class InstrumentUpdate(ApiModel):
    asset_class: str | None = None
    name: str | None = None
    isin: str | None = None
    symbol: str | None = None
    exchange: str | None = None
    scheme_code: str | None = None
    sfin: str | None = None
    issuer: str | None = None
    status: str | None = None
    metadata_json: dict[str, Any] | None = None


class InstrumentRead(InstrumentCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class TransactionCreate(ApiModel):
    investor_id: str
    account_id: str
    instrument_id: str
    transaction_type: str
    trade_date: date
    settle_date: date | None = None
    quantity: Decimal = Decimal("0")
    unit_price: Decimal = Decimal("0")
    gross_amount: Decimal = Decimal("0")
    net_amount: Decimal = Decimal("0")
    currency: str = "INR"
    source_record_id: str | None = None
    status: str = "committed"
    metadata_json: dict[str, Any] | None = None


class TransactionUpdate(ApiModel):
    transaction_type: str | None = None
    trade_date: date | None = None
    settle_date: date | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    gross_amount: Decimal | None = None
    net_amount: Decimal | None = None
    currency: str | None = None
    status: str | None = None
    metadata_json: dict[str, Any] | None = None


class TransactionRead(TransactionCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class DocumentCreate(ApiModel):
    owner_type: str
    owner_id: str | None = None
    category: str
    filename: str
    mime_type: str
    size_bytes: int
    checksum: str
    object_path: str
    encrypted: bool = False
    status: str = "stored"
    retention_until: date | None = None
    metadata_json: dict[str, Any] | None = None


class DocumentUpdate(ApiModel):
    owner_type: str | None = None
    owner_id: str | None = None
    category: str | None = None
    filename: str | None = None
    mime_type: str | None = None
    size_bytes: int | None = None
    checksum: str | None = None
    object_path: str | None = None
    encrypted: bool | None = None
    status: str | None = None
    retention_until: date | None = None
    metadata_json: dict[str, Any] | None = None


class DocumentRead(DocumentCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class ImportBatchCreate(ApiModel):
    user_id: str
    source_type: str
    document_id: str | None = None
    parser_key: str | None = None
    parser_version: str | None = None
    status: str = "created"
    totals_json: dict[str, Any] | None = None
    error_message: str | None = None


class ImportBatchUpdate(ApiModel):
    document_id: str | None = None
    parser_key: str | None = None
    parser_version: str | None = None
    status: str | None = None
    totals_json: dict[str, Any] | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class ImportBatchRead(ImportBatchCreate):
    id: str
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class PriceObservationCreate(ApiModel):
    instrument_id: str
    provider_id: str | None = None
    provider_key: str
    price_type: str
    price_date: date
    value: Decimal
    currency: str = "INR"
    quality_status: str = "ok"
    raw_ref: str | None = None
    metadata_json: dict[str, Any] | None = None


class PriceObservationUpdate(ApiModel):
    provider_id: str | None = None
    provider_key: str | None = None
    price_type: str | None = None
    price_date: date | None = None
    value: Decimal | None = None
    currency: str | None = None
    quality_status: str | None = None
    raw_ref: str | None = None
    metadata_json: dict[str, Any] | None = None


class PriceObservationRead(PriceObservationCreate):
    id: str
    retrieved_at: datetime


class PaymentScheduleCreate(ApiModel):
    investor_id: str
    account_id: str | None = None
    instrument_id: str | None = None
    schedule_type: str
    amount: Decimal
    frequency: str
    start_date: date
    end_date: date | None = None
    next_due_date: date | None = None
    grace_days: int = 0
    status: str = "active"
    reminder_config_json: dict[str, Any] | None = None
    metadata_json: dict[str, Any] | None = None


class PaymentScheduleUpdate(ApiModel):
    account_id: str | None = None
    instrument_id: str | None = None
    schedule_type: str | None = None
    amount: Decimal | None = None
    frequency: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    next_due_date: date | None = None
    grace_days: int | None = None
    status: str | None = None
    reminder_config_json: dict[str, Any] | None = None
    metadata_json: dict[str, Any] | None = None


class PaymentScheduleRead(PaymentScheduleCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class PaymentEventCreate(ApiModel):
    schedule_id: str
    expected_date: date
    expected_amount: Decimal
    paid_date: date | None = None
    paid_amount: Decimal | None = None
    status: str = "upcoming"
    linked_transaction_id: str | None = None


class PaymentEventUpdate(ApiModel):
    expected_date: date | None = None
    expected_amount: Decimal | None = None
    paid_date: date | None = None
    paid_amount: Decimal | None = None
    status: str | None = None
    linked_transaction_id: str | None = None


class PaymentEventRead(PaymentEventCreate):
    id: str
    created_at: datetime
    updated_at: datetime


class ResearchObservationCreate(ApiModel):
    source_id: str | None = None
    source_key: str
    subject_type: str
    subject_id: str
    metric_key: str
    value_json: dict[str, Any]
    observed_at: datetime
    confidence: Decimal = Field(default=Decimal("1"), ge=Decimal("0"), le=Decimal("1"))
    source_url: str | None = None
    raw_ref: str | None = None
    usage_note: str | None = None


class ResearchObservationUpdate(ApiModel):
    source_id: str | None = None
    source_key: str | None = None
    metric_key: str | None = None
    value_json: dict[str, Any] | None = None
    observed_at: datetime | None = None
    confidence: Decimal | None = None
    source_url: str | None = None
    raw_ref: str | None = None
    usage_note: str | None = None


class ResearchObservationRead(ResearchObservationCreate):
    id: str
    retrieved_at: datetime


class RecommendationRunCreate(ApiModel):
    user_id: str
    mode: str
    as_of_date: date
    inputs_json: dict[str, Any] | None = None
    assumptions_json: dict[str, Any] | None = None
    confidence: Decimal | None = None
    status: str = "completed"
    calculation_version: str = "recommendation-0.1"


class RecommendationRunUpdate(ApiModel):
    mode: str | None = None
    as_of_date: date | None = None
    inputs_json: dict[str, Any] | None = None
    assumptions_json: dict[str, Any] | None = None
    confidence: Decimal | None = None
    status: str | None = None
    calculation_version: str | None = None


class RecommendationRunRead(RecommendationRunCreate):
    id: str
    created_at: datetime
