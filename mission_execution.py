"""Explicitly approved mission queueing; no automatic model execution."""
import argparse,sqlite3,sys,json
from pathlib import Path
from contextlib import closing
from projects import Projects
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from orchestration.core import Workflow
def queue(projects,project,id,directory,confirmed=False):
    if confirmed is not True:raise ValueError("Approval required")
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/f"mission-{id}.sqlite3"
    with projects.db:
        projects.db.execute("BEGIN IMMEDIATE")
        row=projects.db.execute("SELECT m.role,m.title,m.state,m.approved,m.dependency,p.objective FROM missions m JOIN projects p ON p.id=m.project WHERE m.id=? AND m.project=?",(id,project)).fetchone()
        if not row:raise ValueError("Unknown mission")
        role,title,state,approved,dep,objective=row
        if state!="pending" or not approved:raise ValueError("Mission not approved and pending")
        if dep is not None and projects.db.execute("SELECT state FROM missions WHERE id=? AND project=?",(dep,project)).fetchone()!=("done",):raise ValueError("Dependency incomplete")
        # Exclusive reservation: a crash leaves a file requiring manual investigation.
        with path.open("xb"):pass
        w=Workflow(path)
        try:w.add(role,f"Project: {project}\nObjective: {objective}\nMission: {title}")
        finally:w.close()
        projects.db.execute("INSERT INTO mission_links VALUES(?,?)",(id,path.name))
        projects.db.execute("UPDATE missions SET state='running' WHERE id=?",(id,))
    return path
def status(projects,project,id,directory):
    row=projects.db.execute("SELECT state FROM missions WHERE project=? AND id=?",(project,id)).fetchone()
    if not row:raise ValueError("Unknown mission")
    path=directory/f"mission-{id}.sqlite3"
    if not path.is_file():return {"mission":row[0],"workflow":"missing"}
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as c:
        states=c.execute("SELECT state,result FROM task").fetchall()
    result=json.loads(states[0][1]) if len(states)==1 and states[0][1] else {}
    return {"mission":row[0],"workflow":states[0][0] if len(states)==1 else "invalid","provenance":"simulated" if result.get("status")=="simulated" else "unverified"}
def reconcile(projects,project,id,directory,confirmed=False):
    if confirmed is not True:raise ValueError("Approval required")
    s=status(projects,project,id,directory)
    if s["mission"]!="running" or s["workflow"]!="done":raise ValueError("Workflow not complete")
    with projects.db:
        q=projects.db.execute("UPDATE missions SET state='done' WHERE project=? AND id=? AND state='running' AND EXISTS(SELECT 1 FROM mission_links WHERE mission=?)",(project,id,id))
        if q.rowcount!=1:raise ValueError("Missing link or changed mission state")
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["queue","status","reconcile"]);p.add_argument("project");p.add_argument("id",type=int);a=p.parse_args()
    if a.action!="status" and input("Authorize mission operation? YES: ")!="YES":return 1
    m=Projects(ROOT/"projects.sqlite3")
    try:
        d=ROOT/"mission-workflows"
        if a.action=="queue":print(queue(m,a.project,a.id,d,True))
        elif a.action=="status":print(json.dumps(status(m,a.project,a.id,d)))
        else:reconcile(m,a.project,a.id,d,True)
    finally:m.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
