# n11.com Search Module — Locust Load Test (Case Study)

**Goal:** Investigate the header search flow and post-search **listing page** behavior on [n11.com](https://www.n11.com/) using load-test scenarios. HTTP scenarios are implemented with Locust.

## Scenarios

| Scenario | Description | Task weight |
|----------|-------------|---------------|
| **A — Home → search listing** | Load the home page (`GET /`) for header/session context, then the results listing via `GET /arama?q=...` | 3 |
| **B — Direct search listing** | Only `GET /arama?q=...` (user lands directly on the search URL) | 1 |

Requests are grouped with `name`: `GET /`, `GET /arama?q=*` (single rows in Locust statistics).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running

**Web UI** (default `locust.conf`: 1 user, n11 host):

```bash
locust
```

In the browser: `http://localhost:8089/`

**Single user, time-limited, console (headless):**

```bash
locust --headless -u 1 -r 1 -t 60s
```

**Open generated HTML report:**

```bash
open reports/report.html
```

**Run test and auto-open that run's report:**

```bash
./run_report.sh
```

Optional examples:

```bash
# custom runtime
./run_report.sh -t 60s

# generate report but do not open automatically
./run_report.sh --no-open
```

If all requests fail, Locust usually exits with code **1** (headless / CI). For version-specific exit-code options, see `locust --help` or the [Locust documentation](https://docs.locust.io/).

## Files

| File | Purpose |
|------|---------|
| `locustfile.py` | User class and scenarios |
| `locust.conf` | Default host and user count |
| `run_report.sh` | Runs headless test, creates timestamped HTML report, opens it |
| `requirements.txt` | Pinned dependency versions |
| `.gitignore` | Virtual env and cache files |

## Troubleshooting

**`ImportError: cannot import name 'create_urllib3_context' from 'urllib3.util'`**  
Locust needs **urllib3 2.2+**. Install dependencies from this repo (includes a compatible `urllib3`):

```bash
pip install -r requirements.txt
```

Prefer a **virtual environment** so this does not clash with other tools (e.g. older Selenium stacks that pin `urllib3` 1.26).

## Note

This repository is for learning / case-study use. Before load-testing a live site, follow the relevant organization’s policies and legal requirements.