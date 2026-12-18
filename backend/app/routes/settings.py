from typing import Literal
from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator
from backend.app.config import settings
from backend.app.db import get_connection

router = APIRouter(prefix="/api/settings", tags=["settings"])

CurrencyCode = Literal["USD", "EUR", "GBP", "JPY", "PKR", "CAD", "AUD"]


class SettingsResponse(BaseModel):
    currency: str
    ai_configured: bool
    dnotifier_transport: str
    dnotifier_provider: str | None = None
    dnotifier_model: str | None = None


class SettingsUpdate(BaseModel):
    currency: str = Field(min_length=3, max_length=6)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, v: str) -> str:
        code = v.strip().upper()
        if not code.isalpha() or not (3 <= len(code) <= 6):
            raise ValueError("Currency must be a 3-6 letter code")
        return code


def _get_currency() -> str:
    conn = get_connection()
    try:
        row = conn.execute("SELECT currency FROM users WHERE id = 1").fetchone()
        return row["currency"] if row and row["currency"] else "USD"
    finally:
        conn.close()


@router.get("", response_model=SettingsResponse)
def get_settings() -> SettingsResponse:
    return SettingsResponse(
        currency=_get_currency(),
        ai_configured=bool(settings.ai_configured),
        dnotifier_transport=settings.dnotifier_transport,
        dnotifier_provider=settings.dnotifier_provider or None,
        dnotifier_model=settings.dnotifier_model or None,
    )


@router.patch("", response_model=SettingsResponse)
def update_settings(payload: SettingsUpdate) -> SettingsResponse:
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO users (id, currency) VALUES (1, ?)
            ON CONFLICT(id) DO UPDATE SET currency = excluded.currency
            """,
            (payload.currency,),
        )
        conn.commit()
    finally:
        conn.close()
    return get_settings()
