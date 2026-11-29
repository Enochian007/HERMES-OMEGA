from contextlib import closing
import unittest,tempfile,sqlite3
from pathlib import Path
from backup_manager import backup,verify,recover,DBS
class Tests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);root=p/"root";root.mkdir()
            with closing(sqlite3.connect(root/DBS[0])) as c, c:c.execute("CREATE TABLE sample(id)");c.execute("INSERT INTO sample VALUES(42)")
            b=p/"backup";backup(root,b);self.assertIn(DBS[0],verify(b))
            dest=p/"recovered";recover(b,dest)
            with closing(sqlite3.connect(dest/DBS[0])) as c, c:self.assertEqual(c.execute("SELECT id FROM sample").fetchone()[0],42)
            with self.assertRaises(FileExistsError):recover(b,dest)
            with self.assertRaises(FileExistsError):backup(root,b)
            (b/DBS[0]).write_bytes(b"tampered")
            with self.assertRaises(ValueError):verify(b)
    def test_manifest_escape(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/"manifest.json").write_text('{"../secret":"bad"}')
            with self.assertRaises(ValueError):verify(p)
