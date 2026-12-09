# MADE BY JAYADEEP J
"""Local retrieval and optional evidence synthesis. No patient data enters the scraper."""
import datetime, json, os, re, threading, time, urllib.robotparser
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parent
MODEL = 'nvidia/llama-3.1-nemotron-ultra-253b-v1'
ENDPOINT = 'https://integrate.api.nvidia.com/v1/chat/completions'
BASE = 'https://medlineplus.gov'
AGENT = 'SanguisResearchPrototype/1.0'
# Fixed, public medical pages. No arbitrary URLs, search terms or record identifiers.
SOURCES = {
 'liver': ('Liver function tests', '/lab-tests/liver-function-tests/', 'ALB albumin ALP alkaline phosphatase ALT alanine aminotransferase AST aspartate aminotransferase BIL bilirubin GGT gamma glutamyl transferase PROT total protein'),
 'ranges': ('Understanding lab results', '/lab-tests/how-to-understand-your-lab-results/', 'reference ranges units laboratory interpretation abnormal missing'),
 'hcv': ('Hepatitis testing', '/lab-tests/hepatitis-testing/', 'HCV hepatitis fibrosis cirrhosis antibody RNA PCR confirmation'),
 'cmp': ('Comprehensive metabolic panel', '/lab-tests/comprehensive-metabolic-panel-cmp/', 'CREA creatinine ALB albumin PROT total protein liver kidney metabolic'),
 'creatinine': ('Creatinine test', '/lab-tests/creatinine-test/', 'CREA creatinine kidney renal'),
}
SEEDS = {
 'liver': 'Liver blood panels measure several enzymes and proteins, including albumin, ALT, AST, ALP and GGT, as well as bilirubin. These results have different meanings and are considered together with other clinical information. An individual result cannot establish a specific liver disorder.',
 'ranges': 'Laboratory reference intervals can differ between labs and methods. Compare results with the interval printed on the original report, using the same units. Results outside an interval do not automatically indicate illness; results inside it do not guarantee health.',
 'hcv': 'Testing for viral hepatitis uses specific tests for the virus or antibodies. Routine liver chemistry values alone cannot confirm hepatitis C infection. A clinician may need additional tests to establish the cause of abnormal findings.',
 'cmp': 'A comprehensive metabolic panel includes measurements related to liver and kidney function and metabolism. The individual measurements need to be interpreted in combination with the clinical context.',
 'creatinine': 'Creatinine is a waste product measured in blood or urine to help assess kidney function. Other information and tests may be needed to interpret a creatinine result.',
}
# Concise original paraphrases of the cited public pages, not copied text.
# Vercel bundles are read-only. This cache is per warm instance, never durable.
CACHE = Path('/tmp/sanguis-public-reference-cache.json') if os.getenv('VERCEL')=='1' else ROOT / 'data' / 'public_reference_cache.json'
LOCK = threading.Lock()
LAST_REFRESH=0.0
TTL=3600


def seeds():
    return [dict(id=k,title=v[0],url=BASE+v[1],text=SEEDS[k],origin='Bundled reference summary',fetched_at=None) for k,v in SOURCES.items()]

def documents():
    docs = seeds()
    try:
        entries = json.loads(CACHE.read_text(encoding='utf-8'))
        for d in entries:
            key = d['id'].split(':')[0]
            if key in SOURCES and d['url'] == BASE+SOURCES[key][1] and isinstance(d['text'],str):
                docs.append(d)
    except (OSError,ValueError,KeyError,TypeError):
        pass
    return docs

def download(url, cap=900_000):
    with requests.get(url,headers={'User-Agent':AGENT},timeout=(4,8),allow_redirects=False,stream=True) as r:
        if r.status_code != 200: raise ValueError('Source unavailable')
        data=bytearray()
        for b in r.iter_content(8192):
            data.extend(b)
            if len(data)>cap: raise ValueError('Source size limit')
        return bytes(data).decode(r.encoding or 'utf-8',errors='replace')

