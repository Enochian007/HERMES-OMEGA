"""Unified local CLI; fixed commands only, underlying approval gates preserved."""
import argparse,json,sqlite3,subprocess,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
COMMANDS={
 "dashboard":["dashboard/server.py"],
 "queue":["dashboard/admin.py","queue"],
 "run":["dashboard/admin.py","run"],
 "workflow":["dashboard/admin.py","status"],
 "memory":["memory/store.py","--db","hermes-memory.sqlite3"],
 "improvement":["improvement/engine.py","--db","improvement.sqlite3"],
 "integrations":["integrations/manager.py","--db","integration-review.sqlite3"],
 "diagnostic":["gateway/gateway.py"]}
def count(root,name,table):
    p=root/name
    if not p.is_file():return {"state":"not initialized","count":None}
    try:
        c=sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True,timeout=1)
        try:return {"state":"readable","count":c.execute("SELECT count(*) FROM "+table).fetchone()[0]}
        finally:c.close()
    except sqlite3.Error:return {"state":"unavailable","count":None}
def health(root=ROOT):
    registry=json.loads((root/"integrations/registry.json").read_text())
    return {"specialists":len(json.loads((root/"agent_registry.json").read_text())["agents"]),
    "integration_candidates":len(registry["integrations"]),
    "registry_enabled":sum(bool(x["enabled"]) for x in registry["integrations"]),
    "memory":count(root,"hermes-memory.sqlite3","records"),
    "improvement":count(root,"improvement.sqlite3","proposals"),
    "integration_reviews":count(root,"integration-review.sqlite3","reviews"),
    "workflow":count(root,"hermes-local.sqlite3","task"),
    "tools_detected":{x:bool(shutil.which(x)) for x in ("node","docker","ollama","git")},
    "public_release_authorized":False,"external_actions_authorized":False,"live_services_verified":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["health",*COMMANDS]);p.add_argument("args",nargs=argparse.REMAINDER);a=p.parse_args()
    if a.action=="health":
        if a.args:p.error("health takes no arguments")
        print(json.dumps(health(),indent=2));return 0
    if a.action in ("dashboard","queue","run","workflow") and a.args:p.error("Unexpected arguments")
    if a.action in ("memory","improvement","integrations") and a.args!=["--help"] and (not a.args or a.args[0] not in {"memory":["add","search","backup"],"improvement":["add","review","list"],"integrations":["inventory","propose","review","list"]}[a.action]):p.error("Choose a supported subcommand")
    return subprocess.call([sys.executable,*COMMANDS[a.action],*a.args],cwd=ROOT)
if __name__=="__main__":raise SystemExit(main())
