from __future__ import annotations

from enum import StrEnum


class AccountType(StrEnum):
    BROKER = "broker"
    MUTUAL_FUND_FOLIO = "mutual_fund_folio"
    DEMAT = "demat"
    ULIP_POLICY = "ulip_policy"
    BANK = "bank"
    PROPERTY = "property"
    CUSTOM = "custom"


class AssetClass(StrEnum):
    MUTUAL_FUND = "mutual_fund"
    STOCK = "stock"
    ETF = "etf"
    ULIP = "ulip"
    FIXED_INCOME = "fixed_income"
    REAL_ESTATE = "real_estate"
    GOLD = "gold"
    CASH = "cash"
    CUSTOM = "custom"


class TransactionType(StrEnum):
    BUY = "buy"
    SELL = "sell"
    SIP = "sip"
    SWP = "swp"
    STP = "stp"
    DIVIDEND = "dividend"
    INTEREST = "interest"
    PREMIUM = "premium"
    CHARGE = "charge"
    SWITCH_IN = "switch_in"
    SWITCH_OUT = "switch_out"
    BONUS = "bonus"
    SPLIT = "split"
    ADJUSTMENT = "adjustment"


class ImportStatus(StrEnum):
    CREATED = "created"
    PARSING = "parsing"
    REVIEW_REQUIRED = "review_required"
    COMMITTED = "committed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class PaymentStatus(StrEnum):
    UPCOMING = "upcoming"
    DUE = "due"
    PAID = "paid"
    FAILED = "failed"
    SKIPPED = "skipped"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class ProviderStatus(StrEnum):
    ENABLED = "enabled"
    DISABLED = "disabled"

