from contextlib import closing
import unittest,tempfile,sqlite3,threading,urllib.request,urllib.error,base64,importlib.util,json
from pathlib import Path
spec=importlib.util.spec_from_file_location("dashboard_server",Path(__file__).parent/"dashboard/server.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_http(self):
        with tempfile.TemporaryDirectory() as t:
            db=Path(t)/"test.sqlite3"
            with closing(sqlite3.connect(db)) as c, c:
                c.execute("CREATE TABLE task(id,role,state,attempts,objective,result)")
                c.execute("INSERT INTO task VALUES(1,'OMEGA','pending',0,'PRIVATE OBJECTIVE','PRIVATE RESULT')")
            s=m.ThreadingHTTPServer(("127.0.0.1",0),m.handler(db,0,"test"))
            port=s.server_address[1];s.RequestHandlerClass=m.handler(db,port,"test")
            th=threading.Thread(target=s.serve_forever,daemon=True);th.start()
            url=f"http://127.0.0.1:{port}/api/status"
            try:
                with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(url)
                self.assertEqual(e.exception.code,401)
                auth="Basic "+base64.b64encode(b"founder:test").decode()
                with urllib.request.urlopen(urllib.request.Request(url,headers={"Authorization":auth})) as q:
                    raw=q.read().decode();self.assertNotIn("PRIVATE",raw);data=json.loads(raw)
                    self.assertEqual(len(data["characters"]),14);self.assertEqual(data["tasks"][0]["role"],"OMEGA")
                with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(urllib.request.Request(url,headers={"Authorization":auth,"Host":"evil.example"}))
                self.assertEqual(e.exception.code,403)
            finally:s.shutdown();s.server_close();th.join()
