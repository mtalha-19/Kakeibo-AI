from fastapi import APIRouter
from pydantic import BaseModel, Field
from backend.app.ai_service import evaluate_purchase
from backend.app.db import get_connection
from backend.app.errors import AppError
from backend.app.money import from_cents, to_cents
from backend.app.schemas import PurchaseDecisionUpdate

router = APIRouter(prefix="/api/decisions", tags=["decisions"])


class PurchaseEvaluateRequest(BaseModel):
    product_name: str = Field(min_length=1, max_length=200)
    amount: float = Field(gt=0)
    need_score: int = Field(ge=1, le=5)
    afford_score: int = Field(ge=1, le=5)
    use_score: int = Field(ge=1, le=5)
    feeling_score: int = Field(ge=1, le=5)


def _row_to_decision(row) -> dict:
    return {
        "id": row["id"],
        "product_name": row["product_name"],
        "amount": from_cents(row["amount_cents"]),
        "need_score": row["need_score"],
        "afford_score": row["afford_score"],
        "use_score": row["use_score"],
        "feeling_score": row["feeling_score"],
        "recommendation": row["recommendation"],
        "rationale": row["rationale"],
        "decision": row["decision"],
        "created_at": row["created_at"],
    }


@router.get("")
def list_decisions() -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, product_name, amount_cents, need_score, afford_score,
                   use_score, feeling_score, recommendation, rationale, decision, created_at
            FROM purchase_decisions
            WHERE user_id = 1
            ORDER BY id DESC
            """,
        ).fetchall()
        return [_row_to_decision(r) for r in rows]
    finally:
        conn.close()


@router.post("/evaluate", status_code=201)
def create_decision(payload: PurchaseEvaluateRequest) -> dict:
    conn = get_connection()
    try:
        user_row = conn.execute("SELECT currency FROM users WHERE id = 1").fetchone()
        currency = user_row["currency"] if user_row else "USD"

        ai_result = evaluate_purchase(
            product_name=payload.product_name.strip(),
            amount=payload.amount,
            need_score=payload.need_score,
            afford_score=payload.afford_score,
            use_score=payload.use_score,
            feeling_score=payload.feeling_score,
            currency=currency,
        )

        amount_cents = to_cents(payload.amount)
        cur = conn.execute(
            """
            INSERT INTO purchase_decisions (
                user_id, product_name, amount_cents, need_score, afford_score,
                use_score, feeling_score, recommendation, rationale, decision
            )
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, 'postponed')
            """,
            (
                payload.product_name.strip(),
                amount_cents,
                payload.need_score,
                payload.afford_score,
                payload.use_score,
                payload.feeling_score,
                ai_result["recommendation"],
                ai_result["rationale"],
            ),
        )
        conn.commit()
        decision_id = cur.lastrowid

        row = conn.execute(
            """
            SELECT id, product_name, amount_cents, need_score, afford_score,
                   use_score, feeling_score, recommendation, rationale, decision, created_at
            FROM purchase_decisions
            WHERE id = ? AND user_id = 1
            """,
            (decision_id,),
        ).fetchone()
        out = _row_to_decision(row)
        out["ai_used"] = ai_result["ai_used"]
        return out
    finally:
        conn.close()


@router.patch("/{decision_id}")
def update_decision(decision_id: int, payload: PurchaseDecisionUpdate) -> dict:
    conn = get_connection()
    try:
        cur = conn.execute(
            "UPDATE purchase_decisions SET decision = ? WHERE id = ? AND user_id = 1",
            (payload.decision, decision_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise AppError("NOT_FOUND", f"Decision {decision_id} not found", status_code=404)

        row = conn.execute(
            """
            SELECT id, product_name, amount_cents, need_score, afford_score,
                   use_score, feeling_score, recommendation, rationale, decision, created_at
            FROM purchase_decisions
            WHERE id = ? AND user_id = 1
            """,
            (decision_id,),
        ).fetchone()
        return _row_to_decision(row)
    finally:
        conn.close()
