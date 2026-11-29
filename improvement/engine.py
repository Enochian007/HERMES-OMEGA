"""Manual evaluation and proposal ledger. Never modifies active prompts."""
import sqlite3,argparse,json
from pathlib import Path
ROLES=set("OMEGA TITAN PROMETHEUS LEGION ROOT NEXUS MNEMOSYNE QUANTUM AEGIS MIDAS ASCENSION INFINITY SOVEREIGN FORGE".split())
class Ledger:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS proposals(
        id INTEGER PRIMARY KEY, role TEXT NOT NULL, cycle TEXT NOT NULL,
        pass_no INTEGER NOT NULL CHECK(pass_no BETWEEN 1 AND 5),
        score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
        assessment TEXT NOT NULL, proposal TEXT NOT NULL,
        state TEXT NOT NULL DEFAULT 'pending', UNIQUE(role,cycle,pass_no))""")
        self.db.commit()
    def add(self,role,cycle,score,assessment,proposal):
        if role not in ROLES or not 1<=len(cycle)<=64 or type(score)!=int or not 0<=score<=100 or not 1<=len(assessment)<=2000 or not 1<=len(proposal)<=8000:raise ValueError("Invalid evaluation")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            n=self.db.execute("SELECT coalesce(max(pass_no),0)+1 FROM proposals WHERE role=? AND cycle=?",(role,cycle)).fetchone()[0]
            if n>5:raise ValueError("Cycle limit reached")
            return self.db.execute("INSERT INTO proposals(role,cycle,pass_no,score,assessment,proposal) VALUES(?,?,?,?,?,?)",(role,cycle,n,score,assessment,proposal)).lastrowid
    def review(self,id,decision,confirmed=False):
        if not confirmed or decision not in ("approved","rejected","withdrawn"):raise ValueError("Explicit review required")
        with self.db:
            if self.db.execute("UPDATE proposals SET state=? WHERE id=? AND (state='pending' OR (state='approved' AND ?='withdrawn'))",(decision,id,decision)).rowcount!=1:raise ValueError("Invalid transition")
    def records(self):
        return self.db.execute("SELECT id,role,cycle,pass_no,score,assessment,proposal,state FROM proposals ORDER BY id DESC LIMIT 100").fetchall()
    def close(self):self.db.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",type=Path,required=True)
    s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("add");a.add_argument("role");a.add_argument("cycle");a.add_argument("score",type=int);a.add_argument("assessment");a.add_argument("proposal")
    a=s.add_parser("review");a.add_argument("id",type=int);a.add_argument("decision",choices=["approved","rejected","withdrawn"])
    s.add_parser("list");x=p.parse_args()
    if x.action!="list" and input("Confirm reviewed non-sensitive record (YES): ")!="YES":return 1
    l=Ledger(x.db)
    try:
        if x.action=="add":print(l.add(x.role,x.cycle,x.score,x.assessment,x.proposal))
        elif x.action=="review":l.review(x.id,x.decision,True)
        else:print(json.dumps(l.records()))
    finally:l.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
