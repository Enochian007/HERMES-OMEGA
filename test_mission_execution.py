import unittest,tempfile
from pathlib import Path
from projects import Projects
from mission_execution import queue,status,reconcile,Workflow
class Tests(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);m=Projects(p/"projects");d=p/"runs"
            try:
                m.create("a","education","Learn");m.create("b","research","Research")
                i=m.add("a","OMEGA","Plan")
                with self.assertRaises(ValueError):queue(m,"a",i,d,True)
                m.transition("a",i,"approve",True)
                with self.assertRaises(ValueError):queue(m,"b",i,d,True)
                with self.assertRaises(ValueError):queue(m,"a",i,d)
                path=queue(m,"a",i,d,True)
                with self.assertRaises(ValueError):m.transition("a",i,"complete",True)
                with self.assertRaises(ValueError):queue(m,"a",i,d,True)
                with self.assertRaises(ValueError):reconcile(m,"a",i,d,True)
                w=Workflow(path)
                try:
                    task=w.claim();self.assertIn("Project: a",task["objective"])
                    w.finish(task["id"],{"status":"simulated","deliverable":"fixture","evidence":[],"limitations":[],"next_action":"review"})
                finally:w.close()
                self.assertEqual(status(m,"a",i,d)["workflow"],"done")
                self.assertEqual(status(m,"a",i,d)["provenance"],"simulated")
                reconcile(m,"a",i,d,True)
                self.assertEqual(status(m,"a",i,d)["mission"],"done")
            finally:m.close()
