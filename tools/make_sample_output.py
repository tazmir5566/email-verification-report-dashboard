"""Regenerates docs/sample-output.svg from this repository's own code and synthetic data (no network, no randomness)."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.brand_svg import sample_output  # noqa: E402

from report_dash.__main__ import build as build_report


def data():
    _, m, _, _ = build_report([ROOT / "data/provider_a_report.csv", ROOT / "data/provider_b_report.csv"])
    c = m["counts"]
    return dict(title="Merged report summary", source_note="two synthetic provider reports",
                stats=[("Unique emails", m["unique_emails"]), ("Duplicates removed", m["duplicates_removed"]), ("Reports disagree", m["conflicts"]), ("Rows rejected", m["rejected_rows"])],
                bars=[("valid", c["valid"]), ("invalid", c["invalid"]), ("catch-all", c["catch_all"]), ("unknown", c["unknown"])], bars_title="Status labels copied from reports")


def build():
    return sample_output(**data())


if __name__ == "__main__":
    (ROOT / "docs" / "sample-output.svg").write_text(build(), encoding="utf-8")
    print("wrote docs/sample-output.svg")
