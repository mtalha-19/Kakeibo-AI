from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from backend.app.money import from_cents

CATEGORIES = ("needs", "wants", "culture", "unexpected")


def _pct_rounded(numerator: int, denominator: int) -> float | None:
    if denominator <= 0:
        return None
    val = (Decimal(numerator) * Decimal(100)) / Decimal(denominator)
    return float(val.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _share_pct(part: int, total: int) -> float:
    if total <= 0:
        return 0.0
    val = (Decimal(part) * Decimal(100)) / Decimal(total)
    return float(val.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _prev_month(month: str) -> str:
    year, mon = map(int, month.split("-"))
    if mon == 1:
        return f"{year - 1:04d}-12"
    return f"{year:04d}-{mon - 1:02d}"


def _last_n_months(month: str, n: int = 6) -> list[str]:
    months = [month]
    cur = month
    for _ in range(n - 1):
        cur = _prev_month(cur)
        months.append(cur)
    months.reverse()
    return months


def compute_dashboard(
    month: str,
    currency: str,
    budget_income_cents: int,
    savings_goal_cents: int,
    month_income_cents: int,
    month_expenses_cents: int,
    all_time_income_cents: int,
    all_time_expenses_cents: int,
    category_cents: dict[str, int],
    recent_transactions: list[dict[str, Any]],
    monthly_totals: dict[str, tuple[int, int]],
) -> dict[str, Any]:
    balance_cents = month_income_cents - month_expenses_cents
    month_savings_cents = balance_cents
    total_savings_cents = all_time_income_cents - all_time_expenses_cents

    basis_income_cents = budget_income_cents if budget_income_cents > 0 else month_income_cents
    spendable_budget_cents = max(basis_income_cents - savings_goal_cents, 0)
    spendable_remaining_cents = spendable_budget_cents - month_expenses_cents

    budget_used_pct = _pct_rounded(month_expenses_cents, spendable_budget_cents)
    if savings_goal_cents <= 0:
        savings_progress_pct = None
    else:
        capped_savings = max(month_savings_cents, 0)
        savings_progress_pct = _pct_rounded(capped_savings, savings_goal_cents)

    breakdown = []
    for cat in CATEGORIES:
        c_cents = category_cents.get(cat, 0)
        breakdown.append(
            {
                "category": cat,
                "amount": from_cents(c_cents),
                "pct": _share_pct(c_cents, month_expenses_cents),
            }
        )

    trend = []
    for m in _last_n_months(month, 6):
        inc_c, exp_c = monthly_totals.get(m, (0, 0))
        trend.append(
            {
                "month": m,
                "income": from_cents(inc_c),
                "expenses": from_cents(exp_c),
            }
        )

    return {
        "month": month,
        "currency": currency,
        "income": from_cents(month_income_cents),
        "expenses": from_cents(month_expenses_cents),
        "balance": from_cents(balance_cents),
        "planned_income": from_cents(budget_income_cents),
        "savings_goal": from_cents(savings_goal_cents),
        "month_savings": from_cents(month_savings_cents),
        "total_savings": from_cents(total_savings_cents),
        "savings_progress_pct": savings_progress_pct,
        "spendable_budget": from_cents(spendable_budget_cents),
        "spendable_remaining": from_cents(spendable_remaining_cents),
        "budget_used_pct": budget_used_pct,
        "category_breakdown": breakdown,
        "recent_transactions": recent_transactions[:6],
        "trend": trend,
    }
