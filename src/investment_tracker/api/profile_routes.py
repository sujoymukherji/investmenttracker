from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from investment_tracker.api.dependencies import get_store
from investment_tracker.api.profile_schemas import (
    FamilyMemberCreate,
    InvestmentCreate,
    InvestorProfileRead,
    InvestorProfileUpdate,
    PortfolioSummaryRead,
    UserProfileSummary,
    UserProfileRead,
    UserRegistrationRequest,
)
from investment_tracker.config import AppConfig
from investment_tracker.db import DuckDbStore
from investment_tracker.services.profile_service import ProfileService


router = APIRouter(prefix="/api/v1/profile", tags=["profile"])


def get_config(request: Request) -> AppConfig:
    return request.app.state.config


def get_profile_service(
    store: DuckDbStore = Depends(get_store),
    config: AppConfig = Depends(get_config),
) -> ProfileService:
    return ProfileService(store, config)


@router.post("/register", response_model=UserProfileRead, status_code=201)
def register_user(
    payload: UserRegistrationRequest,
    service: ProfileService = Depends(get_profile_service),
):
    return service.register_user(payload)


@router.get("", response_model=list[UserProfileSummary])
def list_profiles(service: ProfileService = Depends(get_profile_service)):
    return service.list_profiles()


@router.get("/{user_id}", response_model=UserProfileRead)
def get_profile(user_id: str, service: ProfileService = Depends(get_profile_service)):
    return service.get_profile(user_id)


@router.get("/{user_id}/portfolio", response_model=PortfolioSummaryRead)
def get_portfolio(user_id: str, service: ProfileService = Depends(get_profile_service)):
    return service.portfolio_summary(user_id)


@router.post("/{user_id}/investments", response_model=PortfolioSummaryRead, status_code=201)
def add_investment(
    user_id: str,
    payload: InvestmentCreate,
    service: ProfileService = Depends(get_profile_service),
):
    return service.add_investment(user_id, payload)


@router.get("/{user_id}/transactions")
def get_profile_transactions(
    user_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    service: ProfileService = Depends(get_profile_service),
):
    from datetime import date

    start = date.fromisoformat(start_date) if start_date else None
    end = date.fromisoformat(end_date) if end_date else None
    return service.profile_transactions(user_id, start, end)


@router.get("/{user_id}/schedules")
def get_upcoming_schedules(user_id: str, service: ProfileService = Depends(get_profile_service)):
    return service.upcoming_schedules(user_id)


@router.post("/{user_id}/family-members", response_model=InvestorProfileRead, status_code=201)
def add_family_member(
    user_id: str,
    payload: FamilyMemberCreate,
    service: ProfileService = Depends(get_profile_service),
):
    return service.add_family_member(user_id, payload.member)


@router.patch("/investors/{investor_id}", response_model=InvestorProfileRead)
def update_investor(
    investor_id: str,
    payload: InvestorProfileUpdate,
    service: ProfileService = Depends(get_profile_service),
):
    return service.update_investor(investor_id, payload)
