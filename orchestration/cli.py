import argparse,json
from pathlib import Path
from .core import Workflow,registry,plan,ROOT
from .providers import Provider
def execute(w,provider,limit):
    for _ in range(limit):
        task=w.claim()
        if not task:break
        try:
            prompt=(ROOT/registry()[task["role"]]["prompt"]).read_text(encoding="utf-8")
            result=provider.generate(prompt,task)
            w.finish(task["id"],result)
        except Exception as e:
            w.fail(task["id"])
            print("Task failed:",task["id"],type(e).__name__)
            break
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--db",required=True,type=Path)
    sub=a.add_subparsers(dest="action",required=True)
    p=sub.add_parser("plan");p.add_argument("objective");p.add_argument("--specialist",choices=registry(),default="TITAN")
    sub.add_parser("status")
    p=sub.add_parser("approve");p.add_argument("id",type=int)
    p=sub.add_parser("run");p.add_argument("--provider",choices=["mock","ollama","openai"],default="mock");p.add_argument("--model",default="");p.add_argument("--limit",type=int,choices=range(1,7),default=6);p.add_argument("--allow-external",action="store_true")
    x=a.parse_args()
    if x.action=="run" and x.provider=="openai" and not x.allow_external:a.error("Explicit external data transfer and cost approval required")
    w=Workflow(x.db)
    try:
        if x.action=="plan":plan(w,x.objective,x.specialist)
        elif x.action=="approve":w.approve(x.id)
        elif x.action=="run":execute(w,Provider(x.provider,x.model),x.limit)
        print(json.dumps(w.status(),indent=2))
    finally:w.close()
if __name__=="__main__":main()
