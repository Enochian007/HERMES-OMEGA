"""Local snapshot and non-overwriting recovery."""
import re
import argparse,datetime,hashlib,json,sqlite3,shutil,tempfile
from pathlib import Path
from contextlib import closing
ROOT=Path(__file__).resolve().parent
DBS=("projects.sqlite3","scheduler.sqlite3","hermes-local.sqlite3","hermes-memory.sqlite3","improvement.sqlite3","integration-review.sqlite3")
CONFIG=("agent_registry.json","integrations/registry.json")
ALLOWED=set(DBS+CONFIG)
def allowed(name):
    return name in ALLOWED or re.fullmatch(r"mission-workflows/mission-[1-9][0-9]*\.sqlite3",name) is not None

def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def backup(root,dest):
    dest.mkdir(mode=0o700,parents=True,exist_ok=False)
    try:
        entries={}
        names=DBS+CONFIG+tuple(p.relative_to(root).as_posix() for p in sorted((root/"mission-workflows").glob("mission-*.sqlite3")) if allowed(p.relative_to(root).as_posix()) and not p.is_symlink())
        for name in names:
            src=root/name
            if not src.is_file():continue
            target=dest/name;target.parent.mkdir(parents=True,exist_ok=True)
            if name in DBS or name.startswith("mission-workflows/"):
                with closing(sqlite3.connect(src.resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as a, closing(sqlite3.connect(target)) as b:
                    a.backup(b)
                    if b.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("Database integrity failure")
            else:shutil.copyfile(src,target)
            entries[name]=digest(target)
        (dest/"manifest.json").write_text(json.dumps(entries,indent=2))
        return entries
    except Exception:
        shutil.rmtree(dest);raise
def verify(src):
    entries=json.loads((src/"manifest.json").read_text())
    if not isinstance(entries,dict) or not entries or not all(allowed(n) for n in entries):raise ValueError("Invalid manifest")
    for name,h in entries.items():
        p=src/name
        if not p.resolve().is_relative_to(src.resolve()) or not p.is_file() or digest(p)!=h:raise ValueError("Integrity failure: "+name)
    return entries
def recover(src,dest):
    entries=verify(src)
    dest.mkdir(mode=0o700,parents=True,exist_ok=False)
    try:
        for name,h in entries.items():
            target=dest/name;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src/name,target)
            if digest(target)!=h:raise ValueError("Copy integrity failure")
        shutil.copyfile(src/"manifest.json",dest/"manifest.json")
    except Exception:
        shutil.rmtree(dest);raise
    return entries
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["backup","preview","recover"]);p.add_argument("source",nargs="?");p.add_argument("destination",nargs="?");a=p.parse_args()
    if a.action=="backup":
        dest=ROOT/"backups"/datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        if input("Create private plaintext backup? YES: ")!="YES":return 1
        print(dest,backup(ROOT,dest))
    elif a.action=="preview":
        if not a.source:p.error("Backup source required")
        print(json.dumps(verify(Path(a.source)),indent=2))
    else:
        if not a.source or not a.destination:p.error("Source and new destination required")
        print(json.dumps(verify(Path(a.source)),indent=2))
        if input("Recover into new directory? YES: ")!="YES":return 1
        recover(Path(a.source),Path(a.destination))
    return 0
if __name__=="__main__":raise SystemExit(main())
