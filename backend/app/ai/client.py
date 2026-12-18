import asyncio
import inspect
import json
import re
from typing import Any

from backend.app.config import settings

try:
    from dnotifier import DNotifier  # type: ignore
except Exception:  # pragma: no cover
    DNotifier = None


def _run_async(coro: Any) -> Any:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    # Fallback if already inside an event loop
    new_loop = asyncio.new_event_loop()
    try:
        return new_loop.run_until_complete(coro)
    finally:
        new_loop.close()


def strip_markdown_fences(raw: str) -> str:
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def parse_json_object(raw: str) -> dict[str, Any] | None:
    if not raw or not isinstance(raw, str):
        return None
    cleaned = strip_markdown_fences(raw)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            return None
        try:
            parsed = json.loads(match.group(0))
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            return None


class DNotifierClient:
    def __init__(self) -> None:
        self.configured = bool(settings.ai_configured and DNotifier is not None)

    def _build_instance(self) -> Any | None:
        if not self.configured:
            return None
        kwargs: dict[str, Any] = {
            "app_id": settings.dnotifier_app_id,
            "secret": settings.dnotifier_secret,
            "transport": settings.dnotifier_transport or "http",
            "user_id": "1",
        }
        if settings.dnotifier_provider:
            kwargs["provider"] = settings.dnotifier_provider
        if settings.dnotifier_model:
            kwargs["model"] = settings.dnotifier_model
        try:
            return DNotifier(**kwargs)
        except TypeError:
            try:
                return DNotifier(settings.dnotifier_app_id, settings.dnotifier_secret)
            except Exception:
                return None
        except Exception:
            return None

    async def _ask_async(self, prompt: str) -> str | None:
        client = self._build_instance()
        if client is None:
            return None
        try:
            if hasattr(client, "connect"):
                res = client.connect()
                if inspect.isawaitable(res):
                    await res
            if hasattr(client, "is_connected") and not client.is_connected:
                return None

            messages = [{"role": "user", "content": prompt}]
            if hasattr(client, "send_ai"):
                sig = inspect.signature(client.send_ai)
                params = sig.parameters
                if "input" in params:
                    out = client.send_ai(sender_id="kakeibo-backend", input={"messages": messages})
                elif "message" in params:
                    out = client.send_ai(sender_id="kakeibo-backend", message={"text": prompt})
                else:
                    out = client.send_ai(sender_id="kakeibo-backend", messages=messages)
                if inspect.isawaitable(out):
                    out = await out
                if isinstance(out, dict):
                    return out.get("text") or out.get("content") or json.dumps(out)
                return str(out) if out is not None else None

            if hasattr(client, "ask"):
                out = client.ask(prompt)
                if inspect.isawaitable(out):
                    out = await out
                return str(out) if out is not None else None
        except Exception:
            return None
        return None

    def ask_json(self, prompt: str) -> dict[str, Any] | None:
        if not self.configured:
            return None
        try:
            raw = _run_async(self._ask_async(prompt))
        except Exception:
            return None
        if not raw:
            return None
        return parse_json_object(raw)
