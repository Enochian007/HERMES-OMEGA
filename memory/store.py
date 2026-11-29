"""Local project knowledge store. Only reviewed, non-sensitive records."""
import sqlite3, re, json, argparse, os
from pathlib import Path
ROLES=set("OMEGA TITAN PROMETHEUS LEGION ROOT NEXUS MNEMOSYNE QUANTUM AEGIS MIDAS ASCENSION INFINITY SOVEREIGN FORGE".split())
KINDS={"decision","handoff","knowledge"}
def project_id(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}",value):raise ValueError("Invalid project ID")
    return value
class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY, project TEXT NOT NULL, role TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.db.commit()
    def add(self,project,role,kind,title,body,reviewed=False):
        project_id(project)
        if not reviewed or role not in ROLES or kind not in KINDS or not 1<=len(title.strip())<=160 or not 1<=len(body.strip())<=8000:raise ValueError("Invalid or unreviewed record")
        if re.search(r"(?i)-----BEGIN .*PRIVATE KEY-----|sk_(?:live|test)_[a-z0-9]+|sk-[a-z0-9_-]{16,}|(?:password|api[_ -]?key|secret)\s*[:=]\s*\S+",title+" "+body):raise ValueError("Possible credential")
        with self.db:return self.db.execute("INSERT INTO records(project,role,kind,title,body) VALUES(?,?,?,?,?)",(project,role,kind,title,body)).lastrowid
    def search(self,project,query=""):
        project_id(project)
        if len(query)>200:raise ValueError("Query too long")
        return self.db.execute("SELECT id,role,kind,title,body,created FROM records WHERE project=? AND (instr(lower(title),lower(?))>0 OR instr(lower(body),lower(?))>0 OR ?='') ORDER BY id DESC LIMIT 100",(project,query,query,query)).fetchall()
    def backup(self,path):
        fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        try:
            dest=sqlite3.connect(path)
            try:
                self.db.backup(dest)
                if dest.execute("PRAGMA integrity_check").fetchone()!=("ok",):raise ValueError("Backup integrity failure")
            finally:dest.close()
        except BaseException:
            Path(path).unlink(missing_ok=True);raise
    def close(self):self.db.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",type=Path,required=True)
    sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("add")
    for field in ("project","role","kind","title","body"):a.add_argument(field)
    s=sub.add_parser("search");s.add_argument("project");s.add_argument("query",nargs="?",default="")
    b=sub.add_parser("backup");b.add_argument("destination",type=Path)
    x=p.parse_args()
    if x.action=="add" and input("Reviewed: no credentials, personal or student data? Type YES: ")!="YES":return 1
    store=Store(x.db)
    try:
        if x.action=="add":print(store.add(x.project,x.role,x.kind,x.title,x.body,True))
        elif x.action=="search":print(json.dumps(store.search(x.project,x.query),ensure_ascii=False))
        else:store.backup(x.destination)
    finally:store.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
