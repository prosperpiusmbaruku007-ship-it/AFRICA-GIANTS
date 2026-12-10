# -*- coding: utf-8 -*-
"""The 47 'no fact in the whole index overlaps the gold >= .30' writer rows of the stage-2 run; 20 of them in sha256(id) order, each printed with the gold, the AWQ reply, the top-3 retrieved facts and the single best-overlap fact of the 184-row served index, for a PERSON to read (R38)."""
import hashlib, json, re, sys
sys.path.insert(0, 'scratch'); sys.path.insert(0, '.')
sys.path.insert(0, 'eval/controls/stage2_diagnosis_2026_12_10')
from s2_load import *
import numpy as np
from sentence_transformers import SentenceTransformer
texts = json.load(open('kaggle/rag_facts_text.json', encoding='utf-8')); emb = np.load('kaggle/rag_embeddings.npy')
e5 = SentenceTransformer('intfloat/multilingual-e5-base', device='cpu'); norm = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
o = json.load(open('scratch/s2_retr_out.json'))
tok = lambda t: set(re.findall(r"[a-z0-9]{4,}", t.lower())); T = [tok(t) for t in texts]
ov = lambda g, t: len(g & t) / max(1, len(g))
gap = []
for i in o:
    if nv(i) != 'wrong': continue
    g = tok(live[i]['correct_answer_sw']); allbest = max(ov(g, t) for t in T); sel = max(o[i]['sel_ov']) if o[i]['sel_ov'] else 0
    if sel < 0.30 and allbest < 0.30: gap.append(i)
gap.sort(key=lambda i: hashlib.sha256(i.encode()).hexdigest())
json.dump(gap, open('scratch/gap_ids.json', 'w'))
print(len(gap), 'index-gap-proxy rows; reading', gap[:20])
if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for i in gap[lo:hi]:
        q = N[i]['v2']['canonical']; v = e5.encode(['query: ' + q])[0]; v /= np.linalg.norm(v); sc = norm @ v
        g = tok(live[i]['correct_answer_sw']); b = max(range(len(T)), key=lambda k: ov(g, T[k]))
        print('##', i, '|', q[:100]); print('  GOLD:', live[i]['correct_answer_sw'][:210].replace('\n', ' '))
        print('  AWQ :', N[i]['reply'][:110].replace('\n', ' '))
        for k in np.argsort(sc)[-3:][::-1]: print('  top %.3f #%d: %s' % (sc[k], k, texts[k][:190].replace('\n', ' ')))
        print('  bestoverlap %.2f #%d: %s' % (ov(g, T[b]), b, texts[b][:150].replace('\n', ' ')))
