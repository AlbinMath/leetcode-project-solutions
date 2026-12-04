from tests.fixture import run_case


def test_example_report():
    """Repeated sales count customers once and rank quantity separately from spend."""
    run_case("tests/cases.json", "example_report")


def test_empty_interval():
    """Empty intervals return zero totals; only the end-only sentinel includes the last supported sale date."""
    run_case("tests/cases.json", "empty_interval")


def test_filters_status_null_region_and_ties():
    """Verify status, exact case-sensitive region/item filters, null exclusions, ineligible rows, and UTF-8 byte tie-breaking."""
    run_case("tests/cases.json", "filters_status_null_region_and_ties")


def test_audit_budget_and_binding():
    """Enforce parameter binding for quote/wildcard strings and stay within the 32 + 3*k row budget."""
    run_case("tests/cases.json", "audit_budget_and_binding")


def test_validation_and_http_errors():
    """Validate numeric k spellings, date bounds, unknown fields, malformed JSON, and routing errors."""
    run_case("tests/cases.json", "validation_and_http_errors")
