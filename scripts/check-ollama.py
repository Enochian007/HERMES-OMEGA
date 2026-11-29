"""Read-only loopback Ollama diagnostics. Does not download or invoke models."""
import json,sys,urllib.request
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def probe(model=None):
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:
        with opener.open("http://127.0.0.1:11434/api/tags",timeout=3) as response:
            raw=response.read(65537)
        if len(raw)>65536:raise ValueError("Response too large")
        data=json.loads(raw)
        models=data["models"]
        if not isinstance(models,list):raise ValueError("Invalid model list")
        names=[m["name"] for m in models if isinstance(m,dict) and isinstance(m.get("name"),str)]
        return {"reachable":True,"models":names,"requested_model_present":model in names if model else None,"inference_verified":False}
    except (OSError,ValueError,KeyError,TypeError):
        return {"reachable":False,"models":[],"requested_model_present":False if model else None,"inference_verified":False}
if __name__=="__main__":
    model=sys.argv[1] if len(sys.argv)==2 else None
    result=probe(model)
    print(json.dumps(result,indent=2))
    sys.exit(0 if result["reachable"] and (not model or result["requested_model_present"]) else 1)
