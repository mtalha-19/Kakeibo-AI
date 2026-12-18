from decimal import Decimal
import re
from typing import Literal
from pydantic import BaseModel, Field, field_validator, model_validator

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")

TxType = Literal["income", "expense"]
Category = Literal["needs", "wants", "culture", "unexpected"]
PurchaseDecisionValue = Literal["bought", "skipped", "postponed"]


def _validate_money_positive(value: float | int | Decimal) -> float:
    dec = Decimal(str(value))
    if not dec.is_finite() or dec <= 0:
        raise ValueError("Amount must be greater than 0")
    if dec.as_tuple().exponent < -2:
        raise ValueError("Amount can have at most 2 decimal places")
    digits = "".join(ch for ch in str(dec) if ch.isdigit())
    if len(digits) > 12:
        raise ValueError("Amount can have at most 12 digits")
    return float(dec)


def _validate_money_non_negative(value: float | int | Decimal) -> float:
    dec = Decimal(str(value))
    if not dec.is_finite() or dec < 0:
        raise ValueError("Amount must be 0 or greater")
    if dec.as_tuple().exponent < -2:
        raise ValueError("Amount can have at most 2 decimal places")
    digits = "".join(ch for ch in str(dec) if ch.isdigit())
    if len(digits) > 12:
        raise ValueError("Amount can have at most 12 digits")
    return float(dec)


class TransactionCreate(BaseModel):
    type: TxType
    amount: float
    description: str = Field(min_length=1, max_length=200)
    category: Category | None = None
    date: str

    @field_validator("amount")
    @classmethod
    def check_amount(cls, v: float) -> float:
        return _validate_money_positive(v)

    @field_validator("description")
    @classmethod
    def check_description(cls, v: str) -> str:
        trimmed = v.strip()
        if not (1 <= len(trimmed) <= 200):
            raise ValueError("Description must be 1-200 characters")
        return trimmed

    @field_validator("date")
    @classmethod
    def check_date(cls, v: str) -> str:
        if not DATE_RE.match(v):
            raise ValueError("Date must be YYYY-MM-DD")
        return v

    @model_validator(mode="after")
    def check_category_by_type(self) -> "TransactionCreate":
        if self.type == "expense" and self.category is None:
            raise ValueError("category is required for expense transactions")
        if self.type == "income" and self.category is not None:
            raise ValueError("category must be null for income transactions")
        return self


class BudgetUpdate(BaseModel):
    month: str
    monthly_income: float
    savings_goal: float

    @field_validator("month")
    @classmethod
    def check_month(cls, v: str) -> str:
        if not MONTH_RE.match(v):
            raise ValueError("Month must be YYYY-MM")
        return v

    @field_validator("monthly_income", "savings_goal")
    @classmethod
    def check_non_negative(cls, v: float) -> float:
        return _validate_money_non_negative(v)


class PurchaseDecisionUpdate(BaseModel):
    decision: PurchaseDecisionValue
