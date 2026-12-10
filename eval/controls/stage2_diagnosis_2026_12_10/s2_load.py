import json,collections
R='eval/results/runs/qwen17_final_vllm_awq_20261210T085357Z/'
L=json.load(open('eval/results/gate_production_0e11c3d.json',encoding='utf8'))
live={r['id']:r for r in L['rows']}; lj=L['judge_overlay']['per_id']
N=json.load(open(R+'eval_out_gpu1/gate400_vllm_awq.json',encoding='utf8'))['rows']
nj=json.load(open(R+'judge_gate400_vllm_awq.json',encoding='utf8'))['per_id']
def lv(i):
    r=live[i]
    if r['reliable']: return 'correct' if r['pass'] else 'wrong'
    v=lj.get(i,{}).get('verdict','undet'); return 'undet' if v.startswith('undet') else v
def nv(i):
    v=nj.get(i,{}).get('verdict','undet'); return 'undet' if v.startswith('undet') else v
def pth(i): return (N[i].get('path') or 'NONE')
