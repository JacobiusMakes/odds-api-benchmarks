# Latest latency results

> **Disclosure:** this repo is maintained by ParlayAPI's founder. Every number below is produced by [`bench/probe_latency.py`](bench/probe_latency.py), which you can rerun yourself with no API keys. See [METHODOLOGY.md](METHODOLOGY.md) and the caveats before quoting anything.

Run date: **2026-11-30** (UTC, 2026-11-30T18:42:37.053518+00:00). Vantage point: `Linux-7.0.0-1018-aws-x86_64-with-glibc2.43` (a GitHub-hosted runner for scheduled runs). Raw samples: [`results/2026-11-30/latency.json`](results/2026-11-30/latency.json).

**Caveats, do not skip:** Single vantage point. Includes TLS + full response for small payloads. 401 responses measure auth-rejection latency, not data latency. Not comparable to odds update frequency. Rows whose status is 401 are not comparable to rows serving real data with a 200.

| Provider | What was measured | Statuses seen | p50 | p95 | Success rate | Sample size | Run date |
|---|---|---|---|---|---|---|---|
| ParlayAPI | keyless API endpoint /live/api/sports | [200] | 312 ms | 1459 ms | 20/20 | 20 | 2026-11-30 |
| The Odds API | API edge: /v4/sports (returns 401 without key; measures edge round trip only) | [401] | 30 ms | 47 ms | 20/20 | 20 | 2026-11-30 |
| OddsPapi | API edge: /v4/sports (returns 401 without key; measures edge round trip only) | [401] | 123 ms | 138 ms | 20/20 | 20 | 2026-11-30 |
| SharpAPI | API edge: /api/v1/odds (returns 401 without key; measures edge round trip only) | [401, 429] | 26 ms | 40 ms | 20/20 | 20 | 2026-11-30 |
| SportsGameOdds | API edge: /v2/sports (returns 401 without key; measures edge round trip only) | [401] | 61 ms | 92 ms | 20/20 | 20 | 2026-11-30 |
| TheRundown | keyless API endpoint /api/v2/sports | [200] | 26 ms | 53 ms | 20/20 | 20 | 2026-11-30 |
| PinnFeed | API edge: /v1/sports (returns 401 without key; measures edge round trip only) | [401] | 324 ms | 340 ms | 20/20 | 20 | 2026-11-30 |

A row's p50/p95 are the median and 95th percentile of total round-trip time over the sample; success rate is completed HTTP exchanges (any status) over attempts. History of all runs lives in [`results/`](results/).
