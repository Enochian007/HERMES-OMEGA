import unittest,tempfile
from pathlib import Path
from engine import Ledger
class Tests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.l=Ledger(Path(self.t.name)/"test.sqlite3")
    def tearDown(self):self.l.close();self.t.cleanup()
    def test_limit(self):
        for i in range(5):self.l.add("OMEGA","cycle",80,"Review","Proposal")
        with self.assertRaises(ValueError):self.l.add("OMEGA","cycle",80,"Review","Proposal")
    def test_review(self):
        i=self.l.add("TITAN","cycle",80,"Review","Proposal")
        with self.assertRaises(ValueError):self.l.review(i,"approved")
        self.l.review(i,"approved",True)
        self.l.review(i,"withdrawn",True)
        self.assertEqual(self.l.records()[0][-1],"withdrawn")
    def test_invalid(self):
        with self.assertRaises(ValueError):self.l.add("UNKNOWN","cycle",80,"Review","Proposal")
        with self.assertRaises(ValueError):self.l.add("OMEGA","cycle",101,"Review","Proposal")
