"""Offline e5 rank measurement (2026-12-06): served vs prospective index for row 62 / row 74 / PAYE penalty phrasings and 3 authored phrasings per batch-04 fact. Run from the repo root; writes eval/results/rank_measure_2026_12_06.json."""
# -*- coding: utf-8 -*-
import sys,json,os,glob,io
os.environ['HF_HUB_OFFLINE']='1'
sys.path.insert(0,'scripts'); sys.stdout.reconfigure(encoding='utf-8')
import numpy as np, precompute_rag_embeddings as P
T,K,_=P.build_fact_texts()
S=json.load(open('kaggle/rag_facts_text.json',encoding='utf-8'))
from sentence_transformers import SentenceTransformer
m=SentenceTransformer(P.EMBED_MODEL)
def emb(texts):
    e=m.encode([f"passage: {x}" for x in texts],batch_size=16,convert_to_numpy=True,show_progress_bar=False); return e/np.linalg.norm(e,axis=1,keepdims=True)
EP,ES=emb(T),emb(S)
def rank(E,q,row):
    qq=m.encode([f"query: {q}"],convert_to_numpy=True)[0]; qq/=np.linalg.norm(qq)
    return list(np.argsort(E@qq)[::-1]).index(row)+1
out={'named':{}, 'batch04':{}}
named={
 'vat_late_registration_penalty':["Nisipojisajili VAT kwa wakati, faini ni shilingi ngapi?","Adhabu ya kutosajili VAT ni ipi?","Nilichelewa kujisajili VAT ingawa nilipaswa, nitatozwa faini ya kiasi gani?"],
 'GN605A_rate_range':["kima cha chini cha mshahara kiko chini kabisa ni kiasi gani?","mshahara wa chini kabisa Tanzania ni shilingi ngapi","kima cha chini cha mshahara kinaanzia wapi hadi wapi"],
 'paye_penalty_rate':["Nikichelewa kulipa PAYE kuna adhabu gani?","adhabu ya kuchelewa kulipa PAYE ni shilingi ngapi","currency point ni shilingi ngapi kwenye adhabu ya PAYE"],
}
for k,qs in named.items():
    r=K.index(k); out['named'][k]={'row':r,'served':[rank(ES,q,r) for q in qs],'prospective':[rank(EP,q,r) for q in qs],'qs':qs}
b4=['paye_remittance_deadline','paye_base_employment_income','sdl_base_includes_allowances','sdl_deemed_month_of_payment','tin_apply_deadline','record_keeping_period','vat_refund_deadline','wcf_new_employer_registration','wcf_accident_reporting_deadline','wcf_contribution_base','severance_pay_income_tax']
AQ={}
for f in sorted(glob.glob('docs/qwen17_authored_questions/batch_01*.json')):
    d=json.load(io.open(f,encoding='utf-8'))
    for k,v in d.items():
        if not k.startswith('_'): AQ.setdefault(k,[]).extend(v)

B4Q={
'paye_remittance_deadline':["PAYE nilipe lini TRA?","mwisho wa kulipa PAYE kila mwezi ni tarehe ngapi","nimekata PAYE ya wafanyakazi, napeleka TRA lini"],
'paye_base_employment_income':["posho zinaingia kwenye PAYE?","PAYE inakatwa kwenye mshahara tu au na bonasi","bonasi inakatwa PAYE?"],
'sdl_base_includes_allowances':["SDL inahesabiwa kwenye posho pia?","msingi wa kuhesabu SDL ni upi","bonasi inaingia kwenye SDL?"],
'sdl_deemed_month_of_payment':["SDL ya Januari ni ya mshahara wa Desemba?","nimelipa mshahara wa mwezi uliopita Januari, SDL ni ya mwezi gani","SDL inahesabiwa kwa mwezi gani wa malipo"],
'tin_apply_deadline':["nipate TIN lini baada ya kuanza biashara?","TIN naomba ndani ya siku ngapi","nimeajiriwa nahitaji TIN?"],
'record_keeping_period':["nihifadhi risiti na rekodi za biashara miaka mingapi?","TRA wanataka rekodi za miaka mingapi","vitabu vya hesabu nivihifadhi kwa muda gani"],
'vat_refund_deadline':["nikidai refund ya VAT nina muda gani?","naweza kuomba kurejeshewa VAT ya mwaka juzi?","TRA inatoa uamuzi wa refund ya VAT baada ya siku ngapi"],
'wcf_new_employer_registration':["nimeajiri mtu wa kwanza, nijisajili WCF lini?","usajili wa WCF ni ndani ya siku ngapi","fomu ya kusajili mwajiri WCF ni ipi"],
'wcf_accident_reporting_deadline':["mfanyakazi ameumia kazini, nipeleke taarifa WCF ndani ya siku ngapi?","ajali kazini nimjulishe nani na lini","taarifa ya ajali WCF siku ngapi"],
'wcf_contribution_base':["WCF inalipiwa kwenye mshahara wa msingi tu?","posho zinaingia kwenye WCF?","WCF ni asilimia ngapi ya nini"],
'severance_pay_income_tax':["malipo ya kuachishwa kazi yanakatwa kodi?","severance pay inakatwa PAYE?","nikipewa kiinua mgongo nakatwa kodi gani"],
}
for k in b4+['paye_penalty_rate','GN605A_rate_range']:
    r=K.index(k); qs=B4Q.get(k) or [x['q'] for x in AQ.get(k,[])]
    rk=[rank(EP,q,r) for q in qs]
    out['batch04'][k]={'row':r,'n':len(qs),'ranks':rk,'top3':sum(1 for x in rk if x<=3),'worst':max(rk) if rk else None}
json.dump(out,open('eval/results/rank_measure_2026_12_06.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for k,v in out['named'].items(): print(k,v['row'],'served',v['served'],'prospective',v['prospective'])
for k,v in out['batch04'].items(): print(f"{k:42s} row {v['row']:3d} n={v['n']:2d} top3={v['top3']:2d}/{v['n']} worst={v['worst']}")
