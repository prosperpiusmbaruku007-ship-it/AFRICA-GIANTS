import sys,json,re,collections
sys.path.insert(0,'.'); sys.path.insert(0,'scratch')
from s2_load import *
import numpy as np
from sentence_transformers import SentenceTransformer
emb=np.load('kaggle/rag_embeddings.npy'); texts=json.load(open('kaggle/rag_facts_text.json',encoding='utf-8'))
e5=SentenceTransformer('intfloat/multilingual-e5-base',device='cpu'); norm=emb/(np.linalg.norm(emb,axis=1,keepdims=True)+1e-10)
def retrieve_scored(question,top_k=3):
    q=e5.encode(['query: '+question])[0]; q=q/(np.linalg.norm(q)+1e-10); sc=norm@q
    return [(texts[i],float(sc[i])) for i in np.argsort(sc)[-top_k:][::-1]]
from chike.core_v2 import phrase as P
fp=[i for i in N if (N[i]['v2'].get('phrase') or {}).get('why')=='phrased']
tok=lambda t:set(w for w in re.findall(r"[a-z0-9]{4,}",t.lower()))
out={}
for i in fp:
    q=N[i]['v2'].get('canonical') or live[i]['question_sw']
    sc=retrieve_scored(q,4)
    facts,best=P.select_facts([(t,s) for t,s in sc],P.DEFAULT_MIN_SCORE)
    g=tok(live[i]['correct_answer_sw'])
    ov=lambda t:len(g&tok(t))/max(1,len(g))
    out[i]={'top4_ov':[round(ov(t),2) for t,s in sc],'top4_sc':[round(s,3) for t,s in sc],'n_sel':len(facts),'sel_ov':[round(ov(t),2) for t in facts],'reply_ov_fact':[round(len(tok(N[i]['reply'])&tok(t))/max(1,len(tok(N[i]['reply']))),2) for t in facts]}
json.dump(out,open('scratch/s2_retr_out.json','w'))
print('done',len(out))
