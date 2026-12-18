from datetime import date
from typing import Any

from backend.app.money import from_cents

CATEGORIES: tuple[str, ...] = ("needs", "wants", "culture", "unexpected")


def previous_months(month: str, count: int = 6) -> list[str]:
    year_s, month_s = month.split("-")
    year = int(year_s)
    m = int(month_s)
    months: list[str] = []
    for _ in range(count):
        months.append(f"{year:04d}-{m:02d}")
        m -= 1
        if m == 0:
            m = 12
            year -= 1
    months.reverse()
    return months


def compute_dashboard_metrics(
    month: str,
    month_income_cents: int,
    month_expenses_cents: int,
    all_time_income_cents: int,
    all_time_expenses_cents: int,
    planned_income_cents: int,
    savings_goal_cents: int,
    category_cents: dict[str, int],
) -> dict[str, Any]:
    balance_cents = month_income_cents - month_expenses_cents
    month_savings_cents = balance_cents
    total_savings_cents = all_time_income_cents - all_time_expenses_cents

    basis_income_cents = planned_income_cents if planned_income_cents > 0 else month_income_cents
    spendable_budget_cents = max(basis_income_cents - savings_goal_cents, 0)
    spendable_remaining_cents = spendable_budget_cents - month_expenses_cents

    budget_used_pct = (
        round((month_expenses_cents / spendable_budget_cents) * 100, 1)
        if spendable_budget_cents > 0
        else None
    )
    savings_goal_progress_pct = (
        round((max(month_savings_cents, 0) / savings_goal_cents) * 100, 1)
        if savings_goal_cents > 0
        else None
    )

    breakdown: dict[str, dict[str, Any]] = {}
    highest_category: str | None = None
    highest_cents = 0
    for cat in CATEGORIES:
        c_cents = int(category_cents.get(cat, 0))
        if c_cents > highest_cents:
            highest_cents = c_cents
            highest_category = cat
        pct = round((c_cents / month_expenses_cents) * 100, 1) if month_expenses_cents > 0 else 0.0
        breakdown[cat] = {"amount": from_cents(c_cents), "pct": pct}

    return {
        "month": month,
        "currency": "USD",
        "income": from_cents(month_income_cents),
        "expenses": from_cents(month_expenses_cents),
        "balance": from_cents(balance_cents),
        "month_savings": from_cents(month_savings_cents),
        "total_savings": from_cents(total_savings_cents),
        "savings_goal": from_cents(savings_goal_cents),
        "spendable_budget": from_cents(spendable_budget_cents),
        "spendable_remaining": from_cents(spendable_remaining_cents),
        "budget_used_pct": budget_used_pct,
        "savings_goal_progress_pct": savings_goal_progress_pct,
        "highest_category": highest_category if highest_cents > 0 else None,
        "category_breakdown": breakdown,
    }


def evaluate_purchase_rules(
    amount_cents: int,
    current_balance_cents: int,
    spendable_remaining_cents: int,
    savings_goal_cents: int,
    month_savings_cents: int,
    answers: dict[str, int],
) -> tuple[str, dict[str, Any]]:
    balance_after_cents = current_balance_cents - amount_cents
    spendable_after_cents = spendable_remaining_cents - amount_cents
    savings_goal_at_risk = (
        savings_goal_cents > 0
        and (month_savings_cents - amount_cents) < savings_goal_cents
    )
    amount_pct_of_spendable_remaining = (
        round((amount_cents / spendable_remaining_cents) * 100, 1)
        if spendable_remaining_cents > 0
        else None
    )

    checks = {
        "balance": from_cents(current_balance_cents),
        "balance_after": from_cents(balance_after_cents),
        "spendable_remaining": from_cents(spendable_remaining_cents),
        "spendable_remaining_after": from_cents(spendable_after_cents),
        "savings_goal_at_risk": savings_goal_at_risk,
        "amount_pct_of_spendable_remaining": amount_pct_of_spendable_remaining,
    }

    if (
        amount_cents > current_balance_cents
        or amount_cents > spendable_remaining_cents
        or savings_goal_at_risk
    ):
        return "review_budget", checks

    score_sum = (
        answers["need"] + answers["afford"] + answers["use"] + answers["feeling"]
    )
    high_share = (
        amount_pct_of_spendable_remaining is not None
        and amount_pct_of_spendable_remaining >= 50.0
    )
    if score_sum < 15 or answers["need"] < 3 or high_share:
        return "delay", checks

    return "consider", checks


def current_month_str() -> str:
    today = date.today()
    return f"{today.year:04d}-{today.month:02d}"


def _last_n_months(month: str, count: int = 6) -> list[str]:
    return previous_months(month, count)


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

    result = compute_dashboard_metrics(
        month=month,
        month_income_cents=month_income_cents,
        month_expenses_cents=month_expenses_cents,
        all_time_income_cents=all_time_income_cents,
        all_time_expenses_cents=all_time_expenses_cents,
        planned_income_cents=budget_income_cents,
        savings_goal_cents=savings_goal_cents,
        category_cents=category_cents,
    )

    result["currency"] = currency
    result["recent_transactions"] = recent_transactions
    result["trend"] = [
        {
            "month": m,
            "income": from_cents(monthly_totals.get(m, (0, 0))[0]),
            "expenses": from_cents(monthly_totals.get(m, (0, 0))[1]),
        }
        for m in _last_n_months(month, 6)
    ]

    return result
