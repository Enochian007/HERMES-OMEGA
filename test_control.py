from contextlib import closing
import unittest,tempfile,sqlite3
from pathlib import Path
from control import health,count,ROOT
class Tests(unittest.TestCase):
    def test_health(self):
        h=health();self.assertEqual(h["specialists"],14);self.assertEqual(h["integration_candidates"],24);self.assertEqual(h["registry_enabled"],0);self.assertFalse(h["external_actions_authorized"])
    def test_readonly(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.assertIsNone(count(p,"missing","records")["count"]);self.assertFalse((p/"missing").exists())
            with closing(sqlite3.connect(p/"sample")) as c, c:c.execute("CREATE TABLE records(id)");c.execute("INSERT INTO records VALUES(1)")
            self.assertEqual(count(p,"sample","records")["count"],1)
            self.assertEqual(count(p,"sample","wrong")["state"],"unavailable")
