# -*- coding: utf-8 -*-
"""R37 answer-key repair for the 400-question gate (founder, 2026-12-10): a SIDECAR, the frozen gate files are NOT edited. It pins the sha256 of eval/accuracy_gate/eval_questions_001.jsonl it was written against.
Settles eval_176 and eval_190 (stale golds: the locked fact, read directly from Cap.297 s.11, says a representative is designated above 20 employees and no officer need be hired) and the eval_027 / eval_035 contradiction on the VAT-withholding base
(the Finance Act 2025 s.124 / GN 352K reg 31B base is the CONSIDERATION: eval_035 is right, eval_027's arithmetic is wrong). Also records two golds found WEAKLY SUPPORTED while reading (eval_098, eval_095: the NSSF Act is silent on voluntary membership): flagged, NOT changed.
    python eval/controls/make_gate_key_sidecar_2026_12_10.py   ->   eval/results/gate_key_sidecar_2026_12_10.json"""
import hashlib
import io
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GATE = "eval/accuracy_gate/eval_questions_001.jsonl"
OUT = os.path.join(REPO, "eval", "results", "gate_key_sidecar_2026_12_10.json")

CORRECTIONS = {
    "eval_176": {
        "corrected": {"answer_type": "definition",
                      "correct_answer_sw": "Hakuna kiwango cha kuajiri afisa maalum wa usalama: mwajiri halazimiki kumwajiri afisa. Mwajiri mwenye wafanyakazi zaidi ya 20 anateua mwakilishi wa afya na usalama kutoka kwa wafanyakazi aliokuwa nao (ni kuteua, si kuajiri mtu mpya), kwa mujibu wa Sheria ya Afya na Usalama Mahali pa Kazi (OSHA). Idadi: angalau mwakilishi 1 kwa kila wafanyakazi 100 dukani au ofisini, na 1 kwa kila 50 kiwandani; kamati ya usalama inahitajika wawakilishi wakiwa 2 au zaidi. Thibitisha na OSHA (osha.go.tz).",
                      "correct_answer_en": "There is no employee count at which an employer must hire a dedicated safety officer. An employer with more than 20 employees must DESIGNATE a health and safety representative from its existing staff (designating, not hiring), under the Occupational Health and Safety Act (OSHA). Number: at least 1 representative per 100 employees in shops or offices and 1 per 50 in a factory; a safety committee is required once 2 or more representatives are designated. Confirm with OSHA (osha.go.tz)."},
        "why": "The old key says the threshold 'has not been confirmed from OSHA sources' (the 2026-06 hedge). Locked fact OSHA_safety_officer_threshold, CORRECTED 2026-09-01 from a direct read of Cap.297 s.11 and RESOLVED 2026-12-06 (the advisor's read of Act No.5 of 2003 ss.11 and 13; TanzLII current consolidation eng@2023-12-31, ss.11 and 17, copied by the founder; verified_as_at 2026-09-01), says: more than 20 employees -> designate a health-and-safety REPRESENTATIVE, not a hired officer; 1 per 100 (shops/offices), 1 per 50 or part (factories); a committee at 2+. Served row 87 says the same. The old key told the model to hedge on something the project had read from the statute.",
        "evidence": ["scripts/locked_facts.json OSHA_safety_officer_threshold (status CORRECTED 2026-09-01 / RESOLVED 2026-12-06)", "kaggle/rag_facts_text.json row 87", "CLAUDE.md Section 11 already named this gold as probably stale (osha_safety_officer sibling candidate)"],
        "caveat": "the inspector's power to compel designation below 20 (s.11(5)) was not re-read by the advisor (the locked fact says so); the corrected key does not rely on it"},
    "eval_190": {
        "corrected": {"answer_type": "definition",
                      "correct_answer_sw": "Hapana, kukosa 'afisa wa usalama' aliyeajiriwa si ukiukwaji wenyewe: sheria haimtaki mwajiri kumwajiri afisa maalum. Lakini kwa wafanyakazi 70 (zaidi ya 20), mwajiri lazima ateue wawakilishi wa afya na usalama kutoka kwa wafanyakazi wake: angalau 1 kwa kila 100 dukani au ofisini, au 1 kwa kila 50 (au sehemu ya 50) kiwandani; kamati ya usalama inahitajika wawakilishi wakiwa 2 au zaidi. Kutoteua wawakilishi kunaweza kuwa ukiukwaji. OSHA pia inahusu mahali pote pa kazi bila kujali idadi ya wafanyakazi. Thibitisha na OSHA (osha.go.tz).",
                      "correct_answer_en": "No: not having a hired 'safety officer' is not itself a violation, because the law does not require an employer to hire a dedicated officer. But with 70 employees (more than 20) the employer must designate health and safety representatives from its staff: at least 1 per 100 in a shop or office, or 1 per 50 (or part of 50) in a factory, and a safety committee once there are 2 or more. Failing to designate representatives can be a violation. OSHA covers every workplace regardless of headcount. Confirm with OSHA (osha.go.tz)."},
        "why": "Same defect as eval_176: the old key hedges on a threshold the statute states, and its premise (a safety OFFICER is the duty) is the misreading the locked fact's training_instruction forbids. Same evidence.",
        "evidence": ["scripts/locked_facts.json OSHA_safety_officer_threshold", "kaggle/rag_facts_text.json row 87"],
        "caveat": "'at least' follows the advisor's read of s.11(4); the penalty wording is deliberately soft ('can be')"},
    "eval_027": {
        "corrected": {"correct_answer_sw": "1) Toa invoice yenye VAT ya asilimia 18 - kwa mfano huduma ya TZS 1,000,000 + VAT TZS 180,000 = jumla TZS 1,180,000. 2) Mnunuzi anayehitimu anakata asilimia 6 ya thamani ya huduma isiyojumuisha VAT (6% ya TZS 1,000,000 = TZS 60,000) na kuipeleka TRA moja kwa moja. 3) Anakulipa iliyobaki: TZS 1,120,000 (thamani TZS 1,000,000 pamoja na asilimia 12 ya VAT, TZS 120,000). 4) Mnunuzi anakupa certificate ya VAT withholding ifikapo siku VAT inapostahili kulipwa. 5) Bado unaweza kudai VAT yako yote ya pembejeo kwenye return yako ya kawaida. Thibitisha hesabu na TRA.",
                      "correct_answer_en": "1) Issue an invoice with 18% VAT - e.g. service TZS 1,000,000 + VAT TZS 180,000 = total TZS 1,180,000. 2) The qualifying buyer withholds 6% of the value of the service excluding VAT (6% of TZS 1,000,000 = TZS 60,000) and remits it directly to TRA. 3) The buyer pays you the rest: TZS 1,120,000 (the TZS 1,000,000 value plus the 12% of VAT, TZS 120,000). 4) The buyer gives you a VAT withholding certificate by the day VAT becomes payable. 5) You can still claim all your input VAT on your normal return. Confirm the calculation with TRA."},
        "why": "Steps 2 and 3 of the old key use the VAT AMOUNT as the base (6% of TZS 180,000 = TZS 10,800; the supplier gets TZS 1,169,200). Locked fact vat_withholding_formula_correct (CONFIRMED) and VAT_withholding_base_disputed (RESOLVED 2026-07-25): the base is the CONSIDERATION (Finance Act 2025 s.124 amending VAT Act s.5(5); GN 352K of 30/6/2025 reg 31B): services 6% x consideration withheld, the supplier receives 12% x consideration. The fact's own worked example for services is TZS 3M -> withholding TZS 180,000, which is eval_035's key. Step 4 follows vat_withholding_certificate_timing and is unchanged.",
        "evidence": ["scripts/locked_facts.json vat_withholding_formula_correct", "scripts/locked_facts.json VAT_withholding_base_disputed", "https://www.tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2025.pdf (Finance Act 2025 s.124), as cited by the facts; not re-read by me in this pass"],
        "caveat": "the question says 'wizara ya serikali' and 'mnunuzi anayehitimu': the qualifying buyers are the Ministry of Finance, a government entity that retains its own revenue, or a person the Commissioner General appoints (eval_021's key). Whether an arbitrary ministry qualifies is not decided by this repair; the corrected key says 'mnunuzi anayehitimu' as the question does"},
}
ADJUDICATED_NOT_CHANGED = {
    "eval_035": "KEY CORRECT. TZS 180,000 = 6% x TZS 3,000,000 is the worked example of locked fact vat_withholding_formula_correct, to the shilling. The contradiction was entirely eval_027's.",
    "eval_098": "FLAGGED, NOT CHANGED (outside the three the founder named). The key says 'Ndiyo ... uanachama wa hiari' (practitioner-sourced). Locked fact nssf_coverage_scope (CONFIRMED, Cap.50 R.E.2023 Part III, read directly) says the Act APPLIES to the self-employed and 'does NOT say compulsory or voluntary'; its payload gate refuses the words 'ya lazima' / 'ya hiari'. So 'voluntary' is unsupported by the Act text and 'yes, they may join' is supported only as 'the Act applies to them'. The same precedent as eval_013 / eval_028 (re-keyed as the HEDGED answer, 2026-11-16). The 2026-12-10 stage-1 sidecar called this key 'supported'; it is supported in part. For the founder.",
    "eval_095": "FLAGGED, NOT CHANGED. Same dependency as eval_098: 'when a self-employed person joins NSSF voluntarily, what % do they pay' rests on voluntary membership the Act text does not state. The 20% (10+10) arithmetic itself is the locked total rate. For the founder with eval_098.",
}


