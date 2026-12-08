# MADE BY JAYADEEP J
"""Optional Chromium fixture checks; no live services or real reports."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from fastapi.testclient import TestClient
from unittest.mock import patch
import app,rag,shutil,json
R=Path(__file__).resolve().parent; S=R/'static'; c=TestClient(app.app)
body={'verified':True,'values':{'ALT':23,'AST':25,'GGT':22},'ranges':{'ALT':'10-20'},'sample':True,'reasoning_consent':False,'question':'Review the verified laboratory values.','allow_baseline':True}
with patch.object(rag,'refresh',return_value={'status':'Fixture','updated':0}),patch.object(app,'NVIDIA',None):
 result=c.post('/api/analyze',json=body).json()
html=(S/'index.html').read_text().replace('<link rel="stylesheet" href="/static/style.css">','<style>'+ (S/'style.css').read_text()+'</style>').replace('<script defer src="/static/config.js"></script>','').replace('<script defer src="/static/app.js"></script>','')
script=(S/'app.js').read_text();status=c.get('/api/status').json()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 try:
  page.set_content(html,wait_until='domcontentloaded');page.evaluate('s=>{window.fetch=async()=>new Response(JSON.stringify(s),{status:200,headers:{"Content-Type":"application/json"}})}',status);page.add_script_tag(content=script);page.wait_for_timeout(350)
  page.evaluate('()=>{if(!crypto.randomUUID)Object.defineProperty(crypto,"randomUUID",{value:()=>"qa-fixture-id"})}');page.click('#sample');page.fill('#reportName','QA synthetic liver panel');page.fill('#rALT','10-20');page.check('#verified');page.click('#analyze');page.wait_for_timeout(400)
  assert page.locator('#attachedName').inner_text()=='QA synthetic liver panel';assert not page.locator('.training').evaluate('(e)=>e.open');assert page.locator('nav button[data-page=models]').get_attribute('aria-current')=='page'
  for width,height in [(1440,1000),(390,844)]:
   page.set_viewport_size({'width':width,'height':height});page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)');page.wait_for_timeout(400)
   bounds=page.evaluate('()=>({bottom:document.querySelector("#newChat").getBoundingClientRect().bottom,dock:document.querySelector("nav").getBoundingClientRect().top,width:document.documentElement.scrollWidth,viewport:innerWidth})');assert bounds['bottom']<bounds['dock'],bounds;assert bounds['width']<=bounds['viewport'],bounds;print('Dock clearance and responsive width:',width,bounds)
  page.evaluate('r=>{switchPage("workspace");renderResult(r);stage(3)}',result);assert 'Above reported interval' in page.locator('#finalValues').inner_text();assert not errors,errors
  print('PASS: named report, collapsed advanced controls, accessible active tab, dock clearance, mobile width, deterministic result table; JS errors:',errors)
 finally:b.close()
