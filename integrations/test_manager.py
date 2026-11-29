import unittest,tempfile,json
from pathlib import Path
from manager import Manager,inventory,validate
class Tests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(inventory()),24)
        self.assertTrue(all(not x["enabled"] for x in inventory().values()))
    def test_invalid(self):
        for name,rev in [("unknown","a"*40),("CrewAI","main")]:
            with self.assertRaises(ValueError):validate(name,rev,"MIT","fictional review evidence")
    def test_review(self):
        with tempfile.TemporaryDirectory() as t:
            m=Manager(Path(t)/"test.sqlite3")
            try:
                i=m.propose("CrewAI","a"*40,"MIT","fictional review evidence")
                with self.assertRaises(ValueError):m.review(i,"reviewed")
                m.review(i,"reviewed",True)
                manifest=json.loads(m.list()[0][2])
                self.assertFalse(manifest["enabled"])
                self.assertFalse(any(manifest["permissions"].values()))
                m.review(i,"revoked",True)
                self.assertEqual(m.list()[0][3],"revoked")
            finally:m.close()