def sha(path):
    return hashlib.sha256(io.open(path, "rb").read()).hexdigest()


def main():
    rows = {}
    for l in io.open(os.path.join(REPO, GATE), encoding="utf-8"):
        r = json.loads(l)
        if r["id"] in CORRECTIONS or r["id"] in ADJUDICATED_NOT_CHANGED:
            rows[r["id"]] = r
    doc = {"what": __doc__.split("\n")[0], "pins": {GATE + "_sha256": sha(os.path.join(REPO, GATE))}, "key_corrections": {}, "adjudicated_not_changed": ADJUDICATED_NOT_CHANGED,
           "rule": "A sidecar: the frozen gate file is untouched. A scorer or judge that wants the repaired keys loads this file through scripts/qwen17/gate_key_sidecar.py, which REFUSES when the pinned sha256 no longer matches the gate file. NOT yet wired into a stage-2 run: doing so changes what the 0.8189 live figure is compared against, which is the founder's call."}
    for rid, c in CORRECTIONS.items():
        r = rows[rid]
        doc["key_corrections"][rid] = {"question_sw": r["question_sw"], "was": {k: r.get(k) for k in ("answer_type", "correct_answer_sw", "correct_answer_en")}, "corrected": c["corrected"], "why": c["why"], "evidence": c["evidence"], "caveat": c["caveat"]}
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("wrote", OUT, sorted(doc["key_corrections"]))


if __name__ == "__main__":
    main()
