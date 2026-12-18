import sqlite3
import pytest
from fastapi.testclient import TestClient

from backend.app import db as db_module
from backend.app import main as main_module
from backend.app import seed as seed_module
from backend.app.main import app
from backend.app.routes import ai as ai_route
from backend.app.routes import budget as budget_route
from backend.app.routes import dashboard as dashboard_route
from backend.app.routes import decisions as decisions_route
from backend.app.routes import settings as settings_route
from backend.app.routes import transactions as tx_route


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    currency TEXT NOT NULL DEFAULT 'USD'
);

CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    month TEXT NOT NULL,
    monthly_income_cents INTEGER NOT NULL DEFAULT 0,
    savings_goal_cents INTEGER NOT NULL DEFAULT 0,
    UNIQUE(user_id, month)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    category TEXT,
    description TEXT NOT NULL,
    date TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS purchase_decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    need_score INTEGER NOT NULL,
    afford_score INTEGER NOT NULL,
    use_score INTEGER NOT NULL,
    feeling_score INTEGER NOT NULL,
    recommendation TEXT NOT NULL,
    rationale TEXT NOT NULL,
    decision TEXT NOT NULL DEFAULT 'postponed',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def _fallback_category(desc: str) -> dict:
    low = desc.lower()
    if any(k in low for k in ("rent", "grocery", "groceries", "bill", "pharmacy")):
        return {"category": "needs", "source": "fallback"}
    if any(k in low for k in ("book", "museum", "course")):
        return {"category": "culture", "source": "fallback"}
    if any(k in low for k in ("repair", "copay")):
        return {"category": "unexpected", "source": "fallback"}
    return {"category": "wants", "source": "fallback"}


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_kakeibo.db"
    conn = sqlite3.connect(str(db_file), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_SQL)
    conn.execute("INSERT OR IGNORE INTO users (id, currency) VALUES (1, 'USD')")
    conn.commit()
    conn.close()

    def _get_test_conn(_db_path=None):
        c = sqlite3.connect(str(db_file), check_same_thread=False)
        c.row_factory = sqlite3.Row
        return c

    monkeypatch.setattr(db_module, "init_db", lambda _db_path=None: None)
    monkeypatch.setattr(main_module, "init_db", lambda _db_path=None: None)
    for mod in (
        db_module,
        seed_module,
        tx_route,
        budget_route,
        dashboard_route,
        decisions_route,
        settings_route,
    ):
        if hasattr(mod, "get_connection"):
            monkeypatch.setattr(mod, "get_connection", _get_test_conn)

    monkeypatch.setattr(ai_route, "suggest_category", _fallback_category)

    with TestClient(app) as c:
        yield c


def test_health(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_budget_get_and_upsert(client: TestClient):
    res = client.get("/api/budget", params={"month": "2026-12"})
    assert res.status_code == 200
    assert res.json() == {"month": "2026-12", "monthly_income": 0.0, "savings_goal": 0.0}

    put_res = client.put(
        "/api/budget",
        json={"month": "2026-12", "monthly_income": 4500.0, "savings_goal": 1000.0},
    )
    assert put_res.status_code == 200
    assert put_res.json()["monthly_income"] == 4500.0
    assert put_res.json()["savings_goal"] == 1000.0


def test_transactions_crud_and_404(client: TestClient):
    create_res = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "amount": 125.50,
            "category": "needs",
            "description": "Groceries",
            "date": "2026-12-05",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    tx_id = created["id"]
    assert created["amount"] == 125.5

    list_res = client.get("/api/transactions", params={"month": "2026-12"})
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    del_res = client.delete(f"/api/transactions/{tx_id}")
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] is True

    missing_res = client.delete(f"/api/transactions/{tx_id}")
    assert missing_res.status_code == 404
    assert missing_res.json()["error"]["code"] == "NOT_FOUND"


def test_dashboard_math(client: TestClient):
    client.put(
        "/api/budget",
        json={"month": "2026-12", "monthly_income": 3000.0, "savings_goal": 600.0},
    )
    client.post(
        "/api/transactions",
        json={"type": "income", "amount": 3000.0, "category": None, "description": "Salary", "date": "2026-12-01"},
    )
    client.post(
        "/api/transactions",
        json={"type": "expense", "amount": 1000.0, "category": "needs", "description": "Rent", "date": "2026-12-02"},
    )
    client.post(
        "/api/transactions",
        json={"type": "expense", "amount": 250.0, "category": "wants", "description": "Dinner", "date": "2026-12-03"},
    )

    res = client.get("/api/dashboard", params={"month": "2026-12"})
    assert res.status_code == 200
    data = res.json()
    assert data["month"] == "2026-12"
    assert data["month_income"] == 3000.0
    assert data["month_expenses"] == 1250.0
    assert data["net_savings"] == 1750.0
    assert data["categories"]["needs"] == 1000.0
    assert data["categories"]["wants"] == 250.0


def test_decisions_evaluate_list_and_patch(client: TestClient):
    eval_res = client.post(
        "/api/decisions/evaluate",
        json={
            "product_name": "Mechanical Keyboard",
            "amount": 140.0,
            "need_score": 3,
            "afford_score": 4,
            "use_score": 5,
            "feeling_score": 4,
        },
    )
    assert eval_res.status_code == 201
    created = eval_res.json()
    dec_id = created["id"]
    assert created["recommendation"] in ("consider", "delay", "review_budget")
    assert created["decision"] == "postponed"

    list_res = client.get("/api/decisions")
    assert list_res.status_code == 200
    assert any(d["id"] == dec_id for d in list_res.json())

    patch_res = client.patch(f"/api/decisions/{dec_id}", json={"decision": "skipped"})
    assert patch_res.status_code == 200
    assert patch_res.json()["decision"] == "skipped"


def test_ai_suggest_category_and_validation(client: TestClient):
    ok_res = client.post("/api/ai/suggest-category", json={"description": "City museum pass"})
    assert ok_res.status_code == 200
    assert ok_res.json()["category"] == "culture"

    bad_res = client.post("/api/ai/suggest-category", json={"description": "   "})
    assert bad_res.status_code == 422
    assert bad_res.json()["error"]["code"] == "VALIDATION_ERROR"


def test_settings_get_and_patch(client: TestClient):
    get_res = client.get("/api/settings")
    assert get_res.status_code == 200
    assert get_res.json()["currency"] == "USD"
    assert "ai_configured" in get_res.json()

    patch_res = client.patch("/api/settings", json={"currency": "pkr"})
    assert patch_res.status_code == 200
    assert patch_res.json()["currency"] == "PKR"
