"""Read-only loopback dashboard. No task content or credentials."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from contextlib import closing
import sqlite3,json,argparse,secrets,hmac,base64,sys
ROOT=Path(__file__).resolve().parents[1]
def snapshot(db):
    chars=[{"internal_id":a["id"],"character":a["id"],"title":a["specialty"]} for a in json.loads((ROOT/"agent_registry.json").read_text())["agents"]]
    tasks=[]; state="not initialized"
    if db.is_file():
        try:
            with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True,timeout=1)) as c:
                tasks=[dict(zip(("id","role","state","attempts"),row)) for row in c.execute("SELECT id,role,state,attempts FROM task ORDER BY id LIMIT 200")]
            state="available"
        except sqlite3.Error:state="unavailable"
    sys.path.insert(0,str(ROOT/"memory")) if str(ROOT/"memory") not in sys.path else None
    from bridge import counts
    try:memory=counts(ROOT/"hermes-memory.sqlite3")
    except sqlite3.Error:memory={"available":False,"records":0}
    if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
    from control import health
    from dashboard.metrics import metrics
    return {"metrics":metrics(ROOT,db),"system":health(),"memory":memory,"characters":[{k:x[k] for k in ("internal_id","character","title")} for x in chars],"tasks":tasks,"queue":state,"publication":False}
def handler(db,port,password):
    expected="Basic "+base64.b64encode(("founder:"+password).encode()).decode()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if len(self.headers.get_all("Host",[]))!=1 or self.headers.get("Host") not in (f"127.0.0.1:{port}",f"localhost:{port}"):
                self.send_error(403);return
            if not hmac.compare_digest(self.headers.get("Authorization","").encode(),expected.encode()):
                self.send_response(401);self.send_header("WWW-Authenticate",'Basic realm="Local HERMES OMEGA"');self.send_header("Cache-Control","no-store");self.end_headers();return
            if self.path=="/api/status":
                body=json.dumps(snapshot(db)).encode();kind="application/json"
            elif self.path in ("/","/app.js","/style.css"):
                name={"/":"index.html","/app.js":"app.js","/style.css":"style.css"}[self.path]
                body=(Path(__file__).parent/name).read_bytes()
                kind={"index.html":"text/html","app.js":"text/javascript","style.css":"text/css"}[name]
            else:self.send_error(404);return
            self.send_response(200)
            self.send_header("Content-Type",kind+"; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    return Handler
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8765);a=p.parse_args()
    password=secrets.token_urlsafe(24)
    with ThreadingHTTPServer(("127.0.0.1",a.port),handler(ROOT/"hermes-local.sqlite3",a.port,password)) as s:
        print("Local username: founder\nSession password: "+password,flush=True)
        s.serve_forever()
