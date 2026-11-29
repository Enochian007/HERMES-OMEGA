"""Bounded, manually started local scheduler. No model or external execution."""
import argparse,sqlite3,time,json
from pathlib import Path
from control import health
ROOT=Path(__file__).resolve().parent
KINDS=("health","backup-reminder","workflow-reminder")
class Scheduler:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY,kind TEXT,due INTEGER,interval INTEGER,remaining INTEGER,state TEXT);
        CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY,job INTEGER,at INTEGER,result TEXT);""")
    def add(self,kind,interval,runs,approved=False,now=None):
        if approved is not True or kind not in KINDS or type(interval)!=int or not 60<=interval<=604800 or type(runs)!=int or not 1<=runs<=20:raise ValueError("Invalid or unapproved schedule")
        now=int(time.time()) if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT count(*) FROM jobs WHERE state IN ('ready','paused')").fetchone()[0]>=20:raise ValueError("Schedule limit")
            return self.db.execute("INSERT INTO jobs(kind,due,interval,remaining,state) VALUES(?,?,?,?,'ready')",(kind,now+interval,interval,runs)).lastrowid
    def change(self,id,action,approved=False):
        transitions={"pause":("ready","paused"),"resume":("paused","ready"),"cancel":("ready","cancelled")}
        if approved is not True or action not in transitions:raise ValueError("Approval required")
        old,new=transitions[action]
        with self.db:
            if action=="cancel":q=self.db.execute("UPDATE jobs SET state=? WHERE id=? AND state IN ('ready','paused')",(new,id))
            else:q=self.db.execute("UPDATE jobs SET state=? WHERE id=? AND state=?",(new,id,old))
            if q.rowcount!=1:raise ValueError("Invalid transition")
    def tick(self,approved=False,now=None):
        if approved is not True:raise ValueError("Approval required")
        now=int(time.time()) if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT id,kind,interval,remaining FROM jobs WHERE state='ready' AND due<=? ORDER BY due,id LIMIT 1",(now,)).fetchone()
            if not row:return None
            id,kind,interval,remaining=row
            try:
                if kind=="health":result=json.dumps(health())
                elif kind in ("backup-reminder","workflow-reminder"):result="Manual action required: "+kind
                else:raise ValueError("Unknown kind")
            except Exception as e:result="Failed: "+type(e).__name__
            self.db.execute("INSERT INTO history(job,at,result) VALUES(?,?,?)",(id,now,result))
            self.db.execute("UPDATE jobs SET due=?,remaining=?,state=? WHERE id=?",(now+interval,remaining-1,"done" if remaining==1 else "ready",id))
            return result
    def close(self):self.db.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",type=Path,default=ROOT/"scheduler.sqlite3")
    s=p.add_subparsers(dest="action",required=True);a=s.add_parser("add");a.add_argument("kind",choices=KINDS);a.add_argument("interval",type=int);a.add_argument("runs",type=int)
    for name in ("pause","resume","cancel"):s.add_parser(name).add_argument("id",type=int)
    s.add_parser("list");s.add_parser("history");s.add_parser("tick")
    a=s.add_parser("run");a.add_argument("--minutes",type=int,default=5,choices=range(1,61),metavar="1..60")
    x=p.parse_args()
    if x.action not in ("list","history") and input("Authorize local scheduler operation? YES: ")!="YES":return 1
    m=Scheduler(x.db)
    try:
        if x.action=="add":print(m.add(x.kind,x.interval,x.runs,True))
        elif x.action in ("pause","resume","cancel"):m.change(x.id,x.action,True)
        elif x.action=="list":print(json.dumps(m.db.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT 100").fetchall()))
        elif x.action=="history":print(json.dumps(m.db.execute("SELECT * FROM history ORDER BY id DESC LIMIT 100").fetchall()))
        elif x.action=="tick":print(m.tick(True))
        else:
            end=time.monotonic()+x.minutes*60
            while time.monotonic()<end:
                result=m.tick(True)
                if result is not None:print(result,flush=True)
                time.sleep(5)
    except KeyboardInterrupt:return 130
    finally:m.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
