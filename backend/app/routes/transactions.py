from fastapi import APIRouter, Query
from backend.app.db import get_connection
from backend.app.errors import AppError
from backend.app.money import from_cents, to_cents
from backend.app.schemas import Category, TransactionCreate, TxType

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


def _row_to_tx(row) -> dict:
    return {
        "id": row["id"],
        "type": row["type"],
        "amount": from_cents(row["amount_cents"]),
        "category": row["category"],
        "description": row["description"],
        "date": row["date"],
        "created_at": row["created_at"],
    }


@router.get("")
def list_transactions(
    month: str | None = Query(default=None),
    type: TxType | None = Query(default=None),
    category: Category | None = Query(default=None),
) -> list[dict]:
    clauses = ["user_id = 1"]
    params: list = []

    if month:
        clauses.append("strftime('%Y-%m', date) = ?")
        params.append(month)
    if type:
        clauses.append("type = ?")
        params.append(type)
    if category:
        clauses.append("category = ?")
        params.append(category)

    sql = f"""
        SELECT id, type, amount_cents, category, description, date, created_at
        FROM transactions
        WHERE {' AND '.join(clauses)}
        ORDER BY date DESC, id DESC
    """
    conn = get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
        return [_row_to_tx(r) for r in rows]
    finally:
        conn.close()


@router.post("", status_code=201)
def create_transaction(payload: TransactionCreate) -> dict:
    amount_cents = to_cents(payload.amount)
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO transactions (user_id, type, amount_cents, category, description, date)
            VALUES (1, ?, ?, ?, ?, ?)
            """,
            (
                payload.type,
                amount_cents,
                payload.category,
                payload.description,
                payload.date,
            ),
        )
        conn.commit()
        tx_id = cur.lastrowid
        row = conn.execute(
            """
            SELECT id, type, amount_cents, category, description, date, created_at
            FROM transactions
            WHERE id = ? AND user_id = 1
            """,
            (tx_id,),
        ).fetchone()
        return _row_to_tx(row)
    finally:
        conn.close()


@router.delete("/{tx_id}")
def delete_transaction(tx_id: int) -> dict:
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM transactions WHERE id = ? AND user_id = 1",
            (tx_id,),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise AppError("NOT_FOUND", f"Transaction {tx_id} not found", status_code=404)
        return {"deleted": True, "id": tx_id}
    finally:
        conn.close()
