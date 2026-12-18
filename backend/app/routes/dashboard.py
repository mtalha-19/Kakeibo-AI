from datetime import date
from fastapi import APIRouter, Query
from backend.app.calc import CATEGORIES, _last_n_months, compute_dashboard
from backend.app.db import get_connection
from backend.app.money import from_cents
from backend.app.schemas import MONTH_RE

router = APIRouter(prefix="/api", tags=["dashboard"])


def _default_month() -> str:
    today = date.today()
    return f"{today.year:04d}-{today.month:02d}"


@router.get("/dashboard")
def get_dashboard(month: str | None = Query(default=None)) -> dict:
    target_month = month or _default_month()
    if not MONTH_RE.match(target_month):
        target_month = _default_month()

    conn = get_connection()
    try:
        user_row = conn.execute(
            "SELECT currency FROM users WHERE id = 1"
        ).fetchone()
        currency = user_row["currency"] if user_row else "USD"

        budget_row = conn.execute(
            """
            SELECT monthly_income_cents, savings_goal_cents
            FROM budgets
            WHERE user_id = 1 AND month = ?
            """,
            (target_month,),
        ).fetchone()
        budget_income_cents = budget_row["monthly_income_cents"] if budget_row else 0
        savings_goal_cents = budget_row["savings_goal_cents"] if budget_row else 0

        month_totals = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount_cents ELSE 0 END), 0) AS inc_c,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount_cents ELSE 0 END), 0) AS exp_c
            FROM transactions
            WHERE user_id = 1 AND strftime('%Y-%m', date) = ?
            """,
            (target_month,),
        ).fetchone()
        month_income_cents = int(month_totals["inc_c"])
        month_expenses_cents = int(month_totals["exp_c"])

        all_time_totals = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount_cents ELSE 0 END), 0) AS inc_c,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount_cents ELSE 0 END), 0) AS exp_c
            FROM transactions
            WHERE user_id = 1
            """,
        ).fetchone()
        all_time_income_cents = int(all_time_totals["inc_c"])
        all_time_expenses_cents = int(all_time_totals["exp_c"])

        cat_rows = conn.execute(
            """
            SELECT category, COALESCE(SUM(amount_cents), 0) AS total_c
            FROM transactions
            WHERE user_id = 1 AND type = 'expense' AND strftime('%Y-%m', date) = ?
            GROUP BY category
            """,
            (target_month,),
        ).fetchall()
        category_cents = {cat: 0 for cat in CATEGORIES}
        for r in cat_rows:
            if r["category"] in category_cents:
                category_cents[r["category"]] = int(r["total_c"])

        recent_rows = conn.execute(
            """
            SELECT id, type, amount_cents, category, description, date, created_at
            FROM transactions
            WHERE user_id = 1
            ORDER BY date DESC, id DESC
            LIMIT 6
            """,
        ).fetchall()
        recent_transactions = [
            {
                "id": r["id"],
                "type": r["type"],
                "amount": from_cents(r["amount_cents"]),
                "category": r["category"],
                "description": r["description"],
                "date": r["date"],
                "created_at": r["created_at"],
            }
            for r in recent_rows
        ]

        months_6 = _last_n_months(target_month, 6)
        placeholders = ",".join("?" for _ in months_6)
        trend_rows = conn.execute(
            f"""
            SELECT
                strftime('%Y-%m', date) AS m,
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount_cents ELSE 0 END), 0) AS inc_c,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount_cents ELSE 0 END), 0) AS exp_c
            FROM transactions
            WHERE user_id = 1 AND strftime('%Y-%m', date) IN ({placeholders})
            GROUP BY m
            """,
            months_6,
        ).fetchall()
        monthly_totals = {
            r["m"]: (int(r["inc_c"]), int(r["exp_c"])) for r in trend_rows
        }

        return compute_dashboard(
            month=target_month,
            currency=currency,
            budget_income_cents=budget_income_cents,
            savings_goal_cents=savings_goal_cents,
            month_income_cents=month_income_cents,
            month_expenses_cents=month_expenses_cents,
            all_time_income_cents=all_time_income_cents,
            all_time_expenses_cents=all_time_expenses_cents,
            category_cents=category_cents,
            recent_transactions=recent_transactions,
            monthly_totals=monthly_totals,
        )
    finally:
        conn.close()
