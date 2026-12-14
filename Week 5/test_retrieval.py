"""Run from Week 5. Pass the pinned cache to repeat the development experiment."""
import json
import sys
import unittest
from pathlib import Path
from retrieve_local import index_file, query, run, summary

CACHE = Path(sys.argv.pop(1)) if len(sys.argv)>1 else None


class RetrievalTests(unittest.TestCase):
    def test_wrapper(self):
        call = 'http.call("POST", f"/orders/{order_id}")'
        self.assertEqual(query(call,'f"{self.base_url}/api/v1{path}"'),('POST','/api/v1/orders/{}'))
        self.assertIsNone(query(call,''))
        self.assertIsNone(query(call,'base_url}/v1{path} base_url}/v2{path}'))

    def test_ambiguous(self):
        self.assertIsNone(query("api('/a',{method: cond ? 'POST':'PUT'})",''))
        self.assertIsNone(query('client.post(path, data)',''))
        self.assertIsNone(query('client.post("/data/" + name)',''))
        self.assertIsNone(query('client.get(`/a/${x/y}`)',''))

    def test_contract(self):
        doc = {'openapi':'3.0.0','paths':{'/items/{item}':{'get':{'summary':'Fetch'}}}}
        hit, = index_file('openapi.json',json.dumps(doc))
        self.assertEqual(hit[0],query('client.get(`/items/${key}`)',''))
        self.assertNotEqual(hit[0],query('client.post(`/items/${key}`)',''))
        self.assertNotEqual(hit[0],query('client.get("/items/list")',''))
        self.assertNotEqual(hit[0],query('client.get("/items/")',''))

    def test_docs(self):
        hit, = index_file('api.md','Intro\nGET /records/:id?flag=1')
        self.assertEqual(hit[:3],(('GET','/records/{}'),'documentation',2))

    def test_sql_boundaries(self):
        body = 'CREATE FUNCTION public.apply_order() RETURNS void AS $$ SELECT 1; $$;'
        hits = list(index_file('a.sql', body+'\n'+body))
        self.assertEqual(len(hits),2)
        self.assertEqual(hits[0][0],query('db.rpc("apply_order", {})',''))
        self.assertEqual(hits[0][-1],body)
        self.assertEqual(list(index_file('a.sql',body[:-4])),[])

    @unittest.skipUnless(CACHE,'cache not given')
    def test_snapshot(self):
        self.assertEqual(summary(run(CACHE)),json.loads(Path('retrieval_summary.json').read_text()))


if __name__=='__main__':
    unittest.main()
