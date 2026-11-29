import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from orchestration.core import Workflow,registry,ROOT,plan
from orchestration.cli import execute
from orchestration.providers import Provider
class Validation(unittest.TestCase):
 def test_all_configs(self):
  roles=registry()
  self.assertEqual(len(roles),14)
  for name,a in roles.items():
   c=json.loads((ROOT/a["config"]).read_text())
   self.assertEqual(c["id"],name)
   self.assertEqual(c["permissions"]["tools"],[])
   self.assertIn(name,(ROOT/a["prompt"]).read_text())
   self.assertEqual(c["reports_to"],None if name=="OMEGA" else "OMEGA" if name=="LEGION" else "LEGION")
 def test_failed_result_blocks_dependency(self):
  with tempfile.TemporaryDirectory() as d:
   w=Workflow(Path(d)/"test.db");plan(w,"Example")
   with patch.object(Provider,"generate",return_value=dict(status="failed",deliverable="",evidence=[],limitations=[],next_action="stop")):
    execute(w,Provider("mock"),6)
   self.assertEqual(w.status()[0][2],"pending")
   self.assertEqual(w.status()[1][3],0);w.close()
 def test_provider_failure(self):
  with tempfile.TemporaryDirectory() as d:
   w=Workflow(Path(d)/"test.db");plan(w,"Example")
   with patch.object(Provider,"generate",side_effect=TimeoutError):
    execute(w,Provider("mock"),6)
   self.assertEqual(w.status()[0][3],1);w.close()
 def test_missing_key(self):
  with patch.dict("os.environ",{},clear=True):
   with self.assertRaises(ValueError):Provider("openai","test").generate("prompt",{})
 def test_openai_adapter(self):
  with patch.dict("os.environ",{"OPENAI_API_KEY":"fake-test-key"}),patch("urllib.request.build_opener") as b:
   b.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps({"choices":[{"message":{"content":json.dumps({"status":"ok"})}}]}).encode()
   self.assertEqual(Provider("openai","test").generate("prompt",{})["status"],"ok")
