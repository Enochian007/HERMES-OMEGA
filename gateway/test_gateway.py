import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
import subprocess
from gateway import execute,TOOLS
class Tests(unittest.TestCase):
    def test_denials(self):
        with self.assertRaises(ValueError):execute("shell",True)
        with self.assertRaises(ValueError):execute("python-version")
    def test_diagnostics(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"audit.jsonl"
            for name in TOOLS:self.assertEqual(execute(name,True,p)["status"],"ok")
            self.assertEqual(len(p.read_text().splitlines()),6)
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as t:
            with patch("gateway.subprocess.run",side_effect=subprocess.TimeoutExpired("test",5)):
                self.assertEqual(execute("platform",True,Path(t)/"audit")["status"],"failed")
    def test_audit_failure(self):
        with tempfile.TemporaryDirectory() as t:
            with patch("gateway.subprocess.run") as run:
                with self.assertRaises(OSError):execute("platform",True,Path(t)/"missing"/"audit")
                run.assert_not_called()
