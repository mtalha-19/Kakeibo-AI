from typing import Any
from backend.app.calc import CATEGORIES
from backend.app.config import settings

try:
    from dnotifier import DNotifier  # type: ignore
except Exception:  # pragma: no cover
    DNotifier = None


def _build_client() -> Any | None:
    if not settings.ai_configured or DNotifier is None:
        return None
    kwargs: dict[str, Any] = {
        "app_id": settings.dnotifier_app_id,
        "secret": settings.dnotifier_secret,
        "transport": settings.dnotifier_transport,
    }
    if settings.dnotifier_provider:
        kwargs["provider"] = settings.dnotifier_provider
    if settings.dnotifier_model:
        kwargs["model"] = settings.dnotifier_model
    try:
        return DNotifier(**kwargs)
    except TypeError:
        return DNotifier(settings.dnotifier_app_id, settings.dnotifier_secret)


def suggest_category(description: str) -> dict[str, Any]:
    text = description.lower()
    client = _build_client()
    if client is not None:
        try:
            prompt = (
                f"Classify this expense into one of {CATEGORIES}: "
                f"'{description}'. Reply with only the category name."
            )
            raw = client.ask(prompt) if hasattr(client, "ask") else ""
            candidate = str(raw).strip().lower()
            if candidate in CATEGORIES:
                return {"category": candidate, "source": "dnotifier"}
        except Exception:
            pass

    if any(k in text for k in ("rent", "grocery", "groceries", "utility", "utilities", "bill", "pharmacy", "fuel", "transit")):
        cat = "needs"
    elif any(k in text for k in ("book", "museum", "theater", "concert", "course", "class", "gallery")):
        cat = "culture"
    elif any(k in text for k in ("repair", "emergency", "fine", "copay", "broken")):
        cat = "unexpected"
    else:
        cat = "wants"

    return {"category": cat, "source": "fallback"}


def evaluate_purchase(
    product_name: str,
    amount: float,
    need_score: int,
    afford_score: int,
    use_score: int,
    feeling_score: int,
    currency: str = "USD",
) -> dict[str, Any]:
    total = need_score + afford_score + use_score + feeling_score
    if afford_score <= 2 or total < 10:
        recommendation = "review_budget"
    elif total >= 15 and need_score >= 3:
        recommendation = "consider"
    else:
        recommendation = "delay"

    rationale = (
        f"Score {total}/20 for {product_name} ({currency} {amount:.2f}): "
        f"need={need_score}, afford={afford_score}, use={use_score}, feeling={feeling_score}."
    )

    client = _build_client()
    if client is not None:
        try:
            prompt = (
                f"Give a concise 1-sentence Kakeibo purchase note for {product_name} "
                f"costing {currency} {amount:.2f} with recommendation '{recommendation}'."
            )
            note = client.ask(prompt) if hasattr(client, "ask") else ""
            if isinstance(note, str) and note.strip():
                rationale = note.strip()
        except Exception:
            pass

    return {
        "recommendation": recommendation,
        "rationale": rationale,
        "ai_used": client is not None,
    }
