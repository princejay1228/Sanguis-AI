# MADE BY JAYADEEP J
"""Run with python -m unittest -v test_serverless. Synthetic test data only."""
import os, subprocess, sys, unittest

class Serverless(unittest.TestCase):
    def test_hosted_mode_requires_secrets(self):
        env={**os.environ,'VERCEL':'1','SANGUIS_ACCESS_CODE':'','SANGUIS_ADMIN_CODE':'','SANGUIS_SIGNING_SECRET':''}
        p=subprocess.run([sys.executable,'-c','import app'],env=env,capture_output=True,text=True)
        self.assertNotEqual(p.returncode,0)
        self.assertIn('Hosted mode requires',p.stderr)

    def test_same_origin_and_ephemeral_training(self):
        env={**os.environ,'VERCEL':'1','SANGUIS_ACCESS_CODE':'a'*24,'SANGUIS_ADMIN_CODE':'b'*24,'SANGUIS_SIGNING_SECRET':'c'*48,'NVIDIA_API_KEY':'','NVIDIA_NIM_API_KEY':''}
        code=r'''
import app, rag, base64, io, json
from PIL import Image
from unittest.mock import patch
from fastapi.testclient import TestClient
c=TestClient(app.app)
a={'X-Sanguis-Access':'a'*24}; admin={**a,'X-Sanguis-Admin':'b'*24}
assert c.get('/').status_code==200
assert 'SANGUIS' in c.get('/').text
for path in ['/static/app.js','/static/style.css','/static/config.js','/sw.js']:
    assert c.get(path).status_code==200,path
assert "SANGUIS_API_ORIGIN = ''" in c.get('/static/config.js').text
s=c.get('/api/status').json();assert s['serverless'] and not s['local_ocr'] and s['max_image_bytes']==3000000
assert str(rag.CACHE).startswith('/tmp/')
assert c.post('/api/train',json={'confirmed':True}).status_code==401
assert c.post('/api/train',json={'confirmed':True},headers=a).status_code==403
original=app.BUNDLE;metrics=app.METRICS
r=c.post('/api/train',json={'confirmed':True},headers=admin);assert r.status_code==200,r.text
assert r.json()['training_mode']=='evaluation_only' and app.BUNDLE is original and app.METRICS is metrics
f=io.BytesIO();Image.new('RGB',(50,50),'white').save(f,format='PNG');img=base64.b64encode(f.getvalue()).decode()
r=c.post('/api/extract',json={'image':img,'provider':'local'},headers=a);assert r.status_code==400 and 'unavailable on Vercel' in r.text
r=c.post('/api/extract',json={'image':img,'provider':'nvidia','consent':False},headers=a);assert r.status_code==400
r=c.post('/api/extract',json={'image':'A'*4200001},headers=a);assert r.status_code==413,r.status_code
body={'verified':True,'values':{'ALT':23,'AST':25,'GGT':22},'sample':True,'reasoning_consent':True,'allow_baseline':True,'question':'Review the verified laboratory values.'}
with patch.object(rag,'refresh',return_value={'status':'Bundled references retained','updated':0}):
    r=c.post('/api/debate',json=body,headers=a);assert r.status_code==200,r.text
    events=[json.loads(x) for x in r.text.splitlines()];assert events[0]['role']=='Reference scraper'
    final=events[-1]['result'];assert final['status']=='Limited local cohort comparison'
    assert final['values']['ALT']==23
    pdf=c.post('/api/report',json=final,headers=a);assert pdf.status_code==200 and pdf.content.startswith(b'%PDF')
'''
        p=subprocess.run([sys.executable,'-c',code],env=env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)

if __name__=='__main__': unittest.main()
