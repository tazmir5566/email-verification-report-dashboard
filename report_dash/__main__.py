import argparse
import json
import sys
from pathlib import Path

from .html import render
from .merge import merge, metrics
from .normalize import read_report


def build(paths):
    rows, rejects, sources = [], [], []
    for p in paths:
        prov, r, rej = read_report(p)
        rows += r
        rejects += rej
        sources.append(f"{Path(p).name} ({prov})")
    records, dup = merge(rows)
    return records, metrics(records, dup, rejects), rejects, sources


def main(argv=None):
    ap = argparse.ArgumentParser(prog="report_dash")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build a self-contained HTML dashboard")
    b.add_argument("reports", nargs="+")
    b.add_argument("--out", required=True)
    b.add_argument("--json", help="also write metrics JSON here")
    a = ap.parse_args(argv)
    try:
        records, m, rejects, sources = build(a.reports)
    except (ValueError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(records, m, rejects, sources), encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(m, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"unique": m["unique_emails"], **m["counts"], "conflicts": m["conflicts"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
