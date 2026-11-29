import unittest,tempfile
from pathlib import Path
from store import Store
class Tests(unittest.TestCase):
    def test_memory(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"memory.sqlite3";s=Store(p)
            try:
                s.add("alpha","OMEGA","decision","Theme","Use gold",True)
                s.add("beta","LEGION","handoff","Theme","Use blue",True)
                self.assertEqual(len(s.search("alpha","gold")),1)
                self.assertEqual(s.search("alpha","blue"),[])
                with self.assertRaises(ValueError):s.add("alpha","OMEGA","knowledge","Test","password=fictional",True)
                with self.assertRaises(ValueError):s.add("alpha","OMEGA","knowledge","Test","Example")
                with self.assertRaises(ValueError):s.search("../alpha")
                b=Path(t)/"backup.sqlite3";s.backup(b)
                with self.assertRaises(FileExistsError):s.backup(b)
            finally:s.close()
            restored=Store(b)
            try:self.assertEqual(len(restored.search("alpha")),1)
            finally:restored.close()
if __name__=="__main__":unittest.main()
