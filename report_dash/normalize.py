"""Map provider-specific result labels to four neutral classes.

These are labels copied from a report, not facts this code established.
"""
import csv
import re

STATUSES = ("valid", "invalid", "catch_all", "unknown")
# Conservative order used when two reports disagree: the first match wins.
SEVERITY = ("invalid", "unknown", "catch_all", "valid")

# Each synthetic "provider" has its own column names and vocabulary.
PROVIDERS = {
    "provider_a": {
        "email": "email", "status": "status", "reason": "reason",
        "map": {"deliverable": "valid", "undeliverable": "invalid", "risky": "catch_all", "unknown": "unknown"},
    },
    "provider_b": {
        "email": "address", "status": "result", "reason": "sub_status",
        "map": {"ok": "valid", "bad": "invalid", "accept_all": "catch_all", "unverifiable": "unknown"},
    },
}

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def detect_provider(header):
    h = set(header)
    for name, spec in PROVIDERS.items():
        if {spec["email"], spec["status"]} <= h:
            return name
    return None


def read_report(path):
    """Return (provider, rows, rejects). Unmapped labels become 'unknown' and are counted as rejects-with-reason."""
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        prov = detect_provider(r.fieldnames or [])
        if prov is None:
            raise ValueError(f"{path}: columns not recognised as any known provider format")
        spec = PROVIDERS[prov]
        rows, rejects = [], []
        for i, raw in enumerate(r, start=2):
            email = (raw.get(spec["email"]) or "").strip().lower()
            if not _EMAIL.match(email):
                rejects.append({"line": i, "provider": prov, "value": email, "reason": "not a syntactically valid email"})
                continue
            label = (raw.get(spec["status"]) or "").strip().lower()
            status = spec["map"].get(label)
            note = (raw.get(spec["reason"]) or "").strip()
            if status is None:
                note = f"unmapped label {label!r}" + (f"; {note}" if note else "")
                status = "unknown"
            rows.append({"email": email, "provider": prov, "status": status, "label": label, "reason": note})
    return prov, rows, rejects
