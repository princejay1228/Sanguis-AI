# MADE BY JAYADEEP J
import json,unittest,requests
from unittest.mock import patch
from fastapi.testclient import TestClient
import app,debate
class ProjectTest(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app.app)
        self.body={'verified':True,'values':{'ALT':23,'AST':25,'GGT':22},'sample':True,'reasoning_consent':True,'question':'Review the verified laboratory values.','allow_baseline':True}
        self.refresh=patch.object(app.rag,'refresh',return_value={'status':'Bundled references retained','updated':0});self.refresh.start();self.addCleanup(self.refresh.stop)
    def events(self,body):
        response=self.client.post('/api/debate',json=body);self.assertEqual(response.status_code,200);return [json.loads(x) for x in response.text.splitlines()]
    def test_cloud_first(self):
        calls=[]
        class Mock:
            def raise_for_status(self): pass
            def json(self):return {'choices':[{'message':{'content':json.dumps({'status':'ok','findings':[{k:v for k,v in a.items() if k!='text'} for a in calls[-1][1]['approved_cards']]})}}]}
        def fake(url,**kw):calls.append((kw['json']['model'],json.loads(kw['json']['messages'][1]['content'])));return Mock()
        with patch.object(app,'NVIDIA','test-only'),patch.object(debate.requests,'post',side_effect=fake):
            e=self.events(self.body);r=e[-1]['result'];self.assertTrue(e[-1]['complete']);self.assertEqual(r['models'],[]);self.assertEqual(calls[0][0],'qwen/qwen3.5-122b-a10b');self.assertEqual(len(calls[1][1]['previous_answers']),1);self.assertEqual(e[0]['role'],'Reference scraper');self.assertEqual(e[2]['role'],'Retrieval');self.assertEqual(r['values']['ALT'],23)
            pdf=self.client.post('/api/report',json=r);self.assertTrue(pdf.content.startswith(b'%PDF'))
    def test_fallback(self):
        with patch.object(app,'NVIDIA',None):
            r=self.events(self.body)[-1]['result'];self.assertEqual(r['status'],'Limited local cohort comparison');self.assertEqual(len(r['models']),1)
            r=self.events({**self.body,'values':{'ALT':23}})[-1]['result'];self.assertEqual(r['status'],'Unable to analyze');self.assertEqual(r['models'],[])
            r=self.events({**self.body,'values':{},'allow_baseline':False,'question':'What is albumin?'})[-1]['result'];self.assertEqual(r['status'],'Unable to analyze')
    def test_invalid_no_local_prediction(self):
        class Mock:
            def raise_for_status(self):pass
            def json(self):return {'choices':[{'message':{'content':'{"status":"ok","text":"ALT is 100 [S99]"}'}}]}
        with patch.object(app,'NVIDIA','test-only'),patch.object(debate.requests,'post',return_value=Mock()):
            r=self.events(self.body)[-1]['result'];self.assertEqual(r['status'],'Unable to analyze');self.assertEqual(r['models'],[])
    def test_nemotron_fallback(self):
        calls=[]
        class Mock:
            def __init__(self,ctx):self.ctx=ctx
            def raise_for_status(self):pass
            def json(self):return {'choices':[{'message':{'content':json.dumps({'status':'ok','findings':[{k:v for k,v in a.items() if k!='text'} for a in self.ctx['approved_cards']]})}}]}
        def fake(url,**kw):
            model=kw['json']['model'];calls.append(model)
            if model=='ultra':
                resp=requests.Response();resp.status_code=404;raise requests.HTTPError(response=resp)
            return Mock(json.loads(kw['json']['messages'][1]['content']))
        with patch.dict('os.environ',{'NVIDIA_REASONING_MODEL':'ultra','NVIDIA_REASONING_FALLBACK':'550b'}),patch.object(app,'NVIDIA','test-only'),patch.object(debate.requests,'post',side_effect=fake):
            r=self.events(self.body)[-1]['result'];self.assertEqual(r['evidence']['model'],'550b');self.assertEqual(r['models'],[])
    def test_train(self):self.assertEqual(self.client.post('/api/train',json={'confirmed':True}).status_code,200)
if __name__=='__main__':unittest.main()
