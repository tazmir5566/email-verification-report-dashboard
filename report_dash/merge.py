from .normalize import SEVERITY, STATUSES


def merge(rows):
    """Deduplicate by email. Same email in several reports -> one record.

    If reports disagree the most conservative status wins and `conflict` is True.
    Returns (records, duplicates_removed).
    """
    by = {}
    dup = 0
    for r in rows:
        e = by.setdefault(r["email"], {"email": r["email"], "results": []})
        if e["results"]:
            dup += 1
        e["results"].append({k: r[k] for k in ("provider", "status", "label", "reason")})
    out = []
    for e in by.values():
        sts = {x["status"] for x in e["results"]}
        final = next(s for s in SEVERITY if s in sts)
        out.append({"email": e["email"], "status": final, "conflict": len(sts) > 1,
                    "providers": sorted({x["provider"] for x in e["results"]}),
                    "reasons": [x["reason"] for x in e["results"] if x["reason"]]})
    out.sort(key=lambda x: x["email"])
    return out, dup


def metrics(records, duplicates, rejects):
    counts = {s: 0 for s in STATUSES}
    for r in records:
        counts[r["status"]] += 1
    n = len(records)
    pct = {s: (round(100 * counts[s] / n, 1) if n else 0.0) for s in STATUSES}
    domains = {}
    for r in records:
        d = r["email"].rsplit("@", 1)[1]
        domains[d] = domains.get(d, 0) + 1
    return {"unique_emails": n, "counts": counts, "percent": pct, "duplicates_removed": duplicates,
            "rejected_rows": len(rejects), "conflicts": sum(1 for r in records if r["conflict"]),
            "top_domains": sorted(domains.items(), key=lambda kv: (-kv[1], kv[0]))[:5]}
