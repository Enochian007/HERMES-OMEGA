import unittest,tempfile
from pathlib import Path
from scheduler import Scheduler
class Tests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.s=Scheduler(Path(self.t.name)/"test.sqlite3")
    def tearDown(self):self.s.close();self.t.cleanup()
    def test_bounded(self):
        self.s.add("workflow-reminder",60,2,True,0)
        self.assertIsNone(self.s.tick(True,59))
        self.assertIn("Manual",self.s.tick(True,60))
        self.assertIsNone(self.s.tick(True,60))
        self.assertIn("Manual",self.s.tick(True,120))
        self.assertIsNone(self.s.tick(True,180))
    def test_controls(self):
        i=self.s.add("backup-reminder",60,2,True,0)
        self.s.change(i,"pause",True);self.assertIsNone(self.s.tick(True,100))
        self.s.change(i,"resume",True);self.assertIn("Manual",self.s.tick(True,100))
        self.s.change(i,"cancel",True);self.assertIsNone(self.s.tick(True,200))
    def test_denials(self):
        for kind,interval,runs,approved in [("shell",60,1,True),("health",1,1,True),("health",60,21,True),("health",60,1,False)]:
            with self.assertRaises(ValueError):self.s.add(kind,interval,runs,approved)
        with self.assertRaises(ValueError):self.s.tick()
    def test_health(self):
        self.s.add("health",60,1,True,0)
        self.assertIn('"specialists": 14',self.s.tick(True,60))
