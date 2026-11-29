import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch,MagicMock
from orchestration.core import Workflow,plan
from orchestration.cli import execute
from orchestration.providers import Provider
class RuntimeTests(unittest.TestCase):
 def test_mock_workflow(self):
  with tempfile.TemporaryDirectory() as d:
   w=Workflow(Path(d)/"test.db");end=plan(w,"Example");execute(w,Provider("mock"),6)
   self.assertEqual([x[2] for x in w.status()],["done"]*5+["pending"])
   w.approve(end);execute(w,Provider("mock"),1);self.assertEqual(w.status()[-1][2],"done");w.close()
 def test_ollama_adapter(self):
  with patch("urllib.request.build_opener") as b:
   response=b.return_value.open.return_value.__enter__.return_value
   response.read.return_value=json.dumps({"message":{"content":"{\"status\":\"ok\"}"}}).encode()
   self.assertEqual(Provider("ollama","test").generate("prompt",{"role":"ROOT"})["status"],"ok")
   self.assertEqual(b.return_value.open.call_args.args[0].full_url,"http://127.0.0.1:11434/api/chat")
 def test_response_limit(self):
  with patch("urllib.request.build_opener") as b:
   b.return_value.open.return_value.__enter__.return_value.read.return_value=b"x"*65537
   with self.assertRaises(ValueError):Provider("ollama","test").generate("prompt",{})
 def test_model_required(self):
  with self.assertRaises(ValueError):Provider("openai")
