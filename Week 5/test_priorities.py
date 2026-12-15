"""Run from Week 5 with arguments TAS CACHE REFS CONTRACTS."""
import json
import sys
import unittest
from pathlib import Path
import benchmark_frame
import contract_pilot as cp
import discover_packages as dp
import remote_priorities as rp

root,cache,refs,contracts=map(Path,sys.argv[1:])
sys.argv=sys.argv[:1]


def load(p):
    return json.loads(Path(p).read_text(encoding='utf8'))


class Tests(unittest.TestCase):
    def test_priority_replay(self):
        replay=rp.replay(root.resolve())
        replay['review']=rp.review_status(root/'data/results/remote_poc',refs)
        self.assertEqual(replay,load('priorities_summary.json'))
        self.assertIsNone(replay['review']['semantic_accuracy'])
        self.assertEqual(len(replay['review']['incomplete']),24)
        diff=[r['case'] for r in replay['tools'] if r['methods']['hybrid']['pattern']!=r['methods']['full_span']['pattern']]
        self.assertEqual(diff,['c26'])

    def test_transport(self):
        candidates=dp.discover(cache)
        self.assertEqual(candidates,load('package_candidates.json'))
        self.assertEqual({r['package'] for r in candidates.values()},{'axios'})

    def test_arbitrary_import(self):
        text="import service from 'fictional-client';"
        self.assertEqual(dp.identify(text,'await service.get(path)','s.ts',{}),
                         {('fictional-client','s.ts','direct')})
        self.assertFalse(dp.identify(text,'await other.get(path)','s.ts',{}))

    def test_nested_package(self):
        self.assertIsNone(dp.resolve({'a/package.json':'{}','package.json':'{}'},'a/src/b.ts','p'))

    def test_vendor(self):
        matches=cp.run(cache,contracts)
        self.assertEqual(matches,load('contract_matches.json'))
        self.assertEqual({x['rpc'] for x in matches['c26_0']},{'UnlockUser'})
        self.assertEqual({x['method'] for x in matches['c18_0']},{'POST','PUT'})

    def test_mixed_base_path(self):
        with self.assertRaises(ValueError):
            list(cp.bindings('base_path: "/a"\nbase_path: "/b"'))

    def test_no_constant(self):
        self.assertFalse(cp.targets('ctx.request(PATH, { method, body })',''))

    def test_union(self):
        ids=set(load('retrieval_summary.json')['matches'])|set(load('vendor_summary.json')['matches'])|set(load('contract_matches.json'))
        self.assertEqual(len(ids),15)
        self.assertEqual(len({i.split('_')[0] for i in ids if i.startswith('c')}),8)

    def test_frame(self):
        self.assertEqual(benchmark_frame.frame(root),load('benchmark_frame.json'))


if __name__=='__main__':
    unittest.main()
