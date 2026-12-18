from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=False)


@dataclass(frozen=True)
class Settings:
    app_version: str = "1.0.0"
    db_path: Path = BASE_DIR / "kakeibo.db"
    dnotifier_app_id: str = os.getenv("DNOTIFIER_APP_ID", "").strip()
    dnotifier_secret: str = os.getenv("DNOTIFIER_SECRET", "").strip()
    dnotifier_transport: str = os.getenv("DNOTIFIER_TRANSPORT", "http").strip() or "http"
    dnotifier_provider: str = os.getenv("DNOTIFIER_PROVIDER", "").strip()
    dnotifier_model: str = os.getenv("DNOTIFIER_MODEL", "").strip()

    @property
    def ai_configured(self) -> bool:
        return bool(self.dnotifier_app_id and self.dnotifier_secret)


settings = Settings()
