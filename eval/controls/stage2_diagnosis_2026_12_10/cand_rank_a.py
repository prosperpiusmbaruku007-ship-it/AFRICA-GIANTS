import importlib.util, json, sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'eval/index_quality')
import measure_gap_rows_2026_12_10 as M
from sentence_transformers import SentenceTransformer
spec=importlib.util.spec_from_file_location('p','scripts/precompute_rag_embeddings.py'); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
e5=SentenceTransformer(P.EMBED_MODEL,device='cpu')
CAND={
 'b2':('vat_withholding_certificate_timing',"Certificate ya VAT withholding (cheti cha VAT ya zuio) inatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti: NOT LATER THAN the date on which VAT becomes payable. Kiasi kilichozuiwa kinalipwa TRA within 10 days after the end of each tax period, tangu 1 Julai 2026 (Finance Act 2026 s.95). Hizi ni tarehe mbili tofauti. Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa."),
 'c2':('gn487a_nature',"GN 487A inakataza wageni (wasio raia) kufanya biashara zipi? Ni Amri ya marufuku ya biashara yenye shughuli 15, si ya uhamiaji wala vibali vya makazi: rejareja na jumla, pesa za simu, ukarabati wa simu, saluni, usafi, uchimbaji mdogo, posta, uongozaji watalii, redio na TV, makumbusho, udalali, clearing and forwarding, ununuzi wa mazao shambani, kamari, viwanda vidogo. Baadhi zina vighairi."),
 'c3':('gn487a_nature',"GN 487A inazuia wageni (wasio raia) kufanya biashara zipi? Shughuli 15 zimekatazwa, si masuala ya uhamiaji: biashara ya rejareja na jumla, pesa za simu, ukarabati wa simu, saluni, usafi, uchimbaji mdogo, posta, uongozaji watalii, redio na TV, makumbusho, udalali, clearing and forwarding, mazao shambani, kamari, viwanda vidogo."),
 'c4':('gn487a_nature',"GN 487A inakataza wageni kufanya biashara zipi? Shughuli 15 zimekatazwa (si masuala ya uhamiaji): rejareja na jumla, pesa za simu, ukarabati wa simu, saluni, usafi, uchimbaji mdogo, posta, utalii, redio na TV, makumbusho, udalali, clearing, mazao shambani, kamari, viwanda vidogo."),
}
fams={f['key']:f for f in M.FAMILIES}
base_texts,keys,_=P.build_fact_texts()
for name,(key,text) in CAND.items():
    t=list(base_texts); i=keys.index(key); t[i]=text
    pe=e5.encode(['passage: '+x for x in t],batch_size=16,show_progress_bar=False,convert_to_numpy=True); pe=pe/(np.linalg.norm(pe,axis=1,keepdims=True)+1e-10)
    rs=[]
    for q in fams[key]['queries']:
        v=e5.encode(['query: '+q])[0]; v=v/np.linalg.norm(v); rs.append(M.rank_of(pe@v,i))
    print(name,len(text),'chars ranks',rs)
