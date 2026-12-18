from datetime import date
from fastapi import APIRouter, Query
from backend.app.db import get_connection
from backend.app.money import from_cents, to_cents
from backend.app.schemas import BudgetUpdate, MONTH_RE

router = APIRouter(prefix="/api/budget", tags=["budget"])


def _default_month() -> str:
    today = date.today()
    return f"{today.year:04d}-{today.month:02d}"


@router.get("")
def get_budget(month: str | None = Query(default=None)) -> dict:
    target_month = month or _default_month()
    if not MONTH_RE.match(target_month):
        target_month = _default_month()

    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT month, monthly_income_cents, savings_goal_cents
            FROM budgets
            WHERE user_id = 1 AND month = ?
            """,
            (target_month,),
        ).fetchone()

        if row is None:
            return {
                "month": target_month,
                "monthly_income": 0.0,
                "savings_goal": 0.0,
            }

        return {
            "month": row["month"],
            "monthly_income": from_cents(row["monthly_income_cents"]),
            "savings_goal": from_cents(row["savings_goal_cents"]),
        }
    finally:
        conn.close()


@router.put("")
def upsert_budget(payload: BudgetUpdate) -> dict:
    income_cents = to_cents(payload.monthly_income)
    goal_cents = to_cents(payload.savings_goal)

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO budgets (user_id, month, monthly_income_cents, savings_goal_cents)
            VALUES (1, ?, ?, ?)
            ON CONFLICT(user_id, month) DO UPDATE SET
                monthly_income_cents = excluded.monthly_income_cents,
                savings_goal_cents = excluded.savings_goal_cents
            """,
            (payload.month, income_cents, goal_cents),
        )
        conn.commit()
        return {
            "month": payload.month,
            "monthly_income": from_cents(income_cents),
            "savings_goal": from_cents(goal_cents),
        }
    finally:
        conn.close()
