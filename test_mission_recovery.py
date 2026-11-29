import unittest,tempfile
from pathlib import Path
from projects import Projects
from mission_execution import queue,Workflow
from mission_recovery import inspect,adopt
from backup_manager import backup,recover,verify
class Tests(unittest.TestCase):
    def test_adopt_and_backup(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);root=p/"root";root.mkdir();d=root/"mission-workflows"
            m=Projects(root/"projects.sqlite3")
            try:
                m.create("a","education","Learn");i=m.add("a","OMEGA","Plan");m.transition("a",i,"approve",True)
                f=queue(m,"a",i,d,True)
                with m.db:m.db.execute("DELETE FROM mission_links")
                self.assertEqual(inspect(m,d)["unlinked"],[f.name])
                with self.assertRaises(ValueError):adopt(m,"a",i,d)
                adopt(m,"a",i,d,True);self.assertEqual(inspect(m,d)["unlinked"],[])
                b=p/"backup";backup(root,b);self.assertIn("mission-workflows/"+f.name,verify(b))
                recover(b,p/"restored");self.assertTrue((p/"restored"/"mission-workflows"/f.name).is_file())
            finally:m.close()
