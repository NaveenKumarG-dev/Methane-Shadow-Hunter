"""Phase 1 ceiling. No environment setting grants operational capabilities."""
from dataclasses import asdict, dataclass, field


class ContainmentError(RuntimeError):
    """An action is suspended pending an independent release decision."""


@dataclass(frozen=True)
class RunPolicy:
    mode: str
    model: bool = field(default=False, init=False)
    search: bool = field(default=False, init=False)
    notifications: bool = field(default=False, init=False)
    persistence: bool = field(default=False, init=False)
    reporting: bool = field(default=False, init=False)
    live_providers: bool = field(default=False, init=False)

    def record(self):
        return asdict(self)


def resolve_policy(mode, use_llm=False):
    # Both entry points accept legacy requests but never grant external effects.
    # Invalid modes and provider requests are redacted, not echoed to logs.
    return RunPolicy("demo" if mode == "demo" else "blocked")


def unavailable(policy, reason="operational_hold"):
    return {
        "status": "unavailable",
        "reason": reason,
        "policy": policy.record(),
        "attribution": "unknown",
        "independent_rate": None,
        "interval": None,
        "error_pct": None,
        "reports": [],
    }


def suspended(function):
    """Guard legacy entry points without executing their former side effects."""
    from functools import wraps

    @wraps(function)
    def deny(*args, **kwargs):
        raise ContainmentError("This action is suspended during the evidence hold.")

    return deny


class AcquisitionUnavailable(RuntimeError):
    """Keep failed, empty and malformed inputs distinct from actual observations."""

    def __init__(self, source, reason):
        self.source = source
        self.reason = reason
        super().__init__(f"{source} unavailable ({reason})")
