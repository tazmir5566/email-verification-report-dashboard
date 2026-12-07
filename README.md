# Email Verification Report Dashboard

<!-- brand:cover -->
![Cover graphic for Email Verification Report Dashboard: navy background, the B2B Lead Warriors name in teal and a small network of connected points](docs/cover.svg)
<!-- /brand:cover -->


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

18 core tests (plus 6 branding and sample-output tests) cover format detection, label mapping, dedupe counts, conflict handling, metrics, HTML escaping (including a `</script>` breakout attempt), no remote resources, and the CLI.

## Known limits

- Only two synthetic formats exist. Adding a real vendor format means writing its mapping from that vendor's documentation.
- The dashboard was rendered and its filters exercised once by hand in headless Chrome (desktop and phone widths); there are no automated browser tests, and other browsers were not tried.

MIT licence. Part of the [B2B Lead Warriors portfolio](https://tazmir5566.github.io/tazmir5566/).

<!-- brand:start -->
## Business problem

Verification reports from different providers use different labels, repeat addresses and sometimes disagree, which makes list quality hard to judge.

## Approach

Import each report, map its labels to four neutral classes, merge duplicates (the most cautious status wins when reports disagree) and show the result in one local dashboard.

## Sample output (demo)

![Demo output chart for Email Verification Report Dashboard on synthetic data: merged report summary, with the figures listed in the table below](docs/sample-output.svg)

The same figures as text (demo, synthetic data; produced by this repository's code, two synthetic provider reports):

| Measure | Value |
| --- | --- |
| Unique emails | 10 |
| Duplicates removed | 5 |
| Reports disagree | 1 |
| Rows rejected | 1 |
| Status labels copied from reports: valid | 4 |
| Status labels copied from reports: invalid | 2 |
| Status labels copied from reports: catch-all | 1 |
| Status labels copied from reports: unknown | 3 |

Regenerate the image with `python -m tools.make_sample_output`; a test fails if the committed image no longer matches what the code produces.

## Features

- Two synthetic provider formats, auto-detected
- Four classes: valid, invalid, catch-all, unknown
- Conflict flags and rejected-row list
- Self-contained interactive HTML dashboard (filter, search, conflicts only)

## Test evidence

- Command: `python -m unittest discover -s tests -t . -v`
- 24 automated tests, all passing in a local run on December 8, 2026. The same command runs in GitHub Actions on every push.
- Included: tests that check the sample-output image is reproducible from the code, the cover is accessible, and the README keeps its business links.
- Limitation: This tool verifies nothing. It only reads labels from synthetic report files and makes no deliverability claim.

## Client benefits

- One clear picture from several reports
- Disagreements are surfaced instead of averaged away
- No data leaves your machine

These describe what the method provides on a sample, not results achieved for any client.

## Work with me

Need lead research, data cleaning or CRM-ready enrichment done carefully? [B2B Lead Warriors](https://www.b2bleadwarriors.com/) · [Contact](https://www.b2bleadwarriors.com/contact/) · [Upwork profile](https://www.upwork.com/freelancers/tazmirleadgenerationdatamining)

Upwork figures as of December 8, 2026, from an account screenshot provided by Tazmir Hossain: Top Rated Plus, 99% Job Success, $200K+ earned, 680+ total jobs (all contracts, not only completed ones), 17,500+ hours. This repository is a demonstration on synthetic data, not client work.
<!-- /brand:end -->
