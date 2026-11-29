"""Local advisory workflow. No shell or network execution."""
import json, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def registry():
    data=json.loads((ROOT/"agent_registry.json").read_text())
    return {a["id"]:a for a in data["agents"]}
class Workflow:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS task(id INTEGER PRIMARY KEY, role TEXT NOT NULL,
        objective TEXT NOT NULL, dependency INTEGER REFERENCES task(id),
        state TEXT NOT NULL DEFAULT 'pending', sensitive INTEGER NOT NULL,
        approved INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
        result TEXT);
        """)
    def add(self,role,objective,dependency=None,sensitive=False):
        if role not in registry() or not objective.strip() or len(objective)>8000:
            raise ValueError("Invalid task")
        with self.db:
            return self.db.execute("INSERT INTO task(role,objective,dependency,sensitive) VALUES(?,?,?,?)",
                (role,objective,dependency,int(sensitive))).lastrowid
    def approve(self,task):
        with self.db:
            if self.db.execute("UPDATE task SET approved=1 WHERE id=? AND state='pending'",(task,)).rowcount!=1:
                raise ValueError("Task not pending")
    def claim(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("""SELECT t.id,t.role,t.objective,d.result FROM task t
            LEFT JOIN task d ON d.id=t.dependency WHERE t.state='pending'
            AND t.attempts<5 AND (t.sensitive=0 OR t.approved=1)
            AND (t.dependency IS NULL OR d.state='done') ORDER BY t.id LIMIT 1""").fetchone()
            if row:
                self.db.execute("UPDATE task SET state='running',attempts=attempts+1 WHERE id=?",(row[0],))
                return dict(zip(("id","role","objective","handoff"),row))
    def finish(self,task,result):
        if not isinstance(result,dict) or not all(k in result for k in ("status","deliverable","evidence","limitations","next_action")):
            raise ValueError("Invalid handoff")
        if result["status"] not in ("ok","simulated","completed"):
            raise ValueError("Unsuccessful or unknown result status")
        if not isinstance(result["deliverable"],str) or not isinstance(result["next_action"],str):
            raise ValueError("Invalid result text")
        if not all(isinstance(result[k],list) for k in ("evidence","limitations")):
            raise ValueError("Invalid result lists")
        payload=json.dumps(result)
        if len(payload)>32000:raise ValueError("Result too large")
        with self.db:
            if self.db.execute("UPDATE task SET state='done',result=? WHERE id=? AND state='running'",(payload,task)).rowcount!=1:
                raise ValueError("Task not running")
    def fail(self,task):
        with self.db:
            if self.db.execute("UPDATE task SET state=CASE WHEN attempts>=5 THEN 'failed' ELSE 'pending' END WHERE id=? AND state='running'",(task,)).rowcount!=1:
                raise ValueError("Task not running")
    def status(self):
        return self.db.execute("SELECT id,role,state,attempts FROM task ORDER BY id").fetchall()
    def close(self):self.db.close()
def plan(workflow,objective,specialist="TITAN"):
    a=workflow.add("OMEGA",objective)
    b=workflow.add("LEGION","Coordinate: "+objective,a)
    c=workflow.add(specialist,objective,b)
    d=workflow.add("AEGIS","Review security and permissions",c)
    e=workflow.add("PROMETHEUS","Verify evidence and quality",d)
    return workflow.add("FORGE","Prepare advisory release recommendation",e,True)
