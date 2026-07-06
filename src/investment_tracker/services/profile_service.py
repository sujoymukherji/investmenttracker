from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import uuid4

import duckdb

from investment_tracker.api.errors import ApiError
from investment_tracker.api.profile_schemas import (
    InvestmentCreate,
    InvestorProfileInput,
    InvestorProfileUpdate,
    UserRegistrationRequest,
)
from investment_tracker.config import AppConfig
from investment_tracker.db import DuckDbStore
from investment_tracker.db.repository import from_db_value, to_db_value
from investment_tracker.privacy import pan_fingerprint, pan_last4


USER_COLUMNS = ("id", "profile_name", "timezone", "base_currency", "status", "created_at", "updated_at")
INVESTOR_COLUMNS = (
    "id",
    "user_id",
    "pan_last4",
    "legal_name",
    "relationship",
    "date_of_birth",
    "residency",
    "tax_profile",
    "status",
    "metadata_json",
    "created_at",
    "updated_at",
)


class ProfileService:
    def __init__(self, store: DuckDbStore, config: AppConfig) -> None:
        self.store = store
        self.config = config

    @property
    def connection(self) -> duckdb.DuckDBPyConnection:
        return self.store.connection

    def register_user(self, request: UserRegistrationRequest) -> dict[str, Any]:
        user_id = str(uuid4())
        investors = [request.primary_investor, *request.family_members]
        fingerprints = [pan_fingerprint(member.pan, self.config.pii_fingerprint_key) for member in investors]
        if len(set(fingerprints)) != len(fingerprints):
            raise ApiError(409, "DUPLICATE_PAN", "Registration request contains duplicate PAN values")

        self.connection.execute("BEGIN TRANSACTION")
        try:
            self.connection.execute(
                """
                INSERT INTO users (id, email, profile_name, timezone, base_currency, status)
                VALUES (?, ?, ?, ?, ?, 'active')
                """,
                [
                    user_id,
                    f"local-{user_id}@profile.invalid",
                    request.profile_name,
                    request.timezone,
                    request.base_currency,
                ],
            )
            for member, fingerprint in zip(investors, fingerprints, strict=True):
                self._insert_investor(user_id, member, fingerprint)
            self.connection.execute("COMMIT")
        except duckdb.ConstraintException as exc:
            self.connection.execute("ROLLBACK")
            raise ApiError(409, "REGISTRATION_CONFLICT", "User or PAN already exists", {"detail": str(exc)}) from exc
        except Exception:
            self.connection.execute("ROLLBACK")
            raise
        return self.get_profile(user_id)

    def list_profiles(self) -> list[dict[str, Any]]:
        rows = self.connection.execute(
            """
            SELECT
                u.id,
                COALESCE(u.profile_name, u.email) AS profile_name,
                COUNT(i.id) AS investor_count
            FROM users u
            LEFT JOIN investors i ON i.user_id = u.id
            GROUP BY u.id, COALESCE(u.profile_name, u.email), u.created_at
            ORDER BY u.created_at DESC
            """
        ).fetchall()
        return [
            {"id": row[0], "profile_name": row[1], "investor_count": row[2]}
            for row in rows
        ]

    def get_profile(self, user_id: str) -> dict[str, Any]:
        user_row = self.connection.execute(
            f"SELECT {', '.join(USER_COLUMNS)} FROM users WHERE id = ?",
            [user_id],
        ).fetchone()
        if user_row is None:
            raise ApiError(404, "NOT_FOUND", "User profile not found", {"id": user_id})
        user = self._row_dict(USER_COLUMNS, user_row)
        investor_rows = self.connection.execute(
            f"""
            SELECT {', '.join(INVESTOR_COLUMNS)}
            FROM investors
            WHERE user_id = ?
            ORDER BY CASE WHEN relationship = 'self' THEN 0 ELSE 1 END, created_at
            """,
            [user_id],
        ).fetchall()
        user["investors"] = [self._row_dict(INVESTOR_COLUMNS, row) for row in investor_rows]
        return user

    def portfolio_summary(self, user_id: str) -> dict[str, Any]:
        profile = self.get_profile(user_id)
        rows = self.connection.execute(
            """
            WITH scoped_investors AS (
                SELECT id, legal_name
                FROM investors
                WHERE user_id = ?
            ),
            tx AS (
                SELECT
                    t.investor_id,
                    t.account_id,
                    t.instrument_id,
                    COUNT(*) AS transaction_count,
                    SUM(CASE WHEN t.transaction_type IN ('buy', 'sip', 'premium') THEN t.net_amount ELSE 0 END) AS invested_amount,
                    SUM(CASE WHEN t.transaction_type IN ('sell', 'switch_out') THEN t.net_amount ELSE 0 END) AS exit_amount
                FROM transactions t
                JOIN scoped_investors si ON si.id = t.investor_id
                GROUP BY t.investor_id, t.account_id, t.instrument_id
            ),
            latest_price AS (
                SELECT instrument_id, value
                FROM (
                    SELECT
                        instrument_id,
                        value,
                        row_number() OVER (PARTITION BY instrument_id ORDER BY price_date DESC, retrieved_at DESC) AS rn
                    FROM price_observations
                )
                WHERE rn = 1
            )
            SELECT
                i.id AS instrument_id,
                i.name AS instrument_name,
                i.asset_class,
                si.id AS investor_id,
                si.legal_name AS investor_name,
                a.id AS account_id,
                COALESCE(a.provider_name, a.account_type) AS account_label,
                COALESCE(tx.invested_amount, 0) - COALESCE(tx.exit_amount, 0) AS invested_amount,
                COALESCE(lp.value, COALESCE(tx.invested_amount, 0) - COALESCE(tx.exit_amount, 0)) AS current_value,
                COALESCE(tx.transaction_count, 0) AS transaction_count
            FROM tx
            JOIN instruments i ON i.id = tx.instrument_id
            JOIN scoped_investors si ON si.id = tx.investor_id
            LEFT JOIN accounts a ON a.id = tx.account_id
            LEFT JOIN latest_price lp ON lp.instrument_id = i.id
            ORDER BY i.asset_class, i.name
            """,
            [user_id],
        ).fetchall()
        investments: list[dict[str, Any]] = []
        total_invested = Decimal("0")
        total_current = Decimal("0")
        for row in rows:
            invested = Decimal(str(row[7] or 0))
            current = Decimal(str(row[8] or 0))
            total_invested += invested
            total_current += current
            investments.append(
                {
                    "instrument_id": row[0],
                    "instrument_name": row[1],
                    "asset_class": row[2],
                    "investor_id": row[3],
                    "investor_name": row[4],
                    "account_id": row[5],
                    "account_label": row[6],
                    "invested_amount": invested,
                    "current_value": current,
                    "unrealized_pnl": current - invested,
                    "transaction_count": row[9],
                }
            )
        return {
            "user_id": user_id,
            "profile_name": profile["profile_name"],
            "total_invested": total_invested,
            "total_current_value": total_current,
            "total_unrealized_pnl": total_current - total_invested,
            "investments": investments,
        }

    def add_investment(self, user_id: str, request: InvestmentCreate) -> dict[str, Any]:
        self._ensure_user(user_id)
        investor = self.get_investor(request.investor_id)
        if investor["user_id"] != user_id:
            raise ApiError(400, "INVALID_INVESTOR", "Investor does not belong to selected profile")
        instrument_id = str(uuid4())
        account_id = str(uuid4())
        transaction_id = str(uuid4())
        price_id = str(uuid4())
        trade_date = request.purchase_date or date.today()
        quantity = request.quantity if request.quantity != 0 else Decimal("1")
        unit_price = request.invested_amount / quantity if quantity else Decimal("0")
        current_value = request.current_value if request.current_value else request.invested_amount
        self.connection.execute("BEGIN TRANSACTION")
        try:
            self.connection.execute(
                """
                INSERT INTO instruments (
                    id, asset_class, name, isin, symbol, exchange, scheme_code, sfin, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')
                """,
                [
                    instrument_id,
                    request.asset_class,
                    request.name,
                    request.isin,
                    request.symbol,
                    request.exchange,
                    request.scheme_code,
                    request.sfin,
                ],
            )
            self.connection.execute(
                """
                INSERT INTO accounts (
                    id, investor_id, account_type, provider_name, masked_reference, currency, status
                )
                VALUES (?, ?, ?, ?, ?, 'INR', 'active')
                """,
                [
                    account_id,
                    request.investor_id,
                    request.account_type,
                    request.provider_name,
                    request.masked_reference,
                ],
            )
            if request.invested_amount:
                self.connection.execute(
                    """
                    INSERT INTO transactions (
                        id, investor_id, account_id, instrument_id, transaction_type, trade_date,
                        quantity, unit_price, gross_amount, net_amount, currency, status
                    )
                    VALUES (?, ?, ?, ?, 'buy', ?, ?, ?, ?, ?, 'INR', 'committed')
                    """,
                    [
                        transaction_id,
                        request.investor_id,
                        account_id,
                        instrument_id,
                        trade_date,
                        quantity,
                        unit_price,
                        request.invested_amount,
                        request.invested_amount,
                    ],
                )
            if current_value:
                self.connection.execute(
                    """
                    INSERT INTO price_observations (
                        id, instrument_id, provider_key, price_type, price_date, value, currency, quality_status
                    )
                    VALUES (?, ?, 'manual', 'current_value', ?, ?, 'INR', 'manual')
                    """,
                    [price_id, instrument_id, date.today(), current_value],
                )
            self.connection.execute("COMMIT")
        except Exception:
            self.connection.execute("ROLLBACK")
            raise
        return self.portfolio_summary(user_id)

    def profile_transactions(
        self,
        user_id: str,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        self._ensure_user(user_id)
        end = end_date or date.today()
        start = start_date or (end - timedelta(days=92))
        rows = self.connection.execute(
            """
            SELECT
                t.id, t.trade_date, t.transaction_type, t.quantity, t.unit_price, t.net_amount,
                t.status, i.name, i.asset_class, inv.legal_name
            FROM transactions t
            JOIN investors inv ON inv.id = t.investor_id
            JOIN instruments i ON i.id = t.instrument_id
            WHERE inv.user_id = ? AND t.trade_date BETWEEN ? AND ?
            ORDER BY t.trade_date DESC, t.created_at DESC
            LIMIT ?
            """,
            [user_id, start, end, min(max(limit, 1), 500)],
        ).fetchall()
        return [
            {
                "id": row[0],
                "trade_date": row[1],
                "transaction_type": row[2],
                "quantity": row[3],
                "unit_price": row[4],
                "net_amount": row[5],
                "status": row[6],
                "instrument_name": row[7],
                "asset_class": row[8],
                "investor_name": row[9],
            }
            for row in rows
        ]

    def upcoming_schedules(self, user_id: str, limit: int = 100) -> list[dict[str, Any]]:
        self._ensure_user(user_id)
        rows = self.connection.execute(
            """
            SELECT
                ps.id, ps.schedule_type, ps.amount, ps.frequency, ps.next_due_date,
                ps.status, inv.legal_name, i.name
            FROM payment_schedules ps
            JOIN investors inv ON inv.id = ps.investor_id
            LEFT JOIN instruments i ON i.id = ps.instrument_id
            WHERE inv.user_id = ? AND ps.status = 'active'
            ORDER BY ps.next_due_date NULLS LAST, ps.created_at DESC
            LIMIT ?
            """,
            [user_id, min(max(limit, 1), 500)],
        ).fetchall()
        return [
            {
                "id": row[0],
                "schedule_type": row[1],
                "amount": row[2],
                "frequency": row[3],
                "next_due_date": row[4],
                "status": row[5],
                "investor_name": row[6],
                "instrument_name": row[7],
            }
            for row in rows
        ]

    def add_family_member(self, user_id: str, member: InvestorProfileInput) -> dict[str, Any]:
        self._ensure_user(user_id)
        fingerprint = pan_fingerprint(member.pan, self.config.pii_fingerprint_key)
        try:
            investor_id = self._insert_investor(user_id, member, fingerprint)
        except duckdb.ConstraintException as exc:
            raise ApiError(409, "PAN_ALREADY_EXISTS", "PAN already exists for this user", {"detail": str(exc)}) from exc
        return self.get_investor(investor_id)

    def update_investor(self, investor_id: str, payload: InvestorProfileUpdate) -> dict[str, Any]:
        self.get_investor(investor_id)
        update_data = payload.model_dump(exclude_unset=True)
        if "pan" in update_data:
            pan = update_data.pop("pan")
            update_data["pan_fingerprint"] = pan_fingerprint(pan, self.config.pii_fingerprint_key)
            update_data["pan_last4"] = pan_last4(pan)
            update_data["pan_ciphertext"] = None
        if not update_data:
            return self.get_investor(investor_id)
        update_data["updated_at"] = datetime.utcnow()
        assignments = ", ".join(f"{key} = ?" for key in update_data)
        values = [to_db_value(value) for value in update_data.values()]
        try:
            self.connection.execute(f"UPDATE investors SET {assignments} WHERE id = ?", values + [investor_id])
        except duckdb.ConstraintException as exc:
            raise ApiError(409, "PAN_ALREADY_EXISTS", "PAN already exists for this user", {"detail": str(exc)}) from exc
        return self.get_investor(investor_id)

    def get_investor(self, investor_id: str) -> dict[str, Any]:
        row = self.connection.execute(
            f"SELECT {', '.join(INVESTOR_COLUMNS)} FROM investors WHERE id = ?",
            [investor_id],
        ).fetchone()
        if row is None:
            raise ApiError(404, "NOT_FOUND", "Investor profile not found", {"id": investor_id})
        return self._row_dict(INVESTOR_COLUMNS, row)

    def _insert_investor(self, user_id: str, member: InvestorProfileInput, fingerprint: str) -> str:
        investor_id = str(uuid4())
        self.connection.execute(
            """
            INSERT INTO investors (
                id, user_id, pan_fingerprint, pan_ciphertext, pan_last4, legal_name,
                relationship, date_of_birth, residency, tax_profile, status, metadata_json
            )
            VALUES (?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, 'active', ?)
            """,
            [
                investor_id,
                user_id,
                fingerprint,
                pan_last4(member.pan),
                member.legal_name,
                member.relationship,
                member.date_of_birth,
                member.residency,
                member.tax_profile,
                json.dumps(member.metadata_json) if member.metadata_json is not None else None,
            ],
        )
        return investor_id

    def _ensure_user(self, user_id: str) -> None:
        exists = self.connection.execute("SELECT 1 FROM users WHERE id = ?", [user_id]).fetchone()
        if exists is None:
            raise ApiError(404, "NOT_FOUND", "User profile not found", {"id": user_id})

    @staticmethod
    def _row_dict(columns: tuple[str, ...], row: tuple[Any, ...]) -> dict[str, Any]:
        return {column: from_db_value(value) for column, value in zip(columns, row, strict=True)}
