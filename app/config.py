import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    database_url: str = field(default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./tickethub.db"))
    secret_key: str = field(default_factory=lambda: os.getenv("SECRET_KEY", "dev-secret-change-me"))
    admin_email: str = field(default_factory=lambda: os.getenv("ADMIN_EMAIL", "admin@tickethub.kz"))
    admin_password: str = field(default_factory=lambda: os.getenv("ADMIN_PASSWORD", "admin12345"))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    gemini_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    hold_minutes: int = field(default_factory=lambda: int(os.getenv("HOLD_MINUTES", "10")))
    max_seats_per_booking: int = 6
    seed_demo_data: bool = field(default_factory=lambda: os.getenv("SEED_DEMO_DATA", "1") == "1")


settings = Settings()
import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    database_url: str = field(default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./tickethub.db"))
    secret_key: str = field(default_factory=lambda: os.getenv("SECRET_KEY", "dev-secret-change-me"))
    admin_email: str = field(default_factory=lambda: os.getenv("ADMIN_EMAIL", "admin@tickethub.kz"))
    admin_password: str = field(default_factory=lambda: os.getenv("ADMIN_PASSWORD", "admin12345"))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    gemini_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"))
    hold_minutes: int = field(default_factory=lambda: int(os.getenv("HOLD_MINUTES", "10")))
    max_seats_per_booking: int = 6
    seed_demo_data: bool = field(default_factory=lambda: os.getenv("SEED_DEMO_DATA", "1") == "1")


settings = Settings()
