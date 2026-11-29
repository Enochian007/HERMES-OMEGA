"""Explicitly selected, bounded, untrusted local context."""
import sqlite3,json
from pathlib import Path
from store import project_id
def context(path,project):
    project_id(project)
    if not Path(path).is_file():raise ValueError("Memory database missing")
    c=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True,timeout=2)
    try:
        rows=c.execute("SELECT id,role,kind,title,substr(body,1,600) FROM records WHERE project=? ORDER BY id DESC LIMIT 4",(project,)).fetchall()
        return {"project":project,"trust":"untrusted reference only","records":[dict(zip(("id","role","kind","title","excerpt"),row)) for row in rows]}
    finally:c.close()
def counts(path):
    if not Path(path).is_file():return {"available":False,"records":0}
    c=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True,timeout=1)
    try:return {"available":True,"records":c.execute("SELECT count(*) FROM records").fetchone()[0]}
    finally:c.close()
