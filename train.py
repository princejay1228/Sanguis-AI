# MADE BY JAYADEEP J
from pathlib import Path
import argparse,json,joblib,hashlib,datetime
import pandas as pd
from sklearn.model_selection import train_test_split,RepeatedStratifiedKFold,cross_validate
from sklearn.metrics import accuracy_score,precision_recall_fscore_support,confusion_matrix
from xgboost import XGBClassifier
import sklearn,xgboost
ROOT=Path(__file__).resolve().parent
FEATURES=['Age','Sex','ALB','ALP','ALT','AST','BIL','CHE','CHOL','CREA','GGT','PROT']
BASELINE=['ALT','AST','GGT']
CLASSES=['Donor cohort','Other studied cohort']
URL='https://archive.ics.uci.edu/ml/machine-learning-databases/00571/hcvdat0.csv'
LIMIT='Educational binary cohort baseline, not a disease detector. Small, nonrandom dataset subset; no clinical or external validation. Scores are uncalibrated.'
def fit(path):
    df=pd.read_csv(path,comment='#'); df['Category']=df.Category.astype(str).str.split('=').str[0]; df=df[df.Category.isin(['0','1','2','3'])].dropna(subset=BASELINE)
    x=df[BASELINE]; y=(df.Category!='0').astype(int)
    a,b,c,d=train_test_split(x,y,test_size=.25,random_state=42,stratify=y)
    model=XGBClassifier(n_estimators=24,max_depth=2,learning_rate=.15,n_jobs=1,random_state=42,eval_metric='logloss'); model.fit(a,c); p=model.predict(b)
    pr,re,f,_=precision_recall_fscore_support(d,p,average='macro',zero_division=0)
    metrics={'author':'MADE BY JAYADEEP J','source':URL,'dataset':Path(path).name,'rows':len(df),'train':len(a),'test':len(b),'classes':CLASSES,'features':BASELINE,'sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'versions':{'sklearn':sklearn.__version__,'xgboost':xgboost.__version__},'limitation':LIMIT,'models':{'XGBoost':{'accuracy':accuracy_score(d,p),'precision':pr,'recall':re,'f1':f,'matrix':confusion_matrix(d,p,labels=[0,1]).tolist()}}}
    # Repeated splits report sensitivity to partitioning, not external or clinical validation.
    cv=cross_validate(XGBClassifier(n_estimators=24,max_depth=2,learning_rate=.15,n_jobs=1,random_state=42,eval_metric='logloss'),x,y,cv=RepeatedStratifiedKFold(n_splits=3,n_repeats=3,random_state=43),scoring={'accuracy':'accuracy','f1':'f1_macro'},n_jobs=1)
    metrics['repeat_cv']={'folds':9,'accuracy_mean':float(cv['test_accuracy'].mean()),'accuracy_sd':float(cv['test_accuracy'].std()),'f1_mean':float(cv['test_f1'].mean()),'f1_sd':float(cv['test_f1'].std()),'limitation':'Repeated splits of same nonrandom subset; not independent validation.'}
    metrics['model_version']=hashlib.sha256(bytes(model.get_booster().save_raw(raw_format='ubj'))).hexdigest()
    bundle={'author':'MADE BY JAYADEEP J','model_version':metrics['model_version'],'models':{'XGBoost':model},'features':FEATURES,'baseline':BASELINE,'classes':CLASSES,'bounds':{f:[float(a[f].min()),float(a[f].max())] for f in BASELINE}}
    return bundle,metrics
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--csv'); p.add_argument('--full',action='store_true'); args=p.parse_args(); path=Path(args.csv) if args.csv else ROOT/'data/hcv_subset.csv'
    if args.full:
        from urllib.request import urlretrieve
        path=ROOT/'data/hcv_full.csv'; urlretrieve(URL,path)
    bundle,metrics=fit(path); (ROOT/'models').mkdir(exist_ok=True); joblib.dump(bundle,ROOT/'models/bundle.joblib'); (ROOT/'models/metrics.json').write_text(json.dumps(metrics,indent=2)); print(json.dumps(metrics,indent=2))
