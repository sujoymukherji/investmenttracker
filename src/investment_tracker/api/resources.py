from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from investment_tracker.api import schemas
from investment_tracker.db.repository import ResourceSpec


@dataclass(frozen=True)
class ApiResource:
    path: str
    tag: str
    spec: ResourceSpec
    create_model: type[BaseModel]
    update_model: type[BaseModel]
    read_model: type[BaseModel]


def timestamps() -> tuple[str, str]:
    return ("created_at", "updated_at")


RESOURCES: tuple[ApiResource, ...] = (
    ApiResource(
        path="/users",
        tag="users",
        spec=ResourceSpec(
            name="user",
            table="users",
            create_columns=("email", "timezone", "base_currency", "status", "preferences_json"),
            update_columns=("email", "timezone", "base_currency", "status", "preferences_json"),
            read_columns=("id", "email", "timezone", "base_currency", "status", "preferences_json", *timestamps()),
        ),
        create_model=schemas.UserCreate,
        update_model=schemas.UserUpdate,
        read_model=schemas.UserRead,
    ),
    ApiResource(
        path="/investors",
        tag="investors",
        spec=ResourceSpec(
            name="investor",
            table="investors",
            create_columns=(
                "user_id",
                "pan_fingerprint",
                "pan_ciphertext",
                "pan_last4",
                "legal_name",
                "relationship",
                "date_of_birth",
                "residency",
                "tax_profile",
                "status",
                "metadata_json",
            ),
            update_columns=(
                "pan_fingerprint",
                "pan_ciphertext",
                "pan_last4",
                "legal_name",
                "relationship",
                "date_of_birth",
                "residency",
                "tax_profile",
                "status",
                "metadata_json",
            ),
            read_columns=(
                "id",
                "user_id",
                "pan_fingerprint",
                "pan_ciphertext",
                "pan_last4",
                "legal_name",
                "relationship",
                "date_of_birth",
                "residency",
                "tax_profile",
                "status",
                "metadata_json",
                *timestamps(),
            ),
        ),
        create_model=schemas.InvestorCreate,
        update_model=schemas.InvestorUpdate,
        read_model=schemas.InvestorRead,
    ),
    ApiResource(
        path="/accounts",
        tag="accounts",
        spec=ResourceSpec(
            name="account",
            table="accounts",
            create_columns=("investor_id", "account_type", "provider_name", "masked_reference", "currency", "status", "metadata_json"),
            update_columns=("account_type", "provider_name", "masked_reference", "currency", "status", "metadata_json"),
            read_columns=("id", "investor_id", "account_type", "provider_name", "masked_reference", "currency", "status", "metadata_json", *timestamps()),
        ),
        create_model=schemas.AccountCreate,
        update_model=schemas.AccountUpdate,
        read_model=schemas.AccountRead,
    ),
    ApiResource(
        path="/instruments",
        tag="instruments",
        spec=ResourceSpec(
            name="instrument",
            table="instruments",
            create_columns=("asset_class", "name", "isin", "symbol", "exchange", "scheme_code", "sfin", "issuer", "status", "metadata_json"),
            update_columns=("asset_class", "name", "isin", "symbol", "exchange", "scheme_code", "sfin", "issuer", "status", "metadata_json"),
            read_columns=("id", "asset_class", "name", "isin", "symbol", "exchange", "scheme_code", "sfin", "issuer", "status", "metadata_json", *timestamps()),
        ),
        create_model=schemas.InstrumentCreate,
        update_model=schemas.InstrumentUpdate,
        read_model=schemas.InstrumentRead,
    ),
    ApiResource(
        path="/transactions",
        tag="transactions",
        spec=ResourceSpec(
            name="transaction",
            table="transactions",
            create_columns=(
                "investor_id",
                "account_id",
                "instrument_id",
                "transaction_type",
                "trade_date",
                "settle_date",
                "quantity",
                "unit_price",
                "gross_amount",
                "net_amount",
                "currency",
                "source_record_id",
                "status",
                "metadata_json",
            ),
            update_columns=(
                "transaction_type",
                "trade_date",
                "settle_date",
                "quantity",
                "unit_price",
                "gross_amount",
                "net_amount",
                "currency",
                "status",
                "metadata_json",
            ),
            read_columns=(
                "id",
                "investor_id",
                "account_id",
                "instrument_id",
                "transaction_type",
                "trade_date",
                "settle_date",
                "quantity",
                "unit_price",
                "gross_amount",
                "net_amount",
                "currency",
                "source_record_id",
                "status",
                "metadata_json",
                *timestamps(),
            ),
        ),
        create_model=schemas.TransactionCreate,
        update_model=schemas.TransactionUpdate,
        read_model=schemas.TransactionRead,
    ),
    ApiResource(
        path="/documents",
        tag="documents",
        spec=ResourceSpec(
            name="document",
            table="documents",
            create_columns=("owner_type", "owner_id", "category", "filename", "mime_type", "size_bytes", "checksum", "object_path", "encrypted", "status", "retention_until", "metadata_json"),
            update_columns=("owner_type", "owner_id", "category", "filename", "mime_type", "size_bytes", "checksum", "object_path", "encrypted", "status", "retention_until", "metadata_json"),
            read_columns=("id", "owner_type", "owner_id", "category", "filename", "mime_type", "size_bytes", "checksum", "object_path", "encrypted", "status", "retention_until", "metadata_json", *timestamps()),
        ),
        create_model=schemas.DocumentCreate,
        update_model=schemas.DocumentUpdate,
        read_model=schemas.DocumentRead,
    ),
    ApiResource(
        path="/import-batches",
        tag="import-batches",
        spec=ResourceSpec(
            name="import batch",
            table="import_batches",
            create_columns=("user_id", "source_type", "document_id", "parser_key", "parser_version", "status", "totals_json", "error_message"),
            update_columns=("document_id", "parser_key", "parser_version", "status", "totals_json", "error_message", "started_at", "completed_at"),
            read_columns=("id", "user_id", "source_type", "document_id", "parser_key", "parser_version", "status", "totals_json", "error_message", "started_at", "completed_at", *timestamps()),
        ),
        create_model=schemas.ImportBatchCreate,
        update_model=schemas.ImportBatchUpdate,
        read_model=schemas.ImportBatchRead,
    ),
    ApiResource(
        path="/price-observations",
        tag="price-observations",
        spec=ResourceSpec(
            name="price observation",
            table="price_observations",
            create_columns=("instrument_id", "provider_id", "provider_key", "price_type", "price_date", "value", "currency", "quality_status", "raw_ref", "metadata_json"),
            update_columns=("provider_id", "provider_key", "price_type", "price_date", "value", "currency", "quality_status", "raw_ref", "metadata_json"),
            read_columns=("id", "instrument_id", "provider_id", "provider_key", "price_type", "price_date", "value", "currency", "retrieved_at", "quality_status", "raw_ref", "metadata_json"),
            default_order="retrieved_at DESC",
        ),
        create_model=schemas.PriceObservationCreate,
        update_model=schemas.PriceObservationUpdate,
        read_model=schemas.PriceObservationRead,
    ),
    ApiResource(
        path="/payment-schedules",
        tag="payment-schedules",
        spec=ResourceSpec(
            name="payment schedule",
            table="payment_schedules",
            create_columns=("investor_id", "account_id", "instrument_id", "schedule_type", "amount", "frequency", "start_date", "end_date", "next_due_date", "grace_days", "status", "reminder_config_json", "metadata_json"),
            update_columns=("account_id", "instrument_id", "schedule_type", "amount", "frequency", "start_date", "end_date", "next_due_date", "grace_days", "status", "reminder_config_json", "metadata_json"),
            read_columns=("id", "investor_id", "account_id", "instrument_id", "schedule_type", "amount", "frequency", "start_date", "end_date", "next_due_date", "grace_days", "status", "reminder_config_json", "metadata_json", *timestamps()),
        ),
        create_model=schemas.PaymentScheduleCreate,
        update_model=schemas.PaymentScheduleUpdate,
        read_model=schemas.PaymentScheduleRead,
    ),
    ApiResource(
        path="/payment-events",
        tag="payment-events",
        spec=ResourceSpec(
            name="payment event",
            table="payment_events",
            create_columns=("schedule_id", "expected_date", "expected_amount", "paid_date", "paid_amount", "status", "linked_transaction_id"),
            update_columns=("expected_date", "expected_amount", "paid_date", "paid_amount", "status", "linked_transaction_id"),
            read_columns=("id", "schedule_id", "expected_date", "expected_amount", "paid_date", "paid_amount", "status", "linked_transaction_id", *timestamps()),
        ),
        create_model=schemas.PaymentEventCreate,
        update_model=schemas.PaymentEventUpdate,
        read_model=schemas.PaymentEventRead,
    ),
    ApiResource(
        path="/research-observations",
        tag="research-observations",
        spec=ResourceSpec(
            name="research observation",
            table="research_observations",
            create_columns=("source_id", "source_key", "subject_type", "subject_id", "metric_key", "value_json", "observed_at", "confidence", "source_url", "raw_ref", "usage_note"),
            update_columns=("source_id", "source_key", "metric_key", "value_json", "observed_at", "confidence", "source_url", "raw_ref", "usage_note"),
            read_columns=("id", "source_id", "source_key", "subject_type", "subject_id", "metric_key", "value_json", "observed_at", "retrieved_at", "confidence", "source_url", "raw_ref", "usage_note"),
            default_order="retrieved_at DESC",
        ),
        create_model=schemas.ResearchObservationCreate,
        update_model=schemas.ResearchObservationUpdate,
        read_model=schemas.ResearchObservationRead,
    ),
    ApiResource(
        path="/recommendation-runs",
        tag="recommendation-runs",
        spec=ResourceSpec(
            name="recommendation run",
            table="recommendation_runs",
            create_columns=("user_id", "mode", "as_of_date", "inputs_json", "assumptions_json", "confidence", "status", "calculation_version"),
            update_columns=("mode", "as_of_date", "inputs_json", "assumptions_json", "confidence", "status", "calculation_version"),
            read_columns=("id", "user_id", "mode", "as_of_date", "inputs_json", "assumptions_json", "confidence", "status", "calculation_version", "created_at"),
        ),
        create_model=schemas.RecommendationRunCreate,
        update_model=schemas.RecommendationRunUpdate,
        read_model=schemas.RecommendationRunRead,
    ),
)

