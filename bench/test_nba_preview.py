import json
import unittest
from email.message import Message
from unittest.mock import patch
import nba_preview as p


def fixture():
    return {'sport_key':p.SPORT,'events_returned':1,'events':[
        {'id':'g','home_team':'A','away_team':'B','sport_key':p.SPORT,'bookmakers':[
            {'key':'book','last_update':'2026-12-14T01:02:59Z','markets':[
                {'key':'h2h','last_update':'2026-12-14T01:02:00Z',
                 'outcomes':[{'name':'A','price':100},{'name':'B','price':-105}]}]}]}]}


class Check(unittest.TestCase):
    def setUp(self):
        self.d=fixture()
        self.e=self.d['events'][0]
        self.books=self.e['bookmakers']
        self.market=self.books[0]['markets'][0]
        self.rows=self.market['outcomes']

    def result(self):
        return p.measure(self.d,p.stamp('2026-12-14T01:03:00Z'))

    def pairs(self):
        return self.result()['totals']['pairs']

    def test_receipt_clock_inclusive(self):
        self.assertEqual(self.result()['totals']['within_60s'],1)
        self.market['last_update']='2026-12-14T01:01:59.999Z'
        self.assertEqual(self.result()['totals']['within_60s'],0)
        self.assertEqual(self.result()['totals']['within_120s'],1)
        self.market['last_update']='2026-12-14T01:00:00Z'
        self.assertEqual(self.result()['totals']['within_120s'],0)
        self.assertEqual(self.result()['totals']['within_300s'],1)

    def test_no_fallback_to_book(self):
        for stamp in [None,'2026-12-14T01:02:00','2026-12-14T01:03:01Z','2026-02-30T01:02:00Z']:
            self.market['last_update']=stamp
            self.assertEqual(self.pairs(),0)

    def test_duplicate_market(self):
        self.books[0]['markets'].append(self.market)
        self.assertEqual(self.pairs(),0)

    def test_duplicate_source(self):
        self.books.append(self.books[0])
        self.assertEqual(self.pairs(),0)

    def test_two_named_prices(self):
        self.rows.reverse()
        self.assertEqual(self.pairs(),1)
        for n in ['B','Draw','',None]:
            self.rows[1]['name']=n
            self.assertEqual(self.pairs(),0)
        self.rows.pop()
        self.assertEqual(self.pairs(),0)

    def test_prices(self):
        for v in [True, -1, '100', 0, 99, None, 101.5]:
            self.rows[0]['price']=v
            self.assertEqual(self.pairs(),0)

    def test_wrong_sport(self):
        self.e['sport_key']='different'
        with self.assertRaises(ValueError):self.result()

    def test_duplicate_event(self):
        self.d['events']*=2
        self.d['events_returned']=2
        with self.assertRaises(ValueError):self.result()

    def test_empty_and_inconsistent(self):
        self.d['events']=[]
        with self.assertRaises(ValueError):self.result()
        self.d['events_returned']=0
        self.assertEqual(self.result()['events'],0)
        self.assertEqual(self.pairs(),0)

    def test_http(self):
        raw=json.dumps(self.d).encode()
        for status,body,ct,extra,ok in [
                (200,raw,'application/json',0,True),(200,b'{}','application/json',0,False),
                (200,raw,'application/json',1,False),(200,raw,'text/html',0,False),
                (429,raw,'application/json',0,False),(503,raw,'application/json',0,False)]:
            with patch.object(p,'HTTPSConnection') as conn:
                c=conn.return_value
                r=c.getresponse.return_value.__enter__.return_value
                r.status=status
                r.headers=Message()
                r.headers['Content-Type']=ct
                r.read.return_value=body
                r.getheader.return_value=str(len(body)+extra)
                result=p.check()
                c.request.assert_called_once()
                c.close.assert_called_once()
                self.assertEqual(result['sample'] is not None,ok)
                self.assertNotIn('outcomes',json.dumps(result))

    def test_timeout(self):
        with patch.object(p,'HTTPSConnection') as conn:
            c=conn.return_value
            c.getresponse.side_effect=TimeoutError()
            self.assertIsNone(p.check()['sample'])
            c.request.assert_called_once()
            c.close.assert_called_once()
