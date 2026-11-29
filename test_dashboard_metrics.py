from contextlib import closing
import unittest,tempfile,sqlite3
from pathlib import Path
from dashboard.metrics import metrics
class Tests(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);m=metrics(p,p/"queue");self.assertFalse(m["scheduler"]["available"]);self.assertEqual(list(p.iterdir()),[])
    def test_populated(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            for name,table,state in [("queue","task","done"),("scheduler.sqlite3","jobs","ready"),("improvement.sqlite3","proposals","pending"),("integration-review.sqlite3","reviews","reviewed")]:
                with closing(sqlite3.connect(p/name)) as c, c:
                    c.execute(f"CREATE TABLE {table}(state,private)")
                    c.execute(f"INSERT INTO {table} VALUES(?,?)",(state,"SECRET"))
            b=p/"backups"/"one";b.mkdir(parents=True);(b/"manifest.json").write_text("{}")
            m=metrics(p,p/"queue");self.assertEqual(m["scheduler"]["counts"],{"ready":1});self.assertEqual(m["workflow"]["counts"],{"done":1});self.assertEqual(m["improvement"]["counts"],{"pending":1});self.assertEqual(m["integrations"]["counts"],{"reviewed":1});self.assertEqual(m["backups"]["manifest_count"],1);self.assertNotIn("SECRET",str(m));self.assertFalse(m["backups"]["integrity_verified"])
