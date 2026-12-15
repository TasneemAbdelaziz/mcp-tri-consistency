import json
import sys
import unittest
from pathlib import Path
from vendor_retrieval import verify, main, binding, lock_versions, SDK, REST

paths=list(map(Path,sys.argv[1:]))
del sys.argv[1:]


class VendorTests(unittest.TestCase):
    def test_conflicting_locks(self):
        self.assertIsNone(lock_versions({'package-lock.json':'','pnpm-lock.yaml':''},SDK))

    def test_missing_lock(self):
        self.assertIsNone(lock_versions({},SDK))

    def test_nested_version(self):
        pkgs={'':{'dependencies':{SDK:'^2.0.0'}},
              'node_modules/'+SDK:{'dependencies':{REST:'2.1.0'},'version':'2.1.0'},
              'node_modules/'+REST:{'version':'2.1.0'}}
        def version():
            return lock_versions({'package-lock.json':json.dumps({'packages':pkgs})},SDK)
        self.assertEqual(version()[1],'2.1.0')
        pkgs['node_modules/'+SDK+'/node_modules/'+REST]={'version':'2.0.0'}
        self.assertIsNone(version())

    def test_wrong_receiver(self):
        self.assertIsNone(binding({'a.ts':'await other.run("UpdateItem", payload)'},'a.ts',1))
        self.assertIsNone(binding({'a.ts':'await client.run("UpdateItem", payload)'},'a.ts',1))

    def test_changed_blob(self):
        with self.assertRaises(ValueError):
            verify(b'changed','0'*64)

    @unittest.skipUnless(len(paths)==2,'needs both caches')
    def test_development(self):
        actual=main(*paths)
        self.assertEqual(actual,json.loads(Path('vendor_summary.json').read_text()))
        self.assertEqual(actual['matches']['c69_2']['operation'],'delete')
        self.assertEqual(actual['matches']['c47_0']['version'],'2.93.2')
        self.assertEqual(actual['matches']['c69_1']['version'],'2.105.3')
        self.assertEqual(actual['overlap'],['c69_0'])


if __name__=='__main__':
    unittest.main()
