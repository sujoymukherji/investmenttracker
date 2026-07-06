from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from investment_tracker.domain.enums import (
    AccountType,
    AssetClass,
    ImportStatus,
    PaymentStatus,
    TransactionType,
)


def new_id() -> UUID:
    return uuid4()


@dataclass(frozen=True)
class User:
    email: str
    timezone: str = "Asia/Kolkata"
    base_currency: str = "INR"
    id: UUID = field(default_factory=new_id)


@dataclass(frozen=True)
class Investor:
    user_id: UUID
    legal_name: str
    relationship: str
    pan_last4: str
    id: UUID = field(default_factory=new_id)
    residency: str = "IN"
    tax_profile: str = "individual"


@dataclass(frozen=True)
class Account:
    investor_id: UUID
    account_type: AccountType
    provider_name: str
    masked_reference: str
    id: UUID = field(default_factory=new_id)
    currency: str = "INR"
    status: str = "active"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Instrument:
    asset_class: AssetClass
    name: str
    id: UUID = field(default_factory=new_id)
    isin: str | None = None
    symbol: str | None = None
    exchange: str | None = None
    scheme_code: str | None = None
    sfin: str | None = None
    issuer: str | None = None
    status: str = "active"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Transaction:
    investor_id: UUID
    account_id: UUID
    instrument_id: UUID
    transaction_type: TransactionType
    trade_date: date
    quantity: Decimal
    unit_price: Decimal
    gross_amount: Decimal
    net_amount: Decimal
    id: UUID = field(default_factory=new_id)
    currency: str = "INR"
    source_record_id: UUID | None = None
    status: str = "committed"


@dataclass(frozen=True)
class Holding:
    investor_id: UUID
    account_id: UUID
    instrument_id: UUID
    quantity: Decimal
    cost_basis: Decimal
    market_value: Decimal
    price_date: date | None = None
    id: UUID = field(default_factory=new_id)
    realized_pnl: Decimal = Decimal("0")
    unrealized_pnl: Decimal = Decimal("0")
    calculation_run_id: UUID | None = None


@dataclass(frozen=True)
class TaxLot:
    acquisition_transaction_id: UUID
    open_quantity: Decimal
    unit_cost: Decimal
    acquisition_date: date
    id: UUID = field(default_factory=new_id)
    rule_version: str = "india-estimate-2026.1"


@dataclass(frozen=True)
class Document:
    owner_type: str
    owner_id: UUID
    category: str
    filename: str
    mime_type: str
    size_bytes: int
    checksum: str
    object_path: str
    id: UUID = field(default_factory=new_id)
    status: str = "stored"


@dataclass(frozen=True)
class ImportBatch:
    user_id: UUID
    source_type: str
    status: ImportStatus = ImportStatus.CREATED
    id: UUID = field(default_factory=new_id)
    document_id: UUID | None = None
    parser_key: str | None = None
    parser_version: str | None = None


@dataclass(frozen=True)
class PriceObservation:
    instrument_id: UUID
    provider_key: str
    price_type: str
    price_date: date
    value: Decimal
    id: UUID = field(default_factory=new_id)
    currency: str = "INR"
    quality_status: str = "ok"


@dataclass(frozen=True)
class PaymentSchedule:
    investor_id: UUID
    schedule_type: str
    amount: Decimal
    frequency: str
    start_date: date
    id: UUID = field(default_factory=new_id)
    instrument_id: UUID | None = None
    account_id: UUID | None = None
    end_date: date | None = None
    next_due_date: date | None = None
    grace_days: int = 0
    status: str = "active"


@dataclass(frozen=True)
class PaymentEvent:
    schedule_id: UUID
    expected_date: date
    expected_amount: Decimal
    status: PaymentStatus = PaymentStatus.UPCOMING
    id: UUID = field(default_factory=new_id)
    paid_date: date | None = None
    paid_amount: Decimal | None = None
    linked_transaction_id: UUID | None = None


@dataclass(frozen=True)
class ResearchObservation:
    source_key: str
    subject_type: str
    subject_id: UUID
    metric_key: str
    value: dict[str, Any]
    observed_at: datetime
    id: UUID = field(default_factory=new_id)
    confidence: Decimal = Decimal("1.0")
    source_url: str | None = None


@dataclass(frozen=True)
class RecommendationRun:
    user_id: UUID
    mode: str
    as_of_date: date
    confidence: Decimal
    id: UUID = field(default_factory=new_id)
    status: str = "completed"
    assumptions: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AuditEvent:
    event_type: str
    entity_type: str
    entity_id: UUID | None = None
    user_id: UUID | None = None
    id: UUID = field(default_factory=new_id)
    created_at: datetime = field(default_factory=datetime.utcnow)
    details: dict[str, Any] = field(default_factory=dict)

