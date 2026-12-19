"""One bounded Hermes session. Forward local chat to loopback with an explicit MP4."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import base64,hashlib,json,threading,subprocess,sys,urllib.request,urllib.error,os,tempfile
clip,prompt,mode=sys.argv[1:]
if mode not in ("critic","edit"): raise SystemExit("Expected critic or edit")
if not os.environ.get("HERMES_HOME"): raise SystemExit("Set an isolated HERMES_HOME")
if not Path("game").is_dir(): raise SystemExit("Run beside the private game copy")
raw=Path(clip).read_bytes()
if len(raw)>8000000 or raw[4:8]!=b"ftyp": raise SystemExit("Supply a short MP4 under 8 MB")
video=dict(type="video_url",video_url=dict(url="data:video/mp4;base64,"+base64.b64encode(raw).decode()))
marker="[LOCAL_MP4]"
if marker not in Path(prompt).read_text(): raise SystemExit("Missing explicit video marker")
seen=[]
class Relay(BaseHTTPRequestHandler):
 def log_message(self,*args): pass
 def do_GET(self):
  if self.path!="/v1/models": return self.send_error(404)
  self.forward(None)
 def do_POST(self):
  if self.path!="/v1/chat/completions": return self.send_error(404)
  length=int(self.headers.get("Content-Length",0))
  if length<=0 or length>24000000: return self.send_error(413)
  body=json.loads(self.rfile.read(length))
  for m in body["messages"]:
   if m["role"]!="user" or marker not in str(m["content"]):continue
   value=m["content"]
   m["content"]=([dict(type="text",text=value)] if isinstance(value,str) else value)+[video]
   seen.append(hashlib.sha256(raw).hexdigest())
   print("MP4 attached",seen[-1],flush=True)
   break
  self.forward(json.dumps(body).encode())
 def forward(self,data):
  try:
   res=urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:18997"+self.path,data=data,headers={"Content-Type":"application/json"}),timeout=120)
  except urllib.error.HTTPError as e:res=e
  with res:
   self.send_response(res.status)
   self.send_header("Content-Type",res.headers.get("Content-Type","application/json"))
   self.end_headers()
   for chunk in res:self.wfile.write(chunk)
server=ThreadingHTTPServer(("127.0.0.1",0),Relay)
threading.Thread(target=server.serve_forever,daemon=True).start()
cmd=[str(Path.home()/".local/bin/hermes"),"chat","--provider","custom","--base-url",f"http://127.0.0.1:{server.server_port}/v1","--api-key","local","--model","qwen4-35b-a3b","--toolsets","file","--max-turns","10","--run-budget","220","--reasoning","none","--oneshot","-Q","--query-file",str(Path(prompt).resolve())]
if mode=="edit":cmd.extend(["--skills","game-dev-workstream,game-pipeline-builder,visualforge,game-design-review"])
with tempfile.TemporaryDirectory() as scratch:
 r=subprocess.run(cmd,cwd="game" if mode=="edit" else scratch,timeout=260)
server.shutdown()
if not seen:sys.exit("No MP4 attachment observed")
sys.exit(r.returncode)
