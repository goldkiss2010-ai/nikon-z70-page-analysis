from pathlib import Path
import sys, re, zipfile, tempfile, json, html, csv
from collections import Counter
import pandas as pd
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

ZIP=Path(sys.argv[1] if len(sys.argv)>1 else 'nikon_metrics.zip')
OUT=Path(sys.argv[2] if len(sys.argv)>2 else '.')
OUT.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(ZIP) as z:
    prefix=next(n[:-len('pages.csv')] for n in z.namelist() if n.endswith('/pages.csv'))
    pages=pd.read_csv(z.open(prefix+'pages.csv')).set_index('model'); sections=pd.read_csv(z.open(prefix+'sections.csv'))
    docs={}
    for model in pages.index:
        soup=BeautifulSoup(z.read(prefix+'html/'+model+'.html'),'lxml')
        overview=soup.find('h2',string=lambda x:x and x.strip()=='Overview')
        specs=soup.find('h2',string=lambda x:x and x.strip()=='Specifications')
        assert overview and specs
        bullets=overview.find_next_sibling(); assert bullets.name=='ul'
        for sup in bullets.select('sup'): sup.decompose()
        intro=' '.join(x.get_text(' ',strip=True) for x in soup.select('.mod-productSpec-item'))
        ov=bullets.get_text(' ',strip=True)
        sp=[]
        for x in specs.next_siblings:
            if getattr(x,'name',None)=='h2': break
            if getattr(x,'name',None) in ('h3','table','p','ul','div'): sp.append(x.get_text(' ',strip=True))
        docs[model]={'intro':intro+' '+ov,'overview':ov,'specs':' '.join(sp)}
# Normalize only explicit forms; pure numbers and model names removed. Hyphenated terms retained.
pattern=re.compile(r"[a-z0-9]+(?:[-’'][a-z0-9]+)*",re.I)
stop=set(ENGLISH_STOP_WORDS)|{'nikon','nikkor','z','ii','iii','camera','cameras','series','format','type','types','based','approx','mm','m','s','x','p','l','h','f','g','b','c','d','e','a','n','r','t','u','v','w','bit','bits'}
stop -= {"first","ever","highest","last"}
variants={'captures':'capture','capturing':'capture','subjects':'subject','videos':'video','recipes':'recipe','images':'image','colors':'color','fastest':'fast','faster':'fast','shoot':'shooting','shoots':'shooting','recordings':'recording'}
def tokens(s):
    s=re.sub(r'\bz\s*(?:70|50|30|9|8|7|6|5|fc|f)(?:\s*(?:iii|ii|iic))?\b',' ',s.lower())
    out=[]
    for t in pattern.findall(s):
        if not re.search('[a-z]',t) or t in stop or re.fullmatch(r'z\d+[a-z]*',t): continue
        out.append(variants.get(t,t))
    return out
models=list(pages.index); data={}; sim={}; tf={}
for scope in ['intro','overview','specs']:
    ts=[tokens(docs[m][scope]) for m in models]; data[scope]={m:Counter(t) for m,t in zip(models,ts)}
    vec=TfidfVectorizer(analyzer=lambda x:x,lowercase=False, norm='l2',smooth_idf=True); X=vec.fit_transform(ts); words=vec.get_feature_names_out(); mat=cosine_similarity(X)
    sim[scope]={m:float(mat[models.index('Z70'),i]) for i,m in enumerate(models) if m!='Z70'}
    tf[scope]={m:sorted([(str(words[j]),float(v)) for j,v in zip(X[i].indices,X[i].data)],key=lambda a:(-a[1],a[0])) for i,m in enumerate(models)}
# Reproducible machine-readable word counts and scores.
with (OUT/'nikon_word_statistics.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['scope','model','term','count','normalized_per_100_content_tokens','tfidf'])
    for scope in data:
        for m,c in data[scope].items():
            scores=dict(tf[scope][m]); total=sum(c.values())
            for word,num in sorted(c.items()): w.writerow([scope,m,word,num,round(100*num/total,6),scores.get(word,0)])
with (OUT/'nikon_similarity.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['scope','model','cosine_similarity_with_Z70']);
    for scope in sim:
        for m,v in sorted(sim[scope].items(),key=lambda x:-x[1]):w.writerow([scope,m,v])
