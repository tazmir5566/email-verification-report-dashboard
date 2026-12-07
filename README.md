# Email Verification Report Dashboard

Imports verification **reports that a provider already produced**, normalises their labels to `valid`, `invalid`, `catch-all` or `unknown`, removes duplicates, flags disagreements and builds a single self-contained HTML dashboard you can open locally. Demo data is synthetic.

> **Limits you should know**
> - **This tool verifies nothing.** It reads labels from a file. A `valid` here means "a report said so", not "the mailbox exists" or "mail will arrive".
> - Fixtures are invented addresses on the reserved `.example` TLD. The two "providers" are made up and their file formats are illustrative, not real vendor formats.
> - No network calls, no provider APIs, no email sending. The dashboard page loads nothing from the internet.
> - Real reports contain personal data. Keep them private; do not commit them.

![Dashboard preview](docs/preview.png)

```mermaid
flowchart LR
  A[provider_a CSV] --> N[Detect format<br/>and normalise labels]
  B[provider_b CSV] --> N
  N --> R[Reject bad rows<br/>unmapped label -> unknown]
  N --> M[Merge by email<br/>most conservative wins]
  M --> K[Metrics + conflicts]
  K --> H[Self-contained<br/>HTML dashboard]
```

## Quickstart

Python 3.10+, standard library only.

```bash
python -m report_dash build --out docs/demo.html data/provider_a_report.csv data/provider_b_report.csv
python -m unittest discover -s tests -t . -v
```

Open `docs/demo.html` in a browser. Filter by status, search by address, or show only records where reports disagree.

## Rules

| Rule | Behaviour |
|---|---|
| Label mapping | Each provider format maps its own labels to the four classes. An unmapped label becomes `unknown` and the reason is kept. |
| Bad rows | Rows that are not syntactically valid emails are rejected and listed with their line number. |
| Duplicates | Emails are lower-cased and merged. |
| Disagreement | If reports differ, the most conservative status wins (`invalid` > `unknown` > `catch-all` > `valid`) and the record is flagged. |

## Tests

18 tests cover format detection, label mapping, dedupe counts, conflict handling, metrics, HTML escaping (including a `</script>` breakout attempt), no remote resources, and the CLI.

## Known limits

- Only two synthetic formats exist. Adding a real vendor format means writing its mapping from that vendor's documentation.
- The dashboard was rendered and its filters exercised once by hand in headless Chrome (desktop and phone widths); there are no automated browser tests, and other browsers were not tried.

MIT licence. Part of the [B2B Lead Warriors portfolio](https://tazmir5566.github.io/tazmir5566/).
