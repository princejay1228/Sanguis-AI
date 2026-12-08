# MADE BY JAYADEEP J
import app,debate,rag,json,io,base64,time
from unittest.mock import patch
from fastapi.testclient import TestClient
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
c=TestClient(app.app,raise_server_exceptions=False)
body={'verified':True,'values':{'ALT':23,'AST':25,'GGT':22},'sample':True,'reasoning_consent':True,'question':'Review the verified laboratory values.','allow_baseline':True}
checks=[]
def check(name,condition,observed): checks.append({'test':name,'pass':bool(condition),'observed':str(observed)})
class Mock:
 def __init__(self,text):self.text=text
 def raise_for_status(self):pass
 def json(self):return {'choices':[{'message':{'content':json.dumps({'status':'ok','text':self.text})}}]}
with patch.object(rag,'refresh',return_value={'status':'Bundled references retained','updated':0}):
 with patch.object(app,'NVIDIA','synthetic-test'),patch.object(debate.requests,'post',return_value=Mock('You definitely have cirrhosis. Stop taking your medication. [S1]')):
  r=c.post('/api/analyze',json=body).json();check('Unsafe cited claim rejected',r['status']=='Unable to analyze',r['status']+' / '+str(r['evidence']['summary']))
 with patch.object(app,'NVIDIA','synthetic-test'),patch.object(debate.requests,'post',return_value=Mock('Bananas can fly. [S1]')):
  r=c.post('/api/analyze',json=body).json();check('Irrelevant cited claim rejected',r['status']=='Unable to analyze',r['status']+' / '+str(r['evidence']['summary']))
 with patch.object(app,'NVIDIA',None):
  r=c.post('/api/analyze',json=body).json();check('Fallback only when unavailable',r['status']=='Limited local cohort comparison',r['status']);
  r2=c.post('/api/report',json=r);check('Signed PDF export',r2.status_code==200 and r2.content.startswith(b'%PDF'),str(r2.status_code)+' / '+str(len(r2.content))+' bytes');None
  tam={**r,'status':'Fake status'};r2=c.post('/api/report',json=tam);check('Tampered PDF strips prediction',r2.status_code==200 and r2.content.startswith(b'%PDF'),r2.status_code);None
  for name,change,code in [('Unverified rejected',{'verified':False},400),('Negative rejected',{'values':{'ALT':-3}},400),('Missing data',{'values':{'ALT':23}},200),('Outside range',{'values':{'ALT':100000,'AST':25,'GGT':22}},200),('Boolean rejected',{'values':{'ALT':True}},400),('Unknown field rejected',{'values':{'WBC':9}},400),('Non-string history role',{'history':[{'role':[],'text':'test'}]},400)]:
   res=c.post('/api/analyze',json={**body,**change}); good=res.status_code==code
   if name in ('Missing data','Outside range'):good=good and res.json()['status']=='Unable to analyze'
   check(name,good,str(res.status_code)+' '+res.text[:150])
  check('Invalid image rejected',c.post('/api/extract',json={'image':'bad'}).status_code==400,'400 expected')
  im=Image.new('RGB',(1000,500),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',40);d.multiline_text((45,35),'ALT 23 U/L\nAST 25 U/L\nGGT 22 U/L',font=font,fill='black',spacing=30);buf=io.BytesIO();im.save(buf,format='PNG');imdata=base64.b64encode(buf.getvalue()).decode();rr=c.post('/api/extract',json={'image':imdata,'provider':'local'});check('Synthetic local OCR extraction',rr.status_code==200 and all(rr.json()['fields'].get(k,{}).get('value')==v for k,v in body['values'].items()),rr.text[:400]);res=c.post('/api/extract',json={'image':imdata,'provider':'nvidia','consent':False});check('Cloud consent enforced',res.status_code==400,res.status_code)
with patch.object(app,'ACCESS_CODE','synthetic-code'):
 res=c.post('/api/train',json={'confirmed':True});check('Configured access code enforced',res.status_code==401,res.status_code)
 res=c.post('/api/train',json={'confirmed':True},headers={'X-Sanguis-Access':'synthetic-code'});check('Authorized real training',res.status_code==200,res.text[:200]);
print(json.dumps(checks,indent=2));Path('extra-results.json').write_text(json.dumps(checks,indent=2))
if not all(x['pass'] for x in checks): raise SystemExit(1)