def refresh(force=False):
    global LAST_REFRESH
    if LAST_REFRESH and time.monotonic()-LAST_REFRESH<(60 if force else TTL): return {"status":"Cached references retained (one-hour refresh interval)","updated":0}
    if not LOCK.acquire(blocking=False): return {'status':'Refresh already running','updated':0}
    try:
        LAST_REFRESH=time.monotonic()
        deadline=time.monotonic()+25
        # Respect robots.txt; fail closed when it cannot be checked.
        try:
            robots=urllib.robotparser.RobotFileParser(); robots.parse(download(BASE+'/robots.txt',100_000).splitlines())
        except Exception:
            return {'status':'Robots policy unavailable; bundled references retained','updated':0}
        updated=[]; errors=[]
        for key,(title,path,_) in SOURCES.items():
            if time.monotonic()>deadline: break
            url=BASE+path
            if not robots.can_fetch(AGENT,url): errors.append(title+' — disallowed'); continue
            delay=max(1,robots.crawl_delay(AGENT) or 1)
            if delay>10: errors.append(title+' — crawl delay exceeds local budget'); continue
            time.sleep(delay)
            try:
                soup=BeautifulSoup(download(url),'html.parser')
                main=soup.select_one('main') or soup.select_one('#content') or soup.select_one('article')
                if main is None: raise ValueError('No article content')
                for x in main.select('script,style,nav,footer,header,aside,form'): x.decompose()
                # Short snippets only, one bounded excerpt per source; no full-page archive.
                paras=[' '.join(p.get_text(' ',strip=True).split()) for p in main.select('p')]
                keywords=SOURCES[key][2].lower().split()
                ranked=sorted((p for p in paras if len(p.split())>=12),key=lambda p:sum(w in p.lower() for w in keywords),reverse=True)
                if not ranked: raise ValueError('No article paragraph')
                snippet=' '.join(ranked[0].split()[:22])
                updated.append(dict(id=key+':web',title=title,url=url,text=snippet,origin='Retrieved web excerpt',fetched_at=datetime.datetime.now(datetime.timezone.utc).isoformat()))
            except Exception: errors.append(title+' — fetch/parse failed')
        if updated:
            old={d['id']:d for d in documents() if d['id'].endswith(':web')}; old.update({d['id']:d for d in updated})
            try:
                temp=CACHE.with_suffix('.tmp'); temp.write_text(json.dumps(list(old.values()),ensure_ascii=False),encoding='utf-8'); temp.replace(CACHE)
            except OSError:
                return {'status':'Cache unavailable; bundled references retained','updated':0,'errors':errors}
        return {'status':'Refresh complete' if updated else 'No live excerpts retrieved; bundled references retained','updated':len(updated),'errors':errors}
    finally: LOCK.release()

def retrieve(result,question="",required=None):
    docs=documents(); fields=set(result.get('values',{}))
    names=' '.join(SOURCES[k][2] for k in ['liver','cmp','creatinine'] if fields.intersection(SOURCES[k][2].split()))
    query=question[:1500]+' laboratory reference ranges units interpretation '+names+' '+('HCV hepatitis testing fibrosis cirrhosis' if result.get('models') else 'missing results interpretation')
    texts=[d['title']+' '+SOURCES[d['id'].split(':')[0]][2]+' '+d['text'] for d in docs]
    vectorizer=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True); matrix=vectorizer.fit_transform(texts); scores=(matrix @ vectorizer.transform([query]).T).toarray().ravel()
    order=sorted(range(len(docs)),key=lambda i:scores[i],reverse=True)
    # Always retain reference-range guidance; include HCV confirmation guidance when a cohort model ran.
    required=sorted(required) if required is not None else ['ranges']+(['hcv'] if result.get('models') else [])
    priority=[next(i for i in order if docs[i]['id']==key) for key in required]
    # Live snippets are background, never replace reviewed bundled passages.
    priority += [i for i in order if docs[i]['id'].endswith(':web') and docs[i]['id'].split(':')[0] in required]
    order=priority+[i for i in order if i not in priority]
    picked=[]; used=set()
    for i in order:
        d=docs[i]; key=d['id']
        if key in used or (scores[i]<=0 and key not in required): continue
        if required and key.split(':')[0] not in required: continue
        used.add(key); picked.append({**d,'citation':f'S{len(picked)+1}','relevance':round(float(scores[i]),3)})
        if len(picked)==8: break
    return picked

def evidence(result, cloud=False, api_key=None):
    sources=retrieve(result)
    output={'retriever':'Local TF-IDF cosine similarity','sources':sources,'status':'Local retrieval completed','model':None,'summary':None}
    return output
