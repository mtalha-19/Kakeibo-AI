from typing import Any

from backend.app.ai.client import DNotifierClient
from backend.app.calc import CATEGORIES

_client = DNotifierClient()


def classify_expense(description: str, amount: float | None = None) -> dict[str, Any]:
    text = description.lower()
    prompt = (
        "Return compact JSON only with keys: category, confidence, explanation, reflection. "
        f"Allowed category: {list(CATEGORIES)}. "
        f"Description: {description!r}, amount: {amount}."
    )
    parsed = _client.ask_json(prompt)
    if parsed and parsed.get("category") in CATEGORIES:
        conf = parsed.get("confidence", 0.75)
        try:
            conf_f = max(0.0, min(1.0, float(conf)))
        except Exception:
            conf_f = 0.75
        explanation = str(parsed.get("explanation") or "").strip()
        reflection = str(parsed.get("reflection") or "").strip()
        if explanation:
            return {
                "category": parsed["category"],
                "confidence": round(conf_f, 2),
                "explanation": explanation,
                "reflection": reflection or "Notice whether this purchase matched your planned intent.",
                "source": "ai",
            }

    if any(k in text for k in ("rent", "grocery", "groceries", "bill", "utility", "utilities", "pharmacy", "transit", "fuel")):
        cat, exp = "needs", "Matches recurring essential living expenses."
    elif any(k in text for k in ("book", "museum", "course", "class", "theater", "concert", "gallery")):
        cat, exp = "culture", "Aligns with learning, arts, or personal enrichment."
    elif any(k in text for k in ("repair", "emergency", "copay", "fine", "broken")):
        cat, exp = "unexpected", "Looks like an unplanned or irregular cost."
    else:
        cat, exp = "wants", "Classified as discretionary spending by deterministic fallback."

    return {
        "category": cat,
        "confidence": 0.55,
        "explanation": exp,
        "reflection": "Pause briefly to confirm this fits your monthly priorities.",
        "source": "fallback",
    }


def analyze_finances(month: str, highlights: dict[str, Any], top_items: list[dict[str, Any]]) -> dict[str, Any]:
    prompt = (
        "Do NOT alter any numbers in highlights. Return compact JSON only with "
        "observations: list of {kind: 'observation'|'assumption', text: str} (1-6 items). "
        f"Month: {month}, highlights: {highlights}, items: {top_items[:8]}."
    )
    parsed = _client.ask_json(prompt)
    if parsed and isinstance(parsed.get("observations"), list):
        cleaned: list[dict[str, str]] = []
        for item in parsed["observations"][:6]:
            if isinstance(item, dict):
                kind = item.get("kind")
                txt = str(item.get("text") or "").strip()
                if kind in ("observation", "assumption") and txt:
                    cleaned.append({"kind": kind, "text": txt})
        if cleaned:
            return {"observations": cleaned, "source": "ai"}

    highest = highlights.get("highest_category") or "none"
    spendable_rem = highlights.get("spendable_remaining", 0)
    obs = [
        {
            "kind": "observation",
            "text": f"For {month}, highest recorded expense category is {highest}.",
        },
        {
            "kind": "assumption",
            "text": (
                "Remaining discretionary room is tight; review non-essential items before month end."
                if float(spendable_rem) < 0
                else "Current spending stays within your calculated spendable budget."
            ),
        },
    ]
    return {"observations": obs, "source": "fallback"}


def coach_user(mode: str, question: str | None, summary: dict[str, Any]) -> dict[str, Any]:
    prompt = (
        "Return compact JSON only with answer (str) and tips (list of up to 4 strings). "
        "General guidance only, do not invent numbers. "
        f"Mode: {mode}, question: {question!r}, summary: {summary}."
    )
    parsed = _client.ask_json(prompt)
    if parsed and isinstance(parsed.get("answer"), str) and parsed["answer"].strip():
        tips_raw = parsed.get("tips") if isinstance(parsed.get("tips"), list) else []
        tips = [str(t).strip() for t in tips_raw if str(t).strip()][:4]
        return {
            "answer": parsed["answer"].strip(),
            "tips": tips,
            "disclaimer": "General Kakeibo guidance only, not financial or investment advice.",
            "source": "ai",
        }

    if mode == "weekly":
        answer = "Review your largest expense category this week and check whether upcoming wants can wait 48 hours."
    else:
        answer = "Compare the purchase against your remaining spendable budget and savings goal before checking out."

    return {
        "answer": answer,
        "tips": [
            "Log expenses daily so category totals stay accurate.",
            "Protect your savings goal before adding discretionary wants.",
        ],
        "disclaimer": "General Kakeibo guidance only, not financial or investment advice.",
        "source": "fallback",
    }


def generate_purchase_narrative(
    product_name: str,
    amount: float,
    recommendation: str,
    checks: dict[str, Any],
) -> dict[str, Any]:
    prompt = (
        "Do NOT change recommendation. Return compact JSON only with explanation (str) and next_step (str). "
        f"Product: {product_name!r}, amount: {amount}, recommendation: {recommendation}, checks: {checks}."
    )
    parsed = _client.ask_json(prompt)
    if parsed and isinstance(parsed.get("explanation"), str) and parsed["explanation"].strip():
        return {
            "explanation": parsed["explanation"].strip(),
            "next_step": str(parsed.get("next_step") or "Revisit after your next budget check.").strip(),
            "disclaimer": "Deterministic rule check paired with general guidance.",
            "source": "ai",
        }

    if recommendation == "consider":
        explanation = f"{product_name} fits within your current balance and spendable budget checks."
        next_step = "Confirm it still serves a clear purpose before completing checkout."
    elif recommendation == "delay":
        explanation = f"{product_name} is affordable on paper, but a cooling-off pause helps verify lasting value."
        next_step = "Re-evaluate in 72 hours and compare against your other priorities."
    else:
        explanation = f"{product_name} strains your balance, remaining spendable budget, or savings goal."
        next_step = "Skip or postpone and adjust your monthly budget first."

    return {
        "explanation": explanation,
        "next_step": next_step,
        "disclaimer": "Deterministic rule check paired with general guidance.",
        "source": "fallback",
    }


def generate_monthly_reflection(month: str, metrics: dict[str, Any]) -> dict[str, Any]:
    prompt = (
        "Do NOT alter metrics. Return compact JSON only with narrative (str) and improvements (list of up to 3 strings). "
        f"Month: {month}, metrics: {metrics}."
    )
    parsed = _client.ask_json(prompt)
    if parsed and isinstance(parsed.get("narrative"), str) and parsed["narrative"].strip():
        imps_raw = parsed.get("improvements") if isinstance(parsed.get("improvements"), list) else []
        improvements = [str(i).strip() for i in imps_raw if str(i).strip()][:3]
        return {
            "narrative": parsed["narrative"].strip(),
            "improvements": improvements,
            "source": "ai",
        }

    highest = metrics.get("highest_category") or "no dominant category"
    return {
        "narrative": f"In {month}, net savings were {metrics.get('month_savings', 0)} with {highest} leading expenses.",
        "improvements": [
            "Cap discretionary wants early in the next cycle.",
            "Keep a buffer for unexpected repairs or bills.",
        ],
        "source": "fallback",
    }
