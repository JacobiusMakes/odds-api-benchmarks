# Would you keep all five NBA games?

Suppose your model needs prices on both teams from at least ten sources per game. You discard any pair whose market timestamp is over a minute old when you receive it.

On December 28, 2026, the ParlayAPI public preview returned **70 pairs across five games**. An average of 14 sounds comfortable. The actual counts after the time filter were **9, 10, 9, 11 and 0**. Only games 2 and 4 made the cut.

[Run the check](#replay) · [Português](#português) · [Français](#français)

## What changes at two minutes?

Each cell shows how many of the five games had ten or more qualifying source IDs. The links open the original aggregate observations from 2026, in UTC.

| Sample | All valid pairs, by game | 60 s or less | 120 s or less |
|---|---|---:|---:|
| [Dec 15](results/2026-12-15/nba_preview.json) | 15, 15, 16, 16, 15 | 2/5 | 3/5 |
| [Dec 21](results/2026-12-21/nba_preview.json) | 16, 16, 16, 16, 15 | 5/5 | 5/5 |
| [Dec 28](results/2026-12-28/nba_preview.json) | 17, 16, 17, 17, 3 | 2/5 | 4/5 |

Across these snapshots the count rose from **9 of 15** game observations to **12 of 15**. Look at the fifth game on December 28. It had just three pairs before the age filter, so even dropping the filter entirely wouldn't get you to ten.

Select the cutoff your model can tolerate before looking at results. Keep skipped games in your log so you can see which games your backtest leaves out.

## Replay

From a [local copy of this repository](README.md#run-it-yourself), run this in Python 3.9 or later. Change `minimum` to match your model. It works offline.

```python
import json
from pathlib import Path

minimum = 10
for day in ("2026-12-15", "2026-12-21", "2026-12-28"):
    path = Path("results") / day / "nba_preview.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    sample = record.get("sample")
    if record.get("status") != 200 or not sample:
        print(day, "unverified response")
        continue
    games = sample["games"]
    if not games:
        print(day, "no games in preview")
        continue
    for seconds in (60, 120):
        counts = [g[f"within_{seconds}s"] for g in games]
        passed = sum(n >= minimum for n in counts)
        print(day, seconds, counts, f"{passed}/{len(games)}")
```

For a new snapshot, run `python3 bench/nba_preview.py` once. Look under `sample.games` for `pairs`, `within_60s` and `within_120s`. Game numbers follow response order and cannot identify the same game in a later request.

The [counting rules](METHODOLOGY.md#nba-preview) require a unique source key within each game, two team moneyline prices and a valid market timestamp. Source IDs can include several types of venue. Age is measured against the receiving computer's clock. Neither a recent timestamp nor a fast HTTP response proves that a bet was available. Three small previews from one provider cannot rank feeds or estimate season coverage.

## What would a month of checks cost?

Replaying these files uses zero credits. For a separate **authenticated** NBA schedule, assume one pregame moneyline request for one region per minute, billed at one credit per request. Start at 7 pm and stop before 10 pm. That's 180 calls per night for the first page, even if your model skips every game.

* [Five nights, 900 credits](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=3&days=5&live=0&utm_source=github&utm_medium=benchmark&utm_campaign=bench_nba_en&utm_content=nights_5#plan) fits Free.
* [Twenty nights, 3,600 credits](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=3&days=20&live=0&utm_source=github&utm_medium=benchmark&utm_campaign=bench_nba_en&utm_content=nights_20#plan) fits Starter.

ParlayAPI maintains this repository. Both links open its calculator with the schedule filled in. Add extra pages, retries and other billed requests to your estimate. Checking every minute cannot make an older price newer.

## Português

**Quantos jogos da NBA sobrariam se você exigisse dez fontes por jogo?** Na amostra de 28 de dezembro, havia 70 pares de cotações em cinco jogos. Ao aceitar só os pares registrados no último minuto, sobraram 9, 10, 9, 11 e 0 fontes. Só dois jogos passaram. Com dois minutos, passaram quatro. O quinto tinha apenas três fontes desde o início.

No [exemplo em Python](#replay), troque `minimum` pelo número de fontes que seu modelo exige. O teste usa arquivos locais e não gasta créditos. A idade da cotação vem do horário informado pelo mercado e do relógio de quem recebeu a resposta.

Para acompanhar o mercado de vencedor antes do jogo, uma consulta por minuto das 19h até antes das 22h, em uma região, dá 180 consultas por noite. A um crédito por consulta, [cinco noites cabem no plano Free](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=3&days=5&live=0&utm_source=github&utm_medium=benchmark&utm_campaign=bench_nba_br&utm_content=nights_5#plan) e [vinte noites usam 3.600 créditos no Starter](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=3&days=20&live=0&utm_source=github&utm_medium=benchmark&utm_campaign=bench_nba_br&utm_content=nights_20#plan). Some também as páginas extras e as novas tentativas cobradas.

## Français

**Combien de matchs de la NBA garderiez-vous avec un minimum de dix sources par match ?** Le 28 décembre, les cinq matchs comptaient 70 paires de cotes. En gardant les paires dont l’horodatage du marché datait d’une minute ou moins à la réception, il restait 9, 10, 9, 11 et 0 sources. Deux matchs passaient le seuil. À deux minutes, quatre le passaient. Le cinquième n’avait que trois sources au départ.

Modifiez `minimum` dans [l’exemple Python](#replay) pour tester votre propre seuil sans utiliser de crédits. Ces trois relevés ne permettent pas de prédire la couverture d’une saison.

Pour suivre les cotes de victoire avant le match dans une seule région, une requête par minute de 19 h à 21 h 59 donne 180 requêtes par soir. À un crédit par requête, [cinq soirs coûtent 900 crédits avec Free](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=3&days=5&live=0&utm_source=github&utm_medium=benchmark&utm_campaign=bench_nba_fr&utm_content=nights_5#plan) et [vingt soirs coûtent 3 600 crédits avec Starter](https://parlay-api.com/playground?sport=basketball_nba&markets=h2h&interval=1&hours=3&days=20&live=0&utm_source=github&utm_medium=benchmark&utm_campaign=bench_nba_fr&utm_content=nights_20#plan). Ajoutez les pages supplémentaires et les nouvelles tentatives facturées.
