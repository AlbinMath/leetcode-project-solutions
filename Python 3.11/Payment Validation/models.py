from dataclasses import dataclass


@dataclass
class FieldState:
    value: str
    touched: bool
    valid: bool
    error: str | None


@dataclass
class PaymentSnapshot:
    fields: dict[str, FieldState]
    canSubmit: bool
