import unittest,tempfile
from pathlib import Path
from store import Store
from bridge import context,counts
class BridgeTests(unittest.TestCase):
    def test_bounded_project_context(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"memory.sqlite3";s=Store(p)
            try:
                for i in range(6):s.add("alpha","OMEGA","decision","Example","x"*1000,True)
                s.add("beta","LEGION","handoff","Other","private example",True)
            finally:s.close()
            data=context(p,"alpha")
            self.assertEqual(len(data["records"]),4)
            self.assertTrue(all(len(x["excerpt"])==600 for x in data["records"]))
            self.assertNotIn("private example",str(data))
            self.assertEqual(counts(p)["records"],7)
            with self.assertRaises(ValueError):context(p,"../alpha")
            with self.assertRaises(ValueError):context(Path(t)/"missing","alpha")
