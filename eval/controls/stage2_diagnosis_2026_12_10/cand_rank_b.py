import importlib.util, json, sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'eval/index_quality')
import measure_gap_rows_2026_12_10 as M
from sentence_transformers import SentenceTransformer
spec=importlib.util.spec_from_file_location('p','scripts/precompute_rag_embeddings.py'); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
e5=SentenceTransformer(P.EMBED_MODEL,device='cpu')
CAND={
 'c5':('gn487a_nature',"GN 487A inasema nini hasa, inazuia nini kwa wageni (wasio raia)? Inakataza wageni kufanya shughuli 15 za biashara, si masuala ya uhamiaji: rejareja na jumla, pesa za simu, ukarabati wa simu, saluni, usafi, uchimbaji mdogo, posta, uongozaji watalii, redio na TV, makumbusho, udalali, clearing and forwarding, mazao shambani, kamari, viwanda vidogo. Baadhi zina vighairi."),
 'c6':('gn487a_nature',"GN 487A inasema nini, inazuia nini kwa wageni? Ni Amri ya marufuku ya biashara: wageni (wasio raia) hawaruhusiwi shughuli 15, si masuala ya uhamiaji. Mfano: rejareja na jumla, pesa za simu, ukarabati wa simu, saluni, usafi, uchimbaji mdogo, posta, uongozaji watalii, redio na TV, makumbusho, udalali, clearing and forwarding, mazao shambani, kamari, viwanda vidogo. Baadhi zina vighairi."),
 'a2':('nssf_coverage_scope',"NSSF inamhusu nani, pamoja na aliyejiajiri (mfanyabiashara anayejitegemea)? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri, wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mashirika ya kimataifa yanayofanya kazi Tanzania Bara; Waziri anaweza kutaja makundi mengine (Sheria ya NSSF). Kwa aliyejiajiri Sheria inasema inamhusu tu: haisemi kama ni lazima au kwa hiari; thibitisha na NSSF."),
 'a3':('nssf_coverage_scope',"NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mashirika ya kimataifa yanayofanya kazi Tanzania Bara; Waziri anaweza kutaja makundi mengine (Sheria ya NSSF). Je, aliyejiajiri anaweza kujiunga mwenyewe? Sheria haisemi kama ni lazima au kwa hiari: thibitisha na NSSF."),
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
