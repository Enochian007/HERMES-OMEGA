"""Local terminal administration with per-operation approval and audit."""
import argparse,sys,subprocess,json,datetime,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["queue","run","status"])
    p.add_argument("--model",default="qwen2.5:3b")
    a=p.parse_args()
    if a.action!="status" and input("Authorize "+a.action+"? Type YES: ")!="YES":return 1
    audit=ROOT/"local-admin-audit.jsonl"
    def record(event,code=None):
        with os.fdopen(os.open(audit,os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o600),"a") as f:
            f.write(json.dumps({"utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"action":a.action,"event":event,"exit":code})+"\n")
    record("requested")
    try:
        result=subprocess.call([sys.executable,str(ROOT/"launch.py"),a.action,"--model",a.model],cwd=ROOT)
    except OSError:result=1
    record("returned",result)
    return result
if __name__=="__main__":sys.exit(main())
