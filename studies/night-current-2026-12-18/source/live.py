from pathlib import Path
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
 for d in ['solo3','team3']:
  b=p.chromium.launch(executable_path=str(Path.home()/'.cache/ms-playwright/chromium-1228/chrome-linux/chrome'),headless=True,args=['--use-gl=angle','--use-angle=gl','--enable-gpu','--ignore-gpu-blocklist','--disable-background-networking'])
  page=b.new_page(viewport={'width':960,'height':540})
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
  page.goto((Path(d)/'index.html').resolve().as_uri())
  page.keyboard.press('Enter')
  page.keyboard.down('ArrowUp')
  page.wait_for_timeout(1100)
  page.keyboard.down('ArrowRight')
  page.wait_for_timeout(220)
  page.keyboard.up('ArrowRight')
  page.keyboard.down('Space')
  page.wait_for_timeout(600)
  v=page.evaluate('[s.distance,s.x,s.boost,ac.state,renderer.info.render.calls,scene.children.filter(c=>!Number.isFinite(c.position.z)).length]')
  page.keyboard.up('Space')
  page.keyboard.up('ArrowUp')
  page.keyboard.press('r')
  page.wait_for_timeout(120)
  print(d,v,errors[:2],flush=True)
  assert not errors and v[0]>0 and v[1]>0 and v[2]<1 and v[3]=='running' and v[5]==0 and page.evaluate('running && s.distance<1')
  b.close()
