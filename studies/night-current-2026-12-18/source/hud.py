import sys,os,subprocess,base64,json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(sys.argv[1])
js='\n'.join((d/(f+'.js')).read_text() for f in ['drive','city','fleet'])
assert not re.search(r'fetch\(|XMLHttpRequest|WebSocket|https?://|localStorage|eval\(|document.cookie|import\(',js)
html=Path('shell.html').read_text().replace('/*LIB*/',Path('node_modules/three/build/three.cjs').read_text()).replace('/*GAME*/',js)
out=d/'index.html';out.write_text(html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(Path.home()/'.cache/ms-playwright/chromium-1228/chrome-linux/chrome'),headless=True,args=['--use-gl=angle','--use-angle=gl','--enable-gpu','--ignore-gpu-blocklist','--disable-background-networking','--no-first-run'])
 page=b.new_page(viewport={'width':960,'height':540})
 page.set_default_timeout(6000)
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
 page.on('pageerror',lambda e:print('ERROR',str(e)[:300],flush=True))
 page.on('console',lambda m:print(m.text[:180],flush=True) if m.type=='error' else None)
 page.add_init_script("let seed=87311;Math.random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)")
 page.goto(out.resolve().as_uri()+'?test')
 assert page.evaluate('window.loaded')
 print(page.evaluate('''()=>{let gl=renderer.getContext();return [gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL),renderer.info.render.calls]}'''),flush=True)
 tests=page.evaluate('''()=>{let results={};function run(keys,n,extras={}){reset();Object.assign(s,extras);for(let i=0;i<n;i++)drive(s,keys,1/60);return structuredClone(s)}
 let a=run({up:true},300,{rivals:[{x:-4,z:-35},{x:5,z:-65},{x:4,z:-95}]}),t=run({up:true,boost:true},30,{speed:65}),h=run({up:true},1,{speed:50,rivals:[{x:0,z:-1},{x:5,z:-65},{x:4,z:-95}]}),l=run({left:true,up:true},180),r=run({right:true,up:true},180),br=run({down:true},60,{speed:40}),co=run({},60);
 reset();render();return {cap:a.speed>55&&a.speed<=65.01,boost:t.speed>65&&t.boost<1,hit:h.hit>0&&h.speed<50,left:l.x>=-7&&l.x<-1,right:r.x<=7&&r.x>1,brake:br.speed<30&&br.speed>=0,clock:Math.abs(co.time-1)<0.01,relative:run({up:true},1,{speed:55}).rivals[0].z>-35,stats:[a.speed,t.speed,h.speed,h.hit,l.x,r.x,co.time]}}''')
 print(tests,flush=True)
 page.keyboard.press('Enter');page.keyboard.down('ArrowUp')
 v='movie' in sys.argv
 if v:proc=subprocess.Popen(['ffmpeg','-y','-v','error','-framerate','20','-f','image2pipe','-vcodec','mjpeg','-i','-','-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf','16','-preset','veryfast',str(d/'hud.mp4')],stdin=subprocess.PIPE)
 rows=[]
 for i in range(420):
  for at,key,down in [(20,'ArrowRight',1),(38,'ArrowRight',0),(65,'Space',1),(105,'Space',0),(116,'ArrowLeft',1),(144,'ArrowLeft',0),(195,'ArrowRight',1),(211,'ArrowRight',0),(228,'Space',1),(260,'Space',0)]:
   if at==i:(page.keyboard.down if down else page.keyboard.up)(key)
  cap=v or i in [0,90,202,315]
  row=page.evaluate('''cap=>{for(let j=0;j<3;j++)step();if(cap)render();return [s.time,s.x,s.speed,s.distance,s.boost,s.hit,s.won,cap?renderer.domElement.toDataURL("image/jpeg",.92):""]}''',cap)
  img=row.pop();rows.append(row)
  if cap:
   data=page.screenshot(type="jpeg",quality=90)
   if v:proc.stdin.write(data)
   if i in [0,90,202,315]:(d/(str(i)+'.jpg')).write_bytes(data)
 if v:proc.stdin.close();assert proc.wait()==0
 page.keyboard.up('ArrowUp');page.keyboard.press('r')
 tests['reset']=page.evaluate('s.distance===0 && !s.won && s.speed===0 && running')
 tests['win']=rows[-1][-1];tests['finish_time']=rows[-1][0];tests['hits']=sum(x[5]>0 and y[5]<=0 for x,y in zip(rows[1:],rows))
 print(tests,flush=True)
 (d/'tests.json').write_text(json.dumps(tests));(d/'trace.json').write_text(json.dumps(rows))
 b.close()
