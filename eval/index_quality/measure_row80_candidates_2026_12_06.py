import sys,json,os
os.environ['HF_HUB_OFFLINE']='1'
sys.path.insert(0,'scripts')
import numpy as np, precompute_rag_embeddings as P
t,k,_=P.build_fact_texts()
from sentence_transformers import SentenceTransformer
m=SentenceTransformer(P.EMBED_MODEL)
qs=['query: Cheti cha VAT ya zuio kinatolewa lini na kiasi kilichozuiwa kinalipwa lini?','query: VAT ya zuio inalipwa TRA lini?','query: Cheti cha zuio cha VAT kinatolewa lini?']
C={
'A':"Cheti cha VAT ya zuio kinatolewa lini na kiasi kilichozuiwa kinalipwa lini? Cheti: NOT LATER THAN the date on which VAT becomes payable. Kiasi kilichozuiwa kinalipwa TRA within 10 days after the end of each tax period, tangu 1 Julai 2026 (Finance Act 2026 s.95). Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.",
'B':"Cheti cha VAT ya zuio kinatolewa lini, na VAT iliyozuiwa inalipwa TRA lini? Cheti kinatolewa NOT LATER THAN the date on which VAT becomes payable. VAT iliyozuiwa inalipwa TRA within 10 days after the end of each tax period, tangu 1 Julai 2026 (Finance Act 2026 s.95).",
'C':"Cheti cha VAT ya zuio kinatolewa lini na kiasi kilichozuiwa kinalipwa lini? Kinatolewa NOT LATER THAN the date on which VAT becomes payable; kiasi kilichozuiwa kinalipwa within 10 days after the end of each tax period (Finance Act 2026 s.95).",
}
def ranks(texts,row):
    e=m.encode([f"passage: {x}" for x in texts],batch_size=16,convert_to_numpy=True,show_progress_bar=False); e/=np.linalg.norm(e,axis=1,keepdims=True)
    out=[]
    for q in qs:
        qq=m.encode([q],convert_to_numpy=True)[0]; qq/=np.linalg.norm(qq); o=list(np.argsort(e@qq)[::-1]); out.append(o.index(row)+1)
    return out
print('current',ranks(t,80))
for n,c in C.items():
    t2=list(t); t2[80]=c; print(n,len(c),ranks(t2,80))
