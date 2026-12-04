from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    eligible: bool
    reason: str
    risk: int
