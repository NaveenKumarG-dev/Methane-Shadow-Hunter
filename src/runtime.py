"""The only supported application profile is the disconnected hold."""
from dataclasses import dataclass, field
from secrets import token_urlsafe


@dataclass(frozen=True)
class Runtime:
    secret_key: str = field(repr=False)
    page_size: int = 50

    @classmethod
    def from_env(cls, env):
        if env.get("METHANE_PROFILE", "offline") != "offline":
            raise ValueError("Unsupported runtime profile")
        raw = env.get("DRF_PAGE_SIZE", "50")
        if not raw.isascii() or not raw.isdigit() or len(raw) > 3 or not 1 <= int(raw) <= 100:
            raise ValueError("Invalid DRF_PAGE_SIZE")
        # Offline processes have no shared session or persistent key requirements.
        return cls(env.get("DJANGO_SECRET_KEY") or token_urlsafe(48), int(raw))
