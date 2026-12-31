"""Ancestry for disconnected acquisition rehearsals. No operational grant."""
from dataclasses import dataclass

from src.containment import AcquisitionUnavailable
from src.fixtures import digest

FAILURES = {"empty", "rejected", "unavailable", "failed", "malformed", "missing",
            "unsupported_product", "disabled"}


@dataclass(frozen=True)
class Evidence:
    source: str
    origin: str
    outcome: str
    content_digest: str
    observed_at: str | None = None
    quality: str = "unverified"
    transformations: tuple[str, ...] = ()
    parents: tuple["Evidence", ...] = ()

    @classmethod
    def from_record(cls, row):
        return cls(row["source"], row.get("origin", "unknown"), row.get("outcome", "received"),
                   digest(row), row.get("observed_at"), row.get("quality", "unverified"),
                   tuple(row.get("transformations", [])),
                   tuple(cls.from_record(parent) for parent in row.get("parents", [])))

    def __post_init__(self):
        if self.outcome not in FAILURES | {"received"}:
            raise ValueError("invalid_acquisition_outcome")
        if self.origin not in {"simulation", "observed", "unknown"}:
            raise ValueError("invalid_origin")

    @property
    def disposition(self):
        if self.outcome != "received":
            return self.outcome
        ancestors = {parent.disposition for parent in self.parents}
        if self.origin == "simulation" or ancestors & {"simulation", "mixed"}:
            return "simulation" if self.origin == "simulation" and ancestors <= {"simulation"} else "mixed"
        if (self.origin != "observed" or not self.observed_at or not self.source
                or self.quality != "verified" or ancestors - {"candidate"}):
            return "unverified"
        return "candidate"

    def allows(self, sink):
        # The only open sink is the separate fixture ledger.
        return self.disposition == "simulation" and sink == "fixture_ledger"


def acquire(source, fetch):
    """Do not convert an outage or a rejected payload to a synthetic observation."""
    try:
        result = fetch()
    except AcquisitionUnavailable as exc:
        reason = exc.reason if exc.reason in FAILURES else "unavailable"
    except Exception:
        reason = "failed"
    else:
        if isinstance(result, Evidence) and result.source == source:
            return result
        reason = "empty" if result is None else "rejected"
    return Evidence(source, "unknown", reason, digest(None))
