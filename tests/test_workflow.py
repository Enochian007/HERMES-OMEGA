import unittest,tempfile
from pathlib import Path
from orchestration.core import Workflow,registry,plan
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"queue.db";self.w=Workflow(self.path)
 def tearDown(self):self.w.close();self.tmp.cleanup()
 def test_registry(self):self.assertEqual(len(registry()),14)
 def test_plan(self):
  end=plan(self.w,"Example")
  for role in ["OMEGA","LEGION","TITAN","AEGIS","PROMETHEUS"]:
   t=self.w.claim();self.assertEqual(t["role"],role)
   self.w.finish(t["id"],dict(status="ok",deliverable="draft",evidence=[],limitations=[],next_action="review"))
  self.assertIsNone(self.w.claim());self.w.approve(end);self.assertEqual(self.w.claim()["role"],"FORGE")
 def test_retry(self):
  t=self.w.add("ROOT","Example")
  for _ in range(5):self.assertEqual(self.w.claim()["id"],t);self.w.fail(t)
  self.assertIsNone(self.w.claim());self.assertEqual(self.w.status()[0][2],"failed")
 def test_persistence(self):
  self.w.add("ROOT","Example");self.w.close();self.w=Workflow(self.path);self.assertEqual(len(self.w.status()),1)
 def test_invalid_role(self):
  with self.assertRaises(ValueError):self.w.add("UNKNOWN","Example")
