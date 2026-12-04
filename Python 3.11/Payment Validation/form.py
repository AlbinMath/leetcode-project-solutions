import re
from models import FieldState, PaymentSnapshot

_FIELD_ORDER = ("number", "name", "month", "year", "cvv")
_NUMBER_RE = re.compile(r"\A[0-9]{16}\Z", re.ASCII)
_NAME_RE = re.compile(r"\A[A-Za-z]+\Z", re.ASCII)
_MONTH_RE = re.compile(r"\A(?:0[1-9]|1[0-2])\Z", re.ASCII)
_YEAR_RE = re.compile(r"\A[0-9]{4}\Z", re.ASCII)
_CVV_RE = re.compile(r"\A[0-9]{3}\Z", re.ASCII)

_ERRORS = {
    "number": "Invalid Card Number",
    "name": "Invalid Card Name",
    "month": "Invalid Month",
    "year": "Invalid Year",
    "cvv": "Invalid CVV",
}


class PaymentForm:
    """In-memory payment form state machine with strict ASCII field validation."""

    def __init__(self, currentYear: int):
        self._year = currentYear
        self._values: dict[str, str] = {}
        self._touched: dict[str, bool] = {}
        self._valid: dict[str, bool] = {}
        self.reset()

    def _is_valid(self, field: str, value: str) -> bool:
        if field == "number":
            return _NUMBER_RE.fullmatch(value) is not None
        if field == "name":
            return _NAME_RE.fullmatch(value) is not None
        if field == "month":
            return _MONTH_RE.fullmatch(value) is not None
        if field == "year":
            if _YEAR_RE.fullmatch(value) is None:
                return False
            year_num = int(value)
            return self._year <= year_num <= self._year + 3
        if field == "cvv":
            return _CVV_RE.fullmatch(value) is not None
        raise ValueError(f"Unknown field: {field}")

    def change(self, field: str, value: str) -> None:
        """Store raw field value without trimming and recompute validity."""
        self._values[field] = value
        self._valid[field] = self._is_valid(field, value)

    def blur(self, field: str) -> None:
        """Mark field as touched so validation errors become visible."""
        if field not in self._touched:
            raise ValueError(f"Unknown field: {field}")
        self._touched[field] = True

    def reset(self) -> None:
        """Clear all values and touched flags while keeping the injected year."""
        for field in _FIELD_ORDER:
            self._values[field] = ""
            self._touched[field] = False
            self._valid[field] = False

    def snapshot(self) -> PaymentSnapshot:
        """Return a detached snapshot of all field states and submit eligibility."""
        fields = {
            field: FieldState(
                value=self._values[field],
                touched=self._touched[field],
                valid=self._valid[field],
                error=(
                    _ERRORS[field]
                    if self._touched[field] and not self._valid[field]
                    else None
                ),
            )
            for field in _FIELD_ORDER
        }
        can_submit = all(
            self._valid[field] and self._touched[field] for field in _FIELD_ORDER
        )
        return PaymentSnapshot(fields=fields, canSubmit=can_submit)
