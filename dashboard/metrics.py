"""Aggregate-only local monitoring; never return record contents."""
import sqlite3,os
from pathlib import Path
from contextlib import closing
def grouped(path,table,column,allowed):
    if not path.is_file():return {"available":False,"counts":{}}
    try:
        with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True,timeout=1)) as c:
            rows=c.execute(f"SELECT {column},count(*) FROM {table} GROUP BY {column}").fetchall()
        return {"available":True,"counts":{k:v for k,v in rows if k in allowed}}
    except sqlite3.Error:return {"available":False,"counts":{}}
def metrics(root,db):
    backups=root/"backups";count=0;truncated=False
    if backups.is_dir():
        try:
            with os.scandir(backups) as entries:
                for i,e in enumerate(entries):
                    if i>=1000:truncated=True;break
                    if e.is_dir(follow_symlinks=False) and (Path(e.path)/"manifest.json").is_file():count+=1
        except OSError:truncated=True
    return {"projects":grouped(root/"projects.sqlite3","projects","division",("education","engineering","creative","business","automation","core","research")),"missions":grouped(root/"projects.sqlite3","missions","state",("pending","running","done","cancelled")),"workflow":grouped(db,"task","state",("pending","running","done","failed")),
            "scheduler":grouped(root/"scheduler.sqlite3","jobs","state",("ready","paused","done","cancelled")),
            "improvement":grouped(root/"improvement.sqlite3","proposals","state",("pending","approved","rejected","withdrawn")),
            "integrations":grouped(root/"integration-review.sqlite3","reviews","state",("pending","reviewed","rejected","revoked")),
            "backups":{"manifest_count":count,"scan_truncated":truncated,"integrity_verified":False}}
