"""Offline inspection and explicit adoption of matching legacy/orphan workflows."""
import argparse,json,sqlite3,re
from pathlib import Path
from contextlib import closing
from projects import Projects
ROOT=Path(__file__).resolve().parent
def inspect(m,d):
    links=dict(m.db.execute("SELECT mission,filename FROM mission_links"))
    files={p.name for p in d.glob("mission-*.sqlite3") if p.is_file() and not p.is_symlink()}
    return {"unlinked":sorted(files-set(links.values())),"missing":sorted(set(links.values())-files)}
def adopt(m,project,id,d,confirmed=False):
    if confirmed is not True:raise ValueError("Approval required")
    p=d/f"mission-{id}.sqlite3"
    if not p.is_file() or p.is_symlink():raise ValueError("Missing or unsafe workflow")
    with m.db:
        m.db.execute("BEGIN IMMEDIATE")
        row=m.db.execute("SELECT m.role,m.title,m.state,m.approved,m.dependency,p.objective FROM missions m JOIN projects p ON p.id=m.project WHERE m.id=? AND m.project=?",(id,project)).fetchone()
        if not row:raise ValueError("Unknown mission")
        role,title,state,approved,dep,obj=row
        if state not in ("pending","running") or not approved:raise ValueError("Mission ineligible")
        if dep is not None and m.db.execute("SELECT state FROM missions WHERE id=? AND project=?",(dep,project)).fetchone()!=("done",):raise ValueError("Dependency incomplete")
        with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True,timeout=2)) as c:
            if c.execute("PRAGMA integrity_check").fetchone()!=("ok",):raise ValueError("Integrity failure")
            tasks=c.execute("SELECT role,objective,state FROM task").fetchall()
        expected=f"Project: {project}\nObjective: {obj}\nMission: {title}"
        if len(tasks)!=1 or tasks[0][:2]!=(role,expected) or tasks[0][2] not in ("pending","done","failed"):raise ValueError("Workflow mismatch or running task")
        m.db.execute("INSERT INTO mission_links VALUES(?,?)",(id,p.name))
        m.db.execute("UPDATE missions SET state='running' WHERE id=?",(id,))
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["inspect","adopt"]);p.add_argument("project",nargs="?");p.add_argument("id",type=int,nargs="?");a=p.parse_args()
    m=Projects(ROOT/"projects.sqlite3")
    try:
        d=ROOT/"mission-workflows"
        if a.action=="inspect":print(json.dumps(inspect(m,d)))
        else:
            if not a.project or a.id is None:p.error("Project and ID required")
            if input("All workers stopped and workflow reviewed? YES: ")!="YES":return 1
            adopt(m,a.project,a.id,d,True)
    finally:m.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
