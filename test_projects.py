import unittest,tempfile
from pathlib import Path
from projects import Projects
class Tests(unittest.TestCase):
    def test_isolation_and_gates(self):
        with tempfile.TemporaryDirectory() as t:
            m=Projects(Path(t)/"db")
            try:
                m.create("a","education","Learn");m.create("b","engineering","Create")
                i=m.add("a","OMEGA","Plan");j=m.add("a","TITAN","Build",dependency=i)
                with self.assertRaises(ValueError):m.add("b","TITAN","Wrong",dependency=i)
                with self.assertRaises(ValueError):m.transition("b",i,"approve",True)
                with self.assertRaises(ValueError):m.transition("a",i,"start",True)
                m.transition("a",j,"approve",True)
                with self.assertRaises(ValueError):m.transition("a",j,"start",True)
                for action in ("approve","start","complete"):m.transition("a",i,action,True)
                m.transition("a",j,"start",True)
                self.assertEqual(m.list("b"),[])
                self.assertEqual(m.list("a")[1][5],"running")
            finally:m.close()
