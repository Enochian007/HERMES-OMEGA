"""Review manifests only. No installation or execution capability."""
import argparse,json,re,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def inventory():
    return {x["name"]:x for x in json.loads((ROOT/"integrations/registry.json").read_text())["integrations"]}
def validate(name,revision,license_id,evidence):
    if name not in inventory():raise ValueError("Unknown candidate")
    if not re.fullmatch("[0-9a-f]{40}",revision):raise ValueError("Full commit hash required")
    if not re.fullmatch("[A-Za-z0-9.+-]{1,80}",license_id):raise ValueError("Licence identifier required")
    if not 10<=len(evidence.strip())<=2000:raise ValueError("Review evidence required")
    return dict(name=name,repository=inventory()[name]["repository"],revision=revision,license_id=license_id,review_evidence=evidence,permissions={"network":False,"filesystem_write":False,"shell":False,"payments":False,"publishing":False,"student_data":False},enabled=False)
class Manager:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY,name TEXT,manifest TEXT,state TEXT DEFAULT 'pending',created TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.db.commit()
    def propose(self,name,revision,license_id,evidence):
        m=validate(name,revision,license_id,evidence)
        with self.db:return self.db.execute("INSERT INTO reviews(name,manifest) VALUES(?,?)",(name,json.dumps(m))).lastrowid
    def review(self,id,decision,confirmed=False):
        if not confirmed or decision not in ("reviewed","rejected","revoked"):raise ValueError("Explicit review required")
        with self.db:
            if self.db.execute("UPDATE reviews SET state=? WHERE id=? AND (state='pending' OR (state='reviewed' AND ?='revoked'))",(decision,id,decision)).rowcount!=1:raise ValueError("Invalid transition")
    def list(self):
        return self.db.execute("SELECT id,name,manifest,state,created FROM reviews ORDER BY id DESC LIMIT 100").fetchall()
    def close(self):self.db.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",type=Path)
    s=p.add_subparsers(dest="action",required=True);s.add_parser("inventory");s.add_parser("list")
    a=s.add_parser("propose")
    for key in ("name","revision","license_id","evidence"):a.add_argument(key)
    a=s.add_parser("review");a.add_argument("id",type=int);a.add_argument("decision",choices=["reviewed","rejected","revoked"])
    x=p.parse_args()
    if x.action=="inventory":print(json.dumps(inventory(),indent=2));return 0
    if not x.db:p.error("--db required")
    if x.action!="list" and input("Confirm local review record (YES): ")!="YES":return 1
    m=Manager(x.db)
    try:
        if x.action=="propose":print(m.propose(x.name,x.revision,x.license_id,x.evidence))
        elif x.action=="review":m.review(x.id,x.decision,True)
        else:print(json.dumps(m.list()))
    finally:m.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
