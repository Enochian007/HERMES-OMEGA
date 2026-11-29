import unittest,tempfile,json
from pathlib import Path
from orchestration.core import registry,ROOT,Workflow
from orchestration.providers import Provider
from memory.store import Store
from improvement.engine import Ledger
from gateway.gateway import execute
class Contracts(unittest.TestCase):
    def test_all_agents(self):
        self.assertEqual(len(registry()),14)
        for role,a in registry().items():
            config=json.loads((ROOT/"agents"/role/"agent.json").read_text())
            self.assertEqual(config["id"],role)
            self.assertTrue((ROOT/a["prompt"]).is_file())
            self.assertEqual(config["permissions"]["tools"],[])
    def test_memory(self):
        with tempfile.TemporaryDirectory() as t:
            s=Store(Path(t)/"memory.db")
            try:
                with self.assertRaises(ValueError):s.add("a","ROOT","knowledge","Title","Body")
                s.add("a","ROOT","knowledge","Title","Body",True)
                self.assertEqual(len(s.search("a")),1)
                self.assertEqual(s.search("b"),[])
                with self.assertRaises(ValueError):s.add("a","ROOT","knowledge","Title","password=fictional",True)
                s.backup(Path(t)/"copy.db")
                with self.assertRaises(FileExistsError):s.backup(Path(t)/"copy.db")
            finally:s.close()
    def test_improvement_limit(self):
        with tempfile.TemporaryDirectory() as t:
            l=Ledger(Path(t)/"review.db")
            try:
                for i in range(5):l.add("ROOT","cycle",80,"assessment","proposal")
                with self.assertRaises(ValueError):l.add("ROOT","cycle",80,"assessment","proposal")
                with self.assertRaises(ValueError):l.review(1,"approved")
                l.review(1,"approved",True)
            finally:l.close()
    def test_gateway(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"audit.jsonl"
            with self.assertRaises(ValueError):execute("shell",True,p)
            with self.assertRaises(ValueError):execute("platform",False,p)
            self.assertEqual(execute("platform",True,p)["status"],"ok")
            self.assertEqual(len(p.read_text().splitlines()),2)
    def test_every_role_mock(self):
        with tempfile.TemporaryDirectory() as t:
            w=Workflow(Path(t)/"test.db")
            try:
                for role in registry():w.add(role,"Fictional validation")
                for role in registry():
                    task=w.claim()
                    result=Provider("mock").generate("",task)
                    self.assertEqual(result["status"],"simulated")
                    w.finish(task["id"],result)
                self.assertTrue(all(x[2]=="done" for x in w.status()))
            finally:w.close()
