"""Local advisory project and mission registry."""
import argparse,sqlite3,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DIVISIONS=("education","engineering","creative","business","automation","core","research")
ROLES=tuple(x["id"] for x in json.loads((ROOT/"agent_registry.json").read_text())["agents"])
class Projects:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY,division TEXT,objective TEXT);
        CREATE TABLE IF NOT EXISTS missions(id INTEGER PRIMARY KEY,project TEXT REFERENCES projects(id),role TEXT,title TEXT,priority INTEGER,dependency INTEGER REFERENCES missions(id),state TEXT DEFAULT 'pending',approved INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS mission_links(mission INTEGER PRIMARY KEY REFERENCES missions(id),filename TEXT NOT NULL UNIQUE);""")
    def create(self,id,division,objective):
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}",id) or division not in DIVISIONS or not 1<=len(objective.strip())<=4000:raise ValueError("Invalid project")
        with self.db:self.db.execute("INSERT INTO projects VALUES(?,?,?)",(id,division,objective))
    def add(self,project,role,title,priority=3,dependency=None):
        if role not in ROLES or not 1<=len(title.strip())<=500 or type(priority)!=int or not 1<=priority<=5:raise ValueError("Invalid mission")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if dependency is not None and not self.db.execute("SELECT 1 FROM missions WHERE id=? AND project=?",(dependency,project)).fetchone():raise ValueError("Dependency must belong to project")
            return self.db.execute("INSERT INTO missions(project,role,title,priority,dependency) VALUES(?,?,?,?,?)",(project,role,title,priority,dependency)).lastrowid
    def transition(self,project,id,action,confirmed=False):
        if confirmed is not True:raise ValueError("Founder approval required")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT state,approved,dependency FROM missions WHERE project=? AND id=?",(project,id)).fetchone()
            if not row:raise ValueError("Unknown mission")
            state,approved,dep=row
            if action in ("start","complete") and self.db.execute("SELECT 1 FROM mission_links WHERE mission=?",(id,)).fetchone():raise ValueError("Linked mission requires execution reconciliation")
            if action=="approve" and state=="pending":self.db.execute("UPDATE missions SET approved=1 WHERE id=?",(id,));return
            if action=="start" and state=="pending" and approved and (dep is None or self.db.execute("SELECT state FROM missions WHERE id=?",(dep,)).fetchone()==("done",)):new="running"
            elif action=="complete" and state=="running":new="done"
            elif action=="cancel" and state in ("pending","running"):new="cancelled"
            else:raise ValueError("Invalid transition")
            self.db.execute("UPDATE missions SET state=? WHERE id=?",(new,id))
    def list(self,project):
        return self.db.execute("SELECT id,role,title,priority,dependency,state,approved FROM missions WHERE project=? ORDER BY priority,id LIMIT 200",(project,)).fetchall()
    def close(self):self.db.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",type=Path,default=ROOT/"projects.sqlite3");s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("create");a.add_argument("project");a.add_argument("division",choices=DIVISIONS);a.add_argument("objective")
    a=s.add_parser("add");a.add_argument("project");a.add_argument("role",choices=ROLES);a.add_argument("title");a.add_argument("--priority",type=int,default=3);a.add_argument("--dependency",type=int)
    for action in ("approve","start","complete","cancel"):
        a=s.add_parser(action);a.add_argument("project");a.add_argument("id",type=int)
    s.add_parser("list").add_argument("project")
    x=p.parse_args()
    if x.action!="list" and input("Authorize project change? YES: ")!="YES":return 1
    m=Projects(x.db)
    try:
        if x.action=="create":m.create(x.project,x.division,x.objective)
        elif x.action=="add":print(m.add(x.project,x.role,x.title,x.priority,x.dependency))
        elif x.action=="list":print(json.dumps(m.list(x.project)))
        else:m.transition(x.project,x.id,x.action,True)
    finally:m.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
