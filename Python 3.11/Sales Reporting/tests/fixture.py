import http.client
import json
import tempfile
import threading
from pathlib import Path

from support import Context, server


def check(actual, expected):
    """Check documented fields, distinguishing booleans from numbers."""
    if isinstance(expected, dict):
        assert isinstance(actual, dict), "expected object"
        for key, value in expected.items():
            assert key in actual, "missing response field: " + key
            check(actual[key], value)
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), (
            "different arrays"
        )
        for first, second in zip(actual, expected):
            check(first, second)
    else:
        assert isinstance(actual, bool) == isinstance(expected, bool), (
            "boolean/number mismatch"
        )
        assert actual == expected, (actual, expected)


def run_case(filename, name):
    """Exercise the real HTTP adapter and isolated SQLite database."""
    fixture = next(
        c for c in json.loads(Path(filename).read_text()) if c["name"] == name
    )
    documents = list(fixture["documents"])
    padding = fixture.get("padding")
    if padding:
        for index in range(padding["count"]):
            customer = padding["prefix"] + str(index)
            documents.append(
                {
                    **padding["template"],
                    "customerId": customer,
                    "customerName": "Hidden " + customer,
                }
            )
    with tempfile.TemporaryDirectory(prefix="salescase-") as directory:
        context = Context(directory)
        listener = None
        try:
            context.prepare(documents)
            listener = server(context)
            thread = threading.Thread(target=listener.serve_forever, daemon=True)
            thread.start()
            for step in fixture["steps"]:
                if "audit" in step:
                    records = [
                        json.loads(line)
                        for line in (context.root / "query-trace.jsonl")
                        .read_text()
                        .splitlines()
                    ]
                    assert (
                        records
                        and sum(r["rows"] for r in records) <= step["audit"]["max_rows"]
                    ), "result-row budget"
                    literal = step["audit"]["forbidden"]
                    assert all(literal not in r["statement"] for r in records), (
                        "interpolated request value"
                    )
                    assert any(
                        literal in json.dumps(r["parameters"]) for r in records
                    ), "unbound request value"
                    continue
                body = (
                    json.dumps(step["json"], ensure_ascii=False).encode()
                    if "json" in step
                    else step.get("raw", "").encode()
                )
                headers = (
                    {"Content-Type": step.get("content_type", "application/json")}
                    if "json" in step or "content_type" in step
                    else {}
                )
                connection = http.client.HTTPConnection(
                    "127.0.0.1", listener.server_port, timeout=10
                )
                try:
                    connection.request(
                        step.get("method", "POST"), step["path"], body, headers
                    )
                    response = connection.getresponse()
                    payload = response.read()
                    assert response.status == step["status"], (
                        response.status,
                        step["status"],
                        payload,
                    )
                    check(json.loads(payload), step["expect"])
                finally:
                    connection.close()
        finally:
            if listener is not None:
                listener.shutdown()
                listener.server_close()
                thread.join(2)
            context.cleanup()
