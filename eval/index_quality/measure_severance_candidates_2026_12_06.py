"""Severance row 214: three candidate rewrites ranked on five phrasings (2026-12-06). B (279 chars) chosen: ranks 1/1/2/1/1 vs current 1/1/7/1/5."""
import sys,os; os.environ['HF_HUB_OFFLINE']='1'; sys.path.insert(0,'scripts'); sys.stdout.reconfigure(encoding='utf-8')
import numpy as np, precompute_rag_embeddings as P
T,K,_=P.build_fact_texts(); r=K.index('severance_pay_income_tax')
from sentence_transformers import SentenceTransformer
m=SentenceTransformer(P.EMBED_MODEL)
Q=["malipo ya kuachishwa kazi yanakatwa kodi?","severance pay inakatwa PAYE?","nikipewa kiinua mgongo nakatwa kodi gani","kiinua mgongo kinakatwa kodi?","nimeachishwa kazi nikapewa malipo, nalipa PAYE?"]
def rk(texts):
    e=m.encode([f"passage: {x}" for x in texts],batch_size=16,convert_to_numpy=True,show_progress_bar=False); e/=np.linalg.norm(e,axis=1,keepdims=True)
    o=[]
    for q in Q:
        v=m.encode([f"query: {q}"],convert_to_numpy=True)[0]; v/=np.linalg.norm(v); o.append(list(np.argsort(e@v)[::-1]).index(r)+1)
    return o
print('current',rk(T), len(T[r]))
C={'A':"Malipo ya kuachishwa kazi (severance, kiinua mgongo) yanakatwa kodi kiasi gani? Ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi; hakuna kiwango maalum cha asilimia 15. Kuna kanuni za kugawa malipo ya miaka ya nyuma: thibitisha kiasi chako na TRA (Sheria ya Kodi ya Mapato).",
'B':"Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi; hakuna kiwango maalum cha asilimia 15. Thibitisha na TRA (Sheria ya Kodi ya Mapato).",
'C':"Malipo ya kuachishwa kazi (severance, kiinua mgongo) yanakatwa kodi? Ni mapato ya ajira: PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi; hakuna kiwango maalum cha asilimia 15 (Sheria ya Kodi ya Mapato)."}
for n,c in C.items():
    t=list(T); t[r]=c; print(n,len(c),rk(t))
