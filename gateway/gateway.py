"""Fixed local diagnostics only; no arbitrary command or model execution."""
import argparse,datetime,json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOOLS={"python-version":("-I","-S","-c","import sys; print(sys.version.split()[0])"),
       "sqlite-version":("-I","-S","-c","import sqlite3; print(sqlite3.sqlite_version)"),
       "platform":("-I","-S","-c","import sys; print(sys.platform)")}
def execute(name,approved=False,audit=None):
    if name not in TOOLS or approved is not True:raise ValueError("Allowlisted tool and explicit approval required")
    if audit is None:audit=ROOT/"gateway-audit.jsonl"
    def record(event,code=None):
        with os.fdopen(os.open(audit,os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o600),"a") as f:
            f.write(json.dumps({"utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"tool":name,"event":event,"exit":code})+"\n")
    record("requested")
    try:
        with tempfile.TemporaryDirectory(prefix="aegis-") as cwd:
            env={k:os.environ[k] for k in ("SYSTEMROOT","WINDIR","TEMP","TMP") if k in os.environ}
            p=subprocess.run([sys.executable,*TOOLS[name]],cwd=cwd,env=env,shell=False,capture_output=True,timeout=5)
        result={"status":"ok" if p.returncode==0 else "failed","exit":p.returncode,"output":p.stdout[:1024].decode("utf-8","replace")}
    except (OSError,subprocess.TimeoutExpired):
        result={"status":"failed","exit":None,"output":""}
    record(result["status"],result["exit"])
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("tool",choices=["list",*TOOLS]);a=p.parse_args()
    if a.tool=="list":print(json.dumps(list(TOOLS)));return 0
    if input("Authorize local diagnostic (YES): ")!="YES":return 1
    result=execute(a.tool,True);print(json.dumps(result));return 0 if result["status"]=="ok" else 1
if __name__=="__main__":raise SystemExit(main())
