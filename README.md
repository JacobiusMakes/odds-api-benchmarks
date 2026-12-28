# odds-api-benchmarks

[![ParlayAPI HTTP p50](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FJacobiusMakes%2Fodds-api-benchmarks%2Fmain%2Fbadge-latency.json)](RESULTS.md) the badge shows ParlayAPI's median HTTP timing and observed statuses from one runner. See the full table with every vendor, caveats included, in [RESULTS.md](RESULTS.md).

Reproducible, no-key-required benchmarks of sports odds APIs: [ParlayAPI](https://parlay-api.com), [The Odds API](https://the-odds-api.com), [OddsPapi](https://oddspapi.io), [SharpAPI](https://sharpapi.io), [SportsGameOdds](https://sportsgameodds.com), [TheRundown](https://therundown.io), [PinnFeed](https://pinnfeed.io).

> **Disclosure:** this repo is maintained by ParlayAPI's founder. That is exactly why every number here is produced by a script you can run yourself, from this repo alone, with no API keys and no accounts. If a cell is wrong, the probe or the citation is wrong, and a PR fixes it. **PRs from competitors are welcome and will be merged if honest.**

Latest run: **2026-12-28**, committed under [`results/2026-12-28/`](results/2026-12-28/). A GitHub Action re-runs the probes weekly. It is scheduled for Monday 06:00 UTC, and GitHub often starts it hours later. See [METHODOLOGY.md](METHODOLOGY.md) for scope and limitations, which are significant: v1 measures only what is measurable without paid keys. It says nothing about paid-tier data quality, odds accuracy, or update speed.

## Can I get NBA odds without an API key?

Yes. [ParlayAPI's public NBA preview](https://parlay-api.com/v1/try/basketball_nba/odds) returns up to five events, with a limit of 60 requests per hour per IP. The [December 14, 2026 observation](data/nba-preview-2026-12-14.json) contained 80 two-team moneyline pairs across five games and 16 source IDs. 66 pairs had market timestamps within 60 seconds of receipt. This is one sample of our own API. It does not measure delivery delay, confirm that prices were actionable or rank vendors.

For a new count, clone this repository ([Run it yourself](#run-it-yourself)) and run `python3 bench/nba_preview.py`: one request, no key. [Read the rules](METHODOLOGY.md#nba-preview) or [see the access comparison](https://jacobiusmakes.github.io/parlayapi-collections/nba-odds-api/).

[Preview check for this run](results/2026-12-28/nba_preview.json). A null sample means the request failed or the response could not be verified.

[How many games had ten sources within a minute?](nba-coverage.md) Replay three saved NBA previews, change the cutoff and estimate the cost of collecting your own sample. [Português](nba-coverage.md#português) · [Français](nba-coverage.md#français)

## Explore the published dataset

[Compare the two latest runs in your browser](https://jacobiusmakes.github.io/awesome-sports-betting-data/sports-api-timing-history/#compare-the-two-most-recent-runs) or [download the rolling CSV](results/http-timing-history.csv). Check the endpoint, HTTP status and runner platform beside each timing.

Two endpoints had a median response time of about 26 ms on November 30. One returned HTTP 200 on all 20 requests. The other returned HTTP 401 and 429. [Compare the responses by provider and date](https://jacobiusmakes.github.io/awesome-sports-betting-data/sports-api-timing-history/).

The [fixed CSV edition](https://github.com/JacobiusMakes/odds-api-benchmarks/releases/tag/http-timing-history-2026-11-30) covers 17 runs through November 30, 2026. [Cite this edition](CITATION.cff) when using its 104 observations.

HTTP timing tells you how fast a server replied. Did both feeds quote the same spread? [Compare NBA odds from The Odds API and ParlayAPI](https://jacobiusmakes.github.io/parlayapi-collections/same-line/) using two local response files. The fictional example shows why a five-point win can split two quotes at 1.91.

## Run it yourself

```bash
git clone https://github.com/JacobiusMakes/odds-api-benchmarks
cd odds-api-benchmarks
python3 bench/run_all.py   # stdlib only; uv run bench/run_all.py also works
```

That reruns every probe from your machine and regenerates this README from your results. It needs Python 3.9 or later and takes about two minutes. It rewrites tracked files, so use `git status` to see what changed.

Run the offline tests with `python3 -m unittest discover bench`.

## 1. Try-before-signup surface (probed live)

Single GET to each vendor's documented endpoints with **no API key**. Raw outcomes in [`results/2026-12-28/unauth.json`](results/2026-12-28/unauth.json).

| Vendor | Keyless endpoints found | Probe outcomes |
|---|---|---|
| ParlayAPI | 6 of 6 probed | `200` /v1/sandbox/sports; `200` /live/api/sports; `200` /v1/meta/credit-costs; `200` /v1/meta/source-quality; `200` /v1/calc/kelly; `200` /v1/prediction-markets/search |
| The Odds API | 0 of 1 probed | `401` /v4/sports |
| OddsPapi | 0 of 1 probed | `401` /v4/sports |
| SharpAPI | 0 of 1 probed | `401` /api/v1/odds |
| SportsGameOdds | 0 of 1 probed | `401` /v2/sports |
| TheRundown | 2 of 2 probed | `200` /api/v2/sports; `200` /api/v2/affiliates |
| PinnFeed | 1 of 2 probed | `401` /v1/sports; `200` /health |

Probe targets and the docs page documenting each are listed in [`data/vendors.json`](data/vendors.json). If a vendor has a keyless endpoint this benchmark missed, PR the URL and it will be probed next run.

## 2. Free tier terms (vendor claims, cited)

Each provider describes its own plan. The citations give the date each page was read. [Free-plan source data](results/2026-12-28/free_tier.json). [Compare the same workload](METHODOLOGY.md#compare-the-same-workload).

| Vendor | Free allowance | Card required | Free tier delay | Book count claim | Source |
|---|---|---|---|---|---|
| ParlayAPI | 1,000 credits per month. Cost depends on the route and requested scope. | No | The pricing page gives no uniform free-tier quote delay. Historical lookback is up to 48 hours where rows exist. | About 30 sources across the catalogue, including sportsbooks, exchanges and fantasy apps. Coverage varies by fixture and market. | [parlay-api.com/pricing](https://parlay-api.com/pricing) (read 2026-12-01), [parlay-api.com](https://parlay-api.com/) (read 2026-12-01) |
| The Odds API | 500 credits per month on Starter. | Unspecified on the cited page | Unspecified on the cited page. Historical odds start on paid plans. | 100+ bookmakers across the service. Starter includes most bookmakers. | [the-odds-api.com](https://the-odds-api.com/) (read 2026-12-01), [the-odds-api.com/liveapi/guides/v4](https://the-odds-api.com/liveapi/guides/v4/) (read 2026-12-01) |
| OddsPapi | 250 requests per month on Free. Includes pre-game REST and historical data. | No | The pricing page gives no fixed free-tier delay. | The Free plan lists unrestricted sport and bookmaker selection. The homepage advertises 300+ bookmakers across the service. | [oddspapi.io/us/pricing](https://oddspapi.io/us/pricing) (read 2026-12-01), [oddspapi.io/us](https://oddspapi.io/us) (read 2026-12-01) |
| SharpAPI | 12 requests per minute on Free. | No for Free. Paid trials require a card. | 60 seconds. The provider describes Free as suitable for pre-match evaluation. | Free includes DraftKings and FanDuel. Paid plans list 5, 15 or 25 sportsbooks. | [sharpapi.io/pricing](https://sharpapi.io/pricing) (read 2026-12-01) |
| SportsGameOdds | 2,500 objects per month and 10 requests per minute on Amateur. | Unspecified on the cited page | 10-minute update interval on Amateur. | 9 bookmakers and 8 leagues on Amateur. Pro lists 82 bookmakers. | [sportsgameodds.com/pricing](https://sportsgameodds.com/pricing) (read 2026-12-01) |
| TheRundown | 20,000 data points per day, up to 200,000 per month. Rate limit of 1 request per second. | No | 5 minutes on Free. The plan covers pre-match odds. | Free includes DraftKings, FanDuel and BetMGM. | [therundown.io/pricing/api](https://therundown.io/pricing/api) (read 2026-12-01) |
| PinnFeed | 1,000 REST requests per day on Free with two selected sports and main markets. | No for Free. Paid trials require a card. | 30 seconds on Free REST snapshots. | Pinnacle. | [pinnfeed.io/pricing](https://pinnfeed.io/pricing) (read 2026-12-01) |

## 3. Docs quality signals (probed live)

Raw outcomes in [`results/2026-12-28/docs.json`](results/2026-12-28/docs.json). "no" means not found at the candidate URLs in `data/vendors.json`; PR the correct URL if one exists elsewhere.

| Vendor | Machine-readable OpenAPI spec | llms.txt |
|---|---|---|
| ParlayAPI | yes ([spec](https://parlay-api.com/openapi.json)) | yes ([llms.txt](https://parlay-api.com/llms.txt)) |
| The Odds API | not found at probed URLs | yes ([llms.txt](https://the-odds-api.com/llms.txt)) |
| OddsPapi | not found at probed URLs | yes ([llms.txt](https://oddspapi.io/llms.txt)) |
| SharpAPI | yes ([spec](https://docs.sharpapi.io/openapi.json)) | yes ([llms.txt](https://sharpapi.io/llms.txt)) |
| SportsGameOdds | yes ([spec](https://sportsgameodds.com/openapi.json)) | yes ([llms.txt](https://sportsgameodds.com/llms.txt)) |
| TheRundown | not found at probed URLs | yes ([llms.txt](https://therundown.io/llms.txt)) |
| PinnFeed | yes ([spec](https://pinnfeed.io/openapi.json)) | yes ([llms.txt](https://pinnfeed.io/llms.txt)) |

## 4. Transparency (probed live)

Raw outcomes in [`results/2026-12-28/transparency.json`](results/2026-12-28/transparency.json). History columns are shallow keyword checks against the fetched HTML; JS-rendered status pages can under-report, so treat a "no" here as "not detected", not "absent".

| Vendor | Public status page | Uptime history detected | Incident/update history detected |
|---|---|---|---|
| ParlayAPI | yes ([link](https://parlay-api.com/status)) | yes | yes |
| The Odds API | yes ([link](https://status.the-odds-api.com/)) | yes | yes |
| OddsPapi | not found at probed URLs | n/a | n/a |
| SharpAPI | yes ([link](https://status.sharpapi.io/)) | yes | yes |
| SportsGameOdds | not found at probed URLs | n/a | n/a |
| TheRundown | not found at probed URLs | n/a | n/a |
| PinnFeed | yes ([link](https://pinnfeed.io/health)) | no | no |

## 5. Public endpoint latency, one vantage point (probed live)

[Download the public HTTP timing history (CSV)](https://raw.githubusercontent.com/JacobiusMakes/odds-api-benchmarks/main/results/http-timing-history.csv). Each row covers one provider and target in a dated run. [Column guide and example](METHODOLOGY.md#work-with-the-run-history)

n=20 sequential GETs per target, median and p90 of total round-trip time. Raw samples context in [`results/2026-12-28/latency.json`](results/2026-12-28/latency.json). A p50/p95 summary with HTTP replies, attempts and 2xx counts is regenerated into [RESULTS.md](RESULTS.md) on every run, along with the badge data in `badge-latency.json`.

Timings include HTTP refusals. The current probe reads up to 64 KiB on the ordinary response path and 2 KiB on HTTP errors. Each run records its own platform and endpoint.

| Vendor | Target | Statuses seen | Median | p90 |
|---|---|---|---|---|
| ParlayAPI | keyless API endpoint /live/api/sports | [200] | 345 ms | 1151 ms |
| The Odds API | API edge: /v4/sports (returns 401 without key; measures edge round trip only) | [401] | 106 ms | 157 ms |
| OddsPapi | API edge: /v4/sports (returns 401 without key; measures edge round trip only) | [401] | 184 ms | 221 ms |
| SharpAPI | API edge: /api/v1/odds (returns 401 without key; measures edge round trip only) | [401, 429] | 124 ms | 150 ms |
| SportsGameOdds | API edge: /v2/sports (returns 401 without key; measures edge round trip only) | [401] | 90 ms | 100 ms |
| TheRundown | keyless API endpoint /api/v2/sports | [200] | 102 ms | 128 ms |
| PinnFeed | API edge: /v1/sports (returns 401 without key; measures edge round trip only) | [401] | 460 ms | 557 ms |

## Fairness notes: what each vendor does well

A benchmark maintained by one vendor's founder owes you this section. Based on the latest committed results and the cited vendor pages:

- **The Odds API** runs a public status page with visible uptime history and status update history, which ParlayAPI's status page does not show (it shows current per-source freshness, not historical uptime, and links an incident list as JSON). Its free tier requires no configuration and its pricing page states plan sizes in one screen.
- **SharpAPI** offers a free tier of 12 requests/min with no stated monthly cap (roughly 17,280/day if sustained), publishes a public status page, an llms.txt, and a machine-readable OpenAPI spec that this benchmark's probes validated.
- **TheRundown** offers the largest stated daily free allowance in this comparison (20,000 data points/day per its pricing page), covers prediction-market exchanges (Kalshi, Polymarket, Novig, ProphetX), and its reference endpoints answered keyless probes with real JSON. It has also been the fastest keyless-200 endpoint in this repo's latency probe, faster than ParlayAPI's keyless endpoint in recent committed runs; see the latest latency table and [RESULTS.md](RESULTS.md) for current numbers.
- **OddsPapi** claims the largest bookmaker count in this comparison (300+ per its own pages, including sharp books and exchanges) and publishes an llms.txt. Its build-your-own pricing calculator lets you pay for only the books and sports you need.
- **SportsGameOdds** publishes both an llms.txt and a machine-readable OpenAPI spec that this benchmark's probes validated, and prices per event object rather than per market/book combination, which can be materially cheaper for wide market coverage; its pricing page states plan terms plainly.
- **ParlayAPI** (the maintainer's product) answered the most keyless probes in this run, but the probe list is curated by the maintainer (competitor keyless endpoints are added by PR), and note what it lacks versus the others: its status page shows no uptime history, its own count (about 30 sportsbooks, exchanges and fantasy apps) is smaller than the bookmaker counts of The Odds API (100+), OddsPapi (300+) and SportsGameOdds (82 on Pro), and its keyless endpoint has not been the fastest in this repo's own latency probe.

If any of this is stale or wrong, open a PR with the vendor's current page and read date.

## Contributing

PRs welcome, including and especially from the vendors benchmarked here. Ground rules: every claim needs either a probe script that reproduces it or a citation to a vendor's own page with URL and read date. Fixes to probe targets, added vendors, and corrections to stale free-tier terms are all fair game. Marketing copy is not.

## License

MIT. Results data is factual output of the probes and carries no warranty.
