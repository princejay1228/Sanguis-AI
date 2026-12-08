# MADE BY JAYADEEP J
"""Constrained evidence selection: cloud outputs cannot introduce free-text clinical claims."""
import re,hashlib
import rag
FIELD_TOPICS={'ALB':'liver','ALP':'liver','ALT':'liver','AST':'liver','BIL':'liver','GGT':'liver','PROT':'cmp','CREA':'creatinine'}
ALIASES={'alt':'liver','ast':'liver','ggt':'liver','alp':'liver','albumin':'liver','alb':'liver','bilirubin':'liver','bil':'liver','liver function tests':'liver','liver tests':'liver','creatinine':'creatinine','crea':'creatinine','kidney function tests':'creatinine','total protein':'cmp','prot':'cmp','comprehensive metabolic panel':'cmp','cmp':'cmp','hepatitis testing':'hcv','hepatitis c testing':'hcv','hcv testing':'hcv','reference ranges':'ranges','reference intervals':'ranges','lab results':'ranges'}
REVIEW='review the verified laboratory values'

def route(question,values):
    q=' '.join(question.lower().strip().rstrip('?.!').split())
    if q==REVIEW:
        topics={FIELD_TOPICS[f] for f in values if f in FIELD_TOPICS}
        return ('report_review',topics|{'ranges'}) if topics else (None,set())
    # Bounded general educational questions. Raw free text is never passed to provider.
    m=re.fullmatch(r'(?:what (?:is|are|does) |explain |tell me about |define |how to interpret )(.+?)(?: measure| mean)?',q)
    if m and m[1] in ALIASES:return ('general_'+ALIASES[m[1]],{ALIASES[m[1]]})
    return None,set()

def catalog(sources,required):
    cards=[]
    for s in sources:
        key=s['id']
        if key not in required or key not in rag.SEEDS:continue
        if s['text']!=rag.SEEDS[key]:continue
        span=hashlib.sha256(s['text'].encode()).hexdigest()[:16]
        cards.append({'claim_id':key,'source_id':s['citation'],'span_id':span,'text':s['text']})
    return cards

def validate(obj,cards):
    if type(obj) is not dict or set(obj)!={'status','findings'} or type(obj['findings']) is not list:raise ValueError('Invalid structured output')
    if obj['status']!='ok':raise ValueError('Model abstained')
    allowed={(c['claim_id'],c['source_id'],c['span_id']):c for c in cards}
    found=[];seen=set()
    for f in obj['findings']:
        if type(f) is not dict or set(f)!={'claim_id','source_id','span_id'} or not all(type(v) is str for v in f.values()):raise ValueError('Invalid finding')
        k=(f['claim_id'],f['source_id'],f['span_id'])
        if k not in allowed or k in seen:raise ValueError('Unknown, irrelevant, duplicate or mismatched source span')
        seen.add(k);found.append(allowed[k])
    if seen!=set(allowed) or not found:raise ValueError('Required evidence coverage missing')
    return found

def render(cards):
    return '\n\n'.join(c['text']+' ['+c['source_id']+']' for c in cards)
