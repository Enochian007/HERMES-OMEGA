"""Standalone local workflow launcher."""
import argparse,sys,subprocess
from pathlib import Path
from orchestration.core import Workflow,plan
ROOT=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["queue","run","status"]);p.add_argument("--model",default="qwen2.5:3b");a=p.parse_args()
    db=ROOT/"hermes-local.sqlite3"
    if a.action=="queue":
        if db.exists():p.error("Workflow already exists")
        objective=input("Advisory objective: ").strip()
        if not objective or len(objective)>4000:p.error("Invalid objective")
        if input("Create workflow? YES: ")!="YES":return 1
        with db.open("xb"):pass
        w=Workflow(db)
        try:plan(w,objective)
        finally:w.close()
        return 0
    if not db.is_file():p.error("Create workflow first")
    if a.action=="run":return subprocess.call([sys.executable,"scripts/run-local-agent.py","--db",str(db),"--model",a.model,"--execute"],cwd=ROOT)
    w=Workflow(db)
    try:print(w.status())
    finally:w.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
