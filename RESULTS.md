# Latest latency results

> **Disclosure:** this repo is maintained by ParlayAPI's founder. Every number below is produced by [`bench/probe_latency.py`](bench/probe_latency.py), which you can rerun yourself with no API keys. See [METHODOLOGY.md](METHODOLOGY.md) and the caveats before quoting anything.

Run date: **2026-12-21** (UTC, 2026-12-21T14:35:03.099190+00:00). Vantage point: `Linux-7.0.0-1024-azure-x86_64-with-glibc2.43` (a GitHub-hosted runner for scheduled runs). Raw samples: [`results/2026-12-21/latency.json`](results/2026-12-21/latency.json).

The clock includes the HTTP request and the probe's bounded body read. A 401 times an authentication refusal. A 429 times a rate-limit response. A 2xx records the HTTP status. Checking for a usable odds row or measuring quote age requires examining the data.

How can a request finish in half a second while a price is 85 seconds old at review? [Trace a fictional quote from its source update to review](https://jacobiusmakes.github.io/parlayapi-notebooks/quote-freshness/#can-i-tell-whether-the-api-took-84-seconds). Without the source timestamp, the client can still measure how long its request took.

| Provider | Target | HTTP statuses seen | HTTP replies / attempts | 2xx replies | p50 | p95 |
|---|---|---|---|---|---|---|
| ParlayAPI | keyless API endpoint /live/api/sports | [200] | 20/20 | 20 | 251 ms | 1272 ms |
| The Odds API | API edge: /v4/sports (returns 401 without key; measures edge round trip only) | [401] | 20/20 | 0 | 114 ms | 177 ms |
| OddsPapi | API edge: /v4/sports (returns 401 without key; measures edge round trip only) | [401] | 20/20 | 0 | 190 ms | 215 ms |
| SharpAPI | API edge: /api/v1/odds (returns 401 without key; measures edge round trip only) | [401, 429] | 20/20 | 0 | 133 ms | 188 ms |
| SportsGameOdds | API edge: /v2/sports (returns 401 without key; measures edge round trip only) | [401] | 20/20 | 0 | 186 ms | 1360 ms |
| TheRundown | keyless API endpoint /api/v2/sports | [200] | 20/20 | 20 | 136 ms | 178 ms |
| PinnFeed | API edge: /v1/sports (returns 401 without key; measures edge round trip only) | [401] | 20/20 | 0 | 489 ms | 549 ms |

The timing percentiles include every timed HTTP reply. [Download the run history as CSV](https://raw.githubusercontent.com/JacobiusMakes/odds-api-benchmarks/main/results/http-timing-history.csv) to filter by provider, target, date and status. [How to read the columns](METHODOLOGY.md#work-with-the-run-history)
