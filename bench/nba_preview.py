"""A no-key NBA preview: count timestamped two-team prices, never return raw odds.
Python 3.9+. Run 'python3 nba_preview.py' to make exactly one public request.
Only a response shape test. A row need not represent a tradable quote.
"""
from collections import Counter
from datetime import datetime, timezone
from http.client import HTTPSConnection, HTTPException
import json
import re
import sys

HOST = 'parlay-api.com'
SPORT = 'basketball_nba'
PATH = '/v1/try/' + SPORT + '/odds'
URL = 'https://' + HOST + PATH
CAP = 1_500_000
UTC = timezone.utc


def stamp(s):
    if not isinstance(s, str) or not re.fullmatch(
            r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z', s):
        return None
    try:
        return datetime.fromisoformat(s[:-1] + '+00:00')
    except ValueError:
        return None


def label(s):
    return isinstance(s, str) and bool(s) and s == s.strip()


def market_time(book, teams, now):
    markets = book.get('markets')
    if not isinstance(markets, list) or not all(isinstance(x, dict) for x in markets):
        return None
    matches = [x for x in markets if x.get('key') == 'h2h']
    if len(matches) != 1:
        return None
    market = matches[0]
    rows = market.get('outcomes')
    if not isinstance(rows, list) or len(rows) != 2:
        return None
    for row in rows:
        if not isinstance(row, dict) or not label(row.get('name')):
            return None
        if type(row.get('price')) is not int or abs(row['price']) < 100:
            return None
    if {row['name'] for row in rows} != teams:
        return None
    clock = stamp(market.get('last_update'))
    return clock if clock and clock <= now else None


def measure(body, now):
    if not isinstance(body, dict) or body.get('sport_key') != SPORT or body.get('error'):
        raise ValueError('Unexpected response')
    events = body.get('events')
    if (not isinstance(events, list) or not 0 <= len(events) <= 5
            or type(body.get('events_returned')) is not int
            or len(events) != body['events_returned']):
        raise ValueError('Unexpected event count')
    games, seen, sources = [], set(), set()
    for event in events:
        if (not isinstance(event, dict) or event.get('sport_key') != SPORT
                or not all(label(event.get(k)) for k in ('id', 'home_team', 'away_team'))
                or not isinstance(event.get('bookmakers'), list)):
            raise ValueError('Invalid event')
        teams = {event['home_team'], event['away_team']}
        if len(teams) != 2 or event['id'] in seen:
            raise ValueError('Ambiguous event')
        seen.add(event['id'])
        books = event['bookmakers']
        if not all(isinstance(b, dict) for b in books):
            raise ValueError('Invalid source')
        counts = Counter(b['key'] for b in books if label(b.get('key')))
        ages = []
        for book in books:
            key = book.get('key')
            if not label(key) or counts[key] != 1:
                continue
            clock = market_time(book, teams, now)
            if clock:
                sources.add(key)
                ages.append((now - clock).total_seconds())
        games.append({'game': len(games)+1, 'source_rows': len(books), 'pairs': len(ages),
                      **{'within_'+str(s)+'s': sum(a <= s for a in ages) for s in [60, 120, 300]}})
    return {'events': len(games), 'source_keys_with_pairs': len(sources),
            'totals': {k: sum(g[k] for g in games) for k in
                       ('source_rows','pairs','within_60s','within_120s','within_300s')},
            'games': games}


def check():
    conn = HTTPSConnection(HOST, timeout=12)
    result = {'endpoint': URL, 'status': None, 'sample': None}
    try:
        conn.request('GET', PATH, headers={'User-Agent':'ParlayAPI-Preview-Check/1.0',
                                           'Accept':'application/json'})
        with conn.getresponse() as res:
            result['status'] = res.status
            if res.status != 200:
                return result
            if res.headers.get_content_type() != 'application/json':
                raise ValueError('Not JSON')
            size = res.getheader('Content-Length')
            raw = res.read(CAP + 1)
            now = datetime.now(UTC)
            if not raw or len(raw) > CAP or (size is not None and int(size) != len(raw)):
                raise ValueError('Unexpected length')
            result['observed_utc'] = now.isoformat().replace('+00:00', 'Z')
            result['sample'] = measure(json.loads(raw), now)
    except (OSError, HTTPException, ValueError, RecursionError) as err:
        result['error'] = type(err).__name__
    finally:
        conn.close()
    return result


def explain(record):
    """One plain sentence when there is nothing to count, else None."""
    if record['status'] == 429:
        return ('The public preview allows 60 requests per hour per IP and this address has '
                'used them. Try again within an hour.')
    if record['status'] is None:
        return 'No reply from ' + HOST + '. Check the network connection and try again.'
    if record['sample'] is None:
        return 'The reply could not be verified (HTTP ' + str(record['status']) + '), so nothing was counted.'
    if record['sample']['events'] == 0:
        return 'The preview lists no NBA games right now (off season, or none scheduled). This is not an error.'
    return None


if __name__ == '__main__':
    record = check()
    print(json.dumps(record, indent=2))
    note = explain(record)
    if note:
        print(note, file=sys.stderr)
    raise SystemExit(1 if record['sample'] is None else 0)
