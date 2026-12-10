# -*- coding: utf-8 -*-
"""2026-12-10 EXTENSION of the 2026-12-08 dry run: the held package (238 rows, unchanged count) with THREE rows revised in place from the stage-2 index-gap read: `nssf_coverage_scope` (the self-employed, neither compulsory nor voluntary: the Act is silent),
`vat_withholding_certificate_timing` (the asker's words first, two separate deadlines) and `gn487a_nature` (the English key: value fragment replaced by a Swahili-first overview of the 15 activities). Adds one guard per phrasing (3 families x 3 phrasings),
then runs the 12_08 harness UNCHANGED (payload gates, every committed anchor, displacement over every committed guard), so this file cannot pass a package the regen would refuse.
    python eval/index_quality/dryrun_regen_2026_12_10.py   ->   eval/results/dryrun_regen_2026_12_10.json"""
import importlib.util
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NEW = [
    {"name": "GAP NSSF self-employed (gate eval_098)", "query": "query: Je, mfanyabiashara anayejitegemea (self-employed) anaweza kujiunga NSSF kwa hiari bila mwajiri?", "anchor": "Sheria haisemi kama ni lazima au kwa hiari", "from": "eval_098 question (the gate row)", "why_this_anchor": "the Act-silent sentence exists only in this row"},
    {"name": "GAP NSSF self-employed (second)", "query": "query: naweza kujiunga NSSF mwenyewe nikiwa nimejiajiri?", "anchor": "Sheria haisemi kama ni lazima au kwa hiari", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "GAP NSSF self-employed (third)", "query": "query: mtu aliyejiajiri anahusika na NSSF?", "anchor": "Sheria haisemi kama ni lazima au kwa hiari", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "GAP VAT certificate vs return day (gate eval_047)", "query": "query: Tofauti kati ya tarehe ya kufungua VAT return (siku ya 20) na tarehe ya certificate ya VAT withholding ni ipi?", "anchor": "tarehe mbili tofauti", "from": "eval_047 question (the gate row)", "why_this_anchor": "the two-deadlines sentence exists only in this row"},
    {"name": "GAP VAT certificate (second)", "query": "query: certificate ya VAT withholding inatolewa lini?", "anchor": "tarehe mbili tofauti", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "GAP VAT certificate (third, eval_042)", "query": "query: Je, certificate ya VAT withholding inatakiwa ifikishwe msambazaji ifikapo siku ya 20 ya mwezi unaofuata?", "anchor": "tarehe mbili tofauti", "from": "eval_042 question (the gate row)", "why_this_anchor": "same row"},
    {"name": "GAP GN 487A overview (gate eval_157)", "query": "query: GN 487A inasema nini hasa — inazuia nini kwa wageni?", "anchor": "shughuli 15 za biashara", "from": "eval_157 question (the gate row)", "why_this_anchor": "the 15-activities overview exists only in this row"},
    {"name": "GAP GN 487A overview (second)", "query": "query: GN 487A inahusu biashara zipi?", "anchor": "shughuli 15 za biashara", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "GAP GN 487A overview (third)", "query": "query: biashara 15 zilizokatazwa kwa wageni ni zipi?", "anchor": "shughuli 15 za biashara", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
]


def main():
    spec = importlib.util.spec_from_file_location("dryrun_regen_2026_12_08", os.path.join(REPO, "eval", "index_quality", "dryrun_regen_2026_12_08.py"))
    D = importlib.util.module_from_spec(spec)
    sys.modules["dryrun_regen_2026_12_08"] = D
    spec.loader.exec_module(D)
    D.OUT = os.path.join(REPO, "eval", "results", "dryrun_regen_2026_12_10.json")
    D.NEW_GUARDS = D.NEW_GUARDS + NEW
    return D.main()


if __name__ == "__main__":
    main()
