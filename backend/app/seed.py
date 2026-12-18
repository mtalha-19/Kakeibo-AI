from datetime import date
from backend.app.db import get_connection
from backend.app.money import to_cents


def _current_month() -> str:
    today = date.today()
    return f"{today.year:04d}-{today.month:02d}"


def _prev_month(month: str) -> str:
    year, mon = map(int, month.split("-"))
    if mon == 1:
        return f"{year - 1:04d}-12"
    return f"{year:04d}-{mon - 1:02d}"


def seed_demo_data(user_id: int = 1) -> dict:
    month = _current_month()
    prev = _prev_month(month)
    conn = get_connection()
    try:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, currency) VALUES (?, 'USD')",
            (user_id,),
        )

        existing_tx = conn.execute(
            "SELECT COUNT(*) AS cnt FROM transactions WHERE user_id = ?",
            (user_id,),
        ).fetchone()["cnt"]

        if existing_tx > 0:
            return {"seeded": False, "month": month, "reason": "data already exists"}

        budgets = [
            (user_id, prev, to_cents("4200.00"), to_cents("900.00")),
            (user_id, month, to_cents("4500.00"), to_cents("1000.00")),
        ]
        conn.executemany(
            """
            INSERT OR IGNORE INTO budgets (user_id, month, monthly_income_cents, savings_goal_cents)
            VALUES (?, ?, ?, ?)
            """,
            budgets,
        )

        txs = [
            (user_id, "income", to_cents("4500.00"), None, "Monthly salary", f"{month}-01"),
            (user_id, "expense", to_cents("1350.00"), "needs", "Apartment rent", f"{month}-02"),
            (user_id, "expense", to_cents("320.50"), "needs", "Groceries & pantry", f"{month}-05"),
            (user_id, "expense", to_cents("145.00"), "needs", "Utilities & internet", f"{month}-07"),
            (user_id, "expense", to_cents("180.00"), "wants", "Dining out & coffee", f"{month}-10"),
            (user_id, "expense", to_cents("110.00"), "culture", "Books & museum pass", f"{month}-12"),
            (user_id, "expense", to_cents("95.00"), "unexpected", "Pharmacy copay", f"{month}-14"),
            (user_id, "income", to_cents("4200.00"), None, "Prior month salary", f"{prev}-01"),
            (user_id, "expense", to_cents("1350.00"), "needs", "Apartment rent", f"{prev}-02"),
            (user_id, "expense", to_cents("410.00"), "needs", "Groceries", f"{prev}-08"),
            (user_id, "expense", to_cents("260.00"), "wants", "Weekend trip", f"{prev}-16"),
        ]
        conn.executemany(
            """
            INSERT INTO transactions (user_id, type, amount_cents, category, description, date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            txs,
        )
        conn.commit()
        return {"seeded": True, "month": month, "transactions_added": len(txs)}
    finally:
        conn.close()
