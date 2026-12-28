# /// script
# requires-python = ">=3.9"
# ///
"""Regenerate README.md from the newest results/<date>/ directory.

Every table cell traces to a committed JSON file produced by a probe script,
or to a vendor page cited with URL + read date. Do not hand-edit README.md;
edit the probes, the data files, or data/fairness_notes.md and re-run.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_vendors


def latest_date():
    dates = sorted(p.name for p in (ROOT / "results").iterdir() if p.is_dir())
    return dates[-1]


def load(date, name):
    with open(ROOT / "results" / date / f"{name}.json") as f:
        return json.load(f)


def yn(v):
    return "yes" if v else "no"


def main(date=None):
    use_snapshot = date is not None
    date = date or latest_date()
    unauth = load(date, "unauth")
    docs = load(date, "docs")
    lat = load(date, "latency")
    trans = load(date, "transparency")
    if use_snapshot:
        terms_file = f"results/{date}/free_tier.json"
    else:
        terms_file = "data/free_tier.json"
    free = json.loads((ROOT / terms_file).read_text())["vendors"]

    L = []
    A = L.append
    A("# odds-api-benchmarks")
    A("")
    A("[![ParlayAPI HTTP p50](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com"
      "%2FJacobiusMakes%2Fodds-api-benchmarks%2Fmain%2Fbadge-latency.json)](RESULTS.md) "
      "the badge shows ParlayAPI's median HTTP timing and observed statuses from one runner. See the "
      "full table with every vendor, caveats included, in [RESULTS.md](RESULTS.md).")
    A("")
    configured = load_vendors()
    links = []
    for vid, entry in unauth["vendors"].items():
        site = entry.get("site") or configured.get(vid, {}).get("site")
        links.append(f"[{entry['name']}]({site})" if site else entry["name"])
    A("Reproducible, no-key-required benchmarks of sports odds APIs: " + ", ".join(links) + ".")
    A("")
    A("> **Disclosure:** this repo is maintained by ParlayAPI's founder. That is exactly why "
      "every number here is produced by a script you can run yourself, from this repo alone, "
      "with no API keys and no accounts. If a cell is wrong, the probe or the citation is "
      "wrong, and a PR fixes it. **PRs from competitors are welcome and will be merged if honest.**")
    A("")
    A(f"Latest run: **{date}**, committed under [`results/{date}/`](results/{date}/). "
      "A GitHub Action re-runs the probes weekly. It is scheduled for Monday 06:00 UTC, "
      "and GitHub often starts it hours later. "
      "See [METHODOLOGY.md](METHODOLOGY.md) for scope and limitations, which are significant: "
      "v1 measures only what is measurable without paid keys. It says nothing about paid-tier "
      "data quality, odds accuracy, or update speed.")
    A("")
    A("## Can I get NBA odds without an API key?")
    A("")
    A("Yes. [ParlayAPI's public NBA preview](https://parlay-api.com/v1/try/basketball_nba/odds) "
      "returns up to five events, with a limit of 60 requests per hour per IP. "
      "The [December 14, 2026 observation](data/nba-preview-2026-12-14.json) contained 80 two-team "
      "moneyline pairs across five games and 16 source IDs. 66 pairs had market timestamps within "
      "60 seconds of receipt. This is one sample of our own API. It does not measure delivery "
      "delay, confirm that prices were actionable or rank vendors.")
    A("")
    A("For a new count, clone this repository ([Run it yourself](#run-it-yourself)) and run `python3 bench/nba_preview.py`: one request, no key. [Read the rules](METHODOLOGY.md#nba-preview) "
      "or [see the access comparison](https://jacobiusmakes.github.io/parlayapi-collections/nba-odds-api/).")
    A("")
    if (ROOT / "results" / date / "nba_preview.json").is_file():
        A(f"[Preview check for this run](results/{date}/nba_preview.json). "
          "A null sample means the request failed or the response could not be verified.")
        A("")
    A("[How many games had ten sources within a minute?](nba-coverage.md) "
      "Replay three saved NBA previews, change the cutoff and estimate the cost of collecting your own sample. "
      "[Português](nba-coverage.md#português) · [Français](nba-coverage.md#français)")
    A("")
    A("## Explore the published dataset")
    A("")
    A("[Compare the two latest runs in your browser]"
      "(https://jacobiusmakes.github.io/awesome-sports-betting-data/sports-api-timing-history/#compare-the-two-most-recent-runs) "
      "or [download the rolling CSV](results/http-timing-history.csv). "
      "Check the endpoint, HTTP status and runner platform beside each timing.")
    A("")
    A("Two endpoints had a median response time of about 26 ms on November 30. "
      "One returned HTTP 200 on all 20 requests. The other returned HTTP 401 and 429. "
      "[Compare the responses by provider and date]"
      "(https://jacobiusmakes.github.io/awesome-sports-betting-data/sports-api-timing-history/).")
    A("")
    A("The [fixed CSV edition]"
      "(https://github.com/JacobiusMakes/odds-api-benchmarks/releases/tag/http-timing-history-2026-11-30) "
      "covers 17 runs through November 30, 2026. "
      "[Cite this edition](CITATION.cff) when using its 104 observations.")
    A("")
    A("HTTP timing tells you how fast a server replied. Did both feeds quote the same spread? [Compare NBA odds from The Odds API and ParlayAPI](https://jacobiusmakes.github.io/parlayapi-collections/same-line/) using two local response files. The fictional example shows why a five-point win can split two quotes at 1.91.")
    A("")
    A("## Run it yourself")
    A("")
    A("```bash")
    A("git clone https://github.com/JacobiusMakes/odds-api-benchmarks")
    A("cd odds-api-benchmarks")
    A("python3 bench/run_all.py   # stdlib only; uv run bench/run_all.py also works")
    A("```")
    A("")
    A("That reruns every probe from your machine and regenerates this README from your results. "
      "It needs Python 3.9 or later and takes about two minutes. It rewrites tracked files, "
      "so use `git status` to see what changed.")
    A("")
    A("Run the offline tests with `python3 -m unittest discover bench`.")
    A("")

    # 1. Unauthenticated surface
    A("## 1. Try-before-signup surface (probed live)")
    A("")
    A(f"Single GET to each vendor's documented endpoints with **no API key**. "
      f"Raw outcomes in [`results/{date}/unauth.json`](results/{date}/unauth.json).")
    A("")
    A("| Vendor | Keyless endpoints found | Probe outcomes |")
    A("|---|---|---|")
    for vid in unauth["vendors"]:
        v = unauth["vendors"][vid]
        parts = []
        for p in v["probes"]:
            path = p["url"].split("://", 1)[1].split("?")[0]
            path = "/" + path.split("/", 1)[1] if "/" in path else path
            parts.append(f"`{p['status']}` {path}")
        A(f"| {v['name']} | {v['keyless_endpoints_found']} of {len(v['probes'])} probed | {'; '.join(parts)} |")
    A("")
    A("Probe targets and the docs page documenting each are listed in "
      "[`data/vendors.json`](data/vendors.json). If a vendor has a keyless endpoint this "
      "benchmark missed, PR the URL and it will be probed next run.")
    A("")

    # 2. Free tier terms
    A("## 2. Free tier terms (vendor claims, cited)")
    A("")
    A("Each provider describes its own plan. The citations give the date each page was read. "
      f"[Free-plan source data]({terms_file}). "
      "[Compare the same workload](METHODOLOGY.md#compare-the-same-workload).")
    A("")
    A("| Vendor | Free allowance | Card required | Free tier delay | Book count claim | Source |")
    A("|---|---|---|---|---|---|")
    for vid in unauth["vendors"]:
        f = free[vid]
        name = unauth["vendors"][vid]["name"]
        srcs = ", ".join(f"[{s['url'].split('//')[1].rstrip('/')}]({s['url']}) (read {s['read_date']})" for s in f["sources"])
        A(f"| {name} | {f['free_allowance']} | {f['card_required']} | {f['free_tier_delay']} | {f['book_count_claim']} | {srcs} |")
    A("")

    # 3. Docs signals
    A("## 3. Docs quality signals (probed live)")
    A("")
    A(f"Raw outcomes in [`results/{date}/docs.json`](results/{date}/docs.json). "
      "\"no\" means not found at the candidate URLs in `data/vendors.json`; "
      "PR the correct URL if one exists elsewhere.")
    A("")
    A("| Vendor | Machine-readable OpenAPI spec | llms.txt |")
    A("|---|---|---|")
    for vid in unauth["vendors"]:
        d = docs["vendors"][vid]
        oa = d["openapi_spec"]["found"]
        ll = d["llms_txt"]["found"]
        A(f"| {d['name']} | {f'yes ([spec]({oa}))' if oa else 'not found at probed URLs'} | {f'yes ([llms.txt]({ll}))' if ll else 'not found at probed URLs'} |")
    A("")

    # 4. Transparency
    A("## 4. Transparency (probed live)")
    A("")
    A(f"Raw outcomes in [`results/{date}/transparency.json`](results/{date}/transparency.json). "
      "History columns are shallow keyword checks against the fetched HTML; JS-rendered "
      "status pages can under-report, so treat a \"no\" here as \"not detected\", not \"absent\".")
    A("")
    A("| Vendor | Public status page | Uptime history detected | Incident/update history detected |")
    A("|---|---|---|---|")
    for vid in unauth["vendors"]:
        t = trans["vendors"][vid]
        sp = t["status_page"]["found"]
        A(f"| {t['name']} | {f'yes ([link]({sp}))' if sp else 'not found at probed URLs'} | "
          f"{yn(t['uptime_history_keyword_seen']) if sp else 'n/a'} | "
          f"{yn(t['incident_history_keyword_seen']) if sp else 'n/a'} |")
    A("")

    # 5. Latency
    A("## 5. Public endpoint latency, one vantage point (probed live)")
    A("")
    A("[Download the public HTTP timing history (CSV)](https://raw.githubusercontent.com/"
      "JacobiusMakes/odds-api-benchmarks/main/results/http-timing-history.csv). Each row covers one "
      "provider and target in a dated run. [Column guide and example](METHODOLOGY.md#work-with-the-run-history)")
    A("")
    A(f"n={lat['n_per_target']} sequential GETs per target, median and p90 of total round-trip time. "
      f"Raw samples context in [`results/{date}/latency.json`](results/{date}/latency.json). "
      "A p50/p95 summary with HTTP replies, attempts and 2xx counts is regenerated into [RESULTS.md](RESULTS.md) "
      "on every run, along with the badge data in `badge-latency.json`.")
    A("")
    A("Timings include HTTP refusals. The current probe reads up to 64 KiB on the ordinary response path and 2 KiB on HTTP errors. Each run records its own platform and endpoint.")
    A("")
    A("| Vendor | Target | Statuses seen | Median | p90 |")
    A("|---|---|---|---|---|")
    for vid in unauth["vendors"]:
        e = lat["vendors"][vid]
        med = f"{e['median_s'] * 1000:.0f} ms" if e["median_s"] is not None else "n/a"
        p90 = f"{e['p90_s'] * 1000:.0f} ms" if e["p90_s"] is not None else "n/a"
        A(f"| {e['name']} | {e['target']} | {e['response_statuses_seen']} | {med} | {p90} |")
    A("")

    # Fairness notes, maintained by hand in data/fairness_notes.md
    notes = (ROOT / "data" / "fairness_notes.md").read_text().strip()
    A(notes)
    A("")
    A("## Contributing")
    A("")
    A("PRs welcome, including and especially from the vendors benchmarked here. Ground rules: "
      "every claim needs either a probe script that reproduces it or a citation to a vendor's "
      "own page with URL and read date. Fixes to probe targets, added vendors, and corrections "
      "to stale free-tier terms are all fair game. Marketing copy is not.")
    A("")
    A("## License")
    A("")
    A("MIT. Results data is factual output of the probes and carries no warranty.")
    A("")

    readme = "\n".join(L)
    for bad in ("\u2014", "\u2013"):
        assert bad not in readme, "em/en dash found in generated README"
    (ROOT / "README.md").write_text(readme)
    print(f"wrote {ROOT / 'README.md'} from results/{date}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
