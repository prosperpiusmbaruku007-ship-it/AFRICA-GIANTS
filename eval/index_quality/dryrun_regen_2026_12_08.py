# -*- coding: utf-8 -*-
"""2026-12-08 EXTENSION (item 8, founder): adds guards for the two EFD rows (57, 58; leftover-group sentence restored) and the maternity row (151 now; 153 before the two unsourced BRELA bare strings were dropped), and reports the
rank of each. The package is 238 rows. LOCAL DRY-RUN of the HELD R15 regen package as refreshed on 2026-12-07, 224 -> 240 rows: the four in-place revisions of 2026-12-06b (rows 1, 74, 207, 214), the Zanzibar row (224), EIGHT scope-fact rows (225-232), the renamed company_name_maintenance_fee (97), the presumptive renames (169, 170) and royalties_wht_rate (25: a LIVE WRONG ANSWER, first to ship). A DATED COPY of dryrun_regen_2026_12_06b.py: its guard table is read from kaggle/regenerate_rag_e5.py so the two cannot disagree, the payload gates (scripts/rag_payload_gates.py) are EXECUTED, never re-implemented, and the weights load OFFLINE.

    python eval/index_quality/dryrun_regen_2026_12_08.py   ->   eval/results/dryrun_regen_2026_12_08.json
"""
import importlib.util
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "eval", "results", "dryrun_regen_2026_12_08.json")


def parse_committed_guards(src):
    """[(name, query, [keywords])] for every critical query in the regen script, with the keyword list read by `ast.literal_eval`, i.e. EXACTLY the Python list the regen iterates (any keyword in the top 3 passes).

    ⛔ THE FIRST FIVE DRY RUNS GOT THIS WRONG, which is the whole reason this is a function with a test. They split the list text on "','" (no space), so a list written `['kuoa', 'kuolewa']` (a space after the comma) became ONE keyword, "kuoa', 'kuolewa", that no row can contain. Exactly the four multi-keyword guards (phone repair, GN487A marriage, BRELA striking-off, OSHA/WCF small-count) were reported as 'pre-existing failures that fail on the deployed index too'; on Kaggle all four PASS (2026-11-23 run: 91 guards, 0 failing). The harness was wrong about the index, not the index about itself.
    """
    import ast as _ast
    import re as _re
    out = []
    for name, query, kws in _re.findall(r"\(\s*'([^']+)'\s*,\s*'(query: [^']+)'\s*,\s*\[([^\]]*)\]\s*\)", src):
        out.append((name, query, list(_ast.literal_eval("[" + kws + "]")) if kws.strip() else []))
    return out


def _load_module(relpath, name):
    path = os.path.join(REPO, *relpath.split("/"))
    assert os.path.exists(path), (
        f"{relpath} is missing. A dry run that cannot load it must ABORT, not continue with one "
        f"fewer check -- that is the whole shape of the defect this file is being fixed for.")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_precompute():
    return _load_module("scripts/precompute_rag_embeddings.py", "precompute_rag_embeddings")


# The two NEW guards this package adds, with the fixture each question comes from.
NEW_GUARDS = [
    # ---- 2026-12-08 (item 8): the EFD rows (leftover-group manual receipt restored) and the maternity row ----
    {"name": "EFD: threshold row, non-VAT 15M", "query": "query: mauzo yangu ya mwaka ni milioni 15 na sijasajili VAT, nahitaji mashine ya EFD?", "anchor": "Je, kila biashara inahitaji mashine ya risiti (EFD)?", "from": "AUTHORED natural phrasing", "why_this_anchor": "MEASURED 2026-12-08: this phrasing is answered at rank 1 by the SIBLING row 58 (which states the same 11M rule); row 57 itself ranks 4 here and 1 for the threshold phrasing below. The anchor names the row that answers it."},
    {"name": "EFD: threshold row (second phrasing)", "query": "query: EFD inaanza kunihusu mauzo yakifika kiasi gani kwa mwaka?", "anchor": "Kizingiti cha kuanza kutumia mashine ya EFD", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "EFD: not every business", "query": "query: Je, kila biashara inahitaji mashine ya EFD?", "anchor": "Je, kila biashara inahitaji mashine ya risiti (EFD)?", "from": "AUTHORED natural phrasing", "why_this_anchor": "row 58 opens with the question it answers"},
    {"name": "EFD: not every business (second phrasing)", "query": "query: biashara gani hazihitaji EFD?", "anchor": "Je, kila biashara inahitaji mashine ya risiti (EFD)?", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "Maternity: months of contributions", "query": "query: nahitaji kuchangia NSSF miezi mingapi ili nipate mafao ya uzazi?", "anchor": "ndani ya miezi 36 kabla ya tarehe ya kujifungua", "from": "AUTHORED natural phrasing", "why_this_anchor": "the maternity row's 36-and-12 clause exists only there"},
    {"name": "Maternity (second phrasing)", "query": "query: mafao ya uzazi NSSF yanahitaji michango ya miezi mingapi?", "anchor": "ndani ya miezi 36 kabla ya tarehe ya kujifungua", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},

    {"name": "GN 605A lowest rate is TZS 80,000 (not 175,000)", "query": "query: kima cha chini cha mshahara kiko chini kabisa ni kiasi gani?", "anchor": "cha chini kabisa ni TZS 80,000",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "the lowest-rate clause exists only in the rewritten row 74 (the old English row called 175,000 the floor); served ranks were 101/80/93"},
    {"name": "GN 605A lowest rate, second phrasing", "query": "query: mshahara wa chini kabisa Tanzania ni shilingi ngapi", "anchor": "cha chini kabisa ni TZS 80,000",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "same clause, a different phrasing"},
    {"name": "PAYE late payment: shilling values", "query": "query: Nikichelewa kulipa PAYE kuna adhabu gani?", "anchor": "kwa kampuni (currency points 15)",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "the shilling-valued corporate figure exists only in the revised PAYE row"},
    {"name": "Late return penalty: shilling values", "query": "query: Adhabu ya kuchelewa kuwasilisha return ya VAT ni nini?", "anchor": "au TZS 100,000 (mtu binafsi)",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "the shilling-valued corporate figure exists only in the revised late-return row"},
    {"name": "PAYE Zanzibar is the same as the Mainland", "query": "query: PAYE ya Zanzibar ni sawa na ya Tanzania Bara?", "anchor": "mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "the NEW row (224 -> 225): the only row that says PAYE is the same for Zanzibar"},
    {"name": "Zanzibar income tax (second phrasing)", "query": "query: kodi ya mapato ya mfanyakazi wa Unguja inakatwa vipi?", "anchor": "mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "same row, a different phrasing"},
    {"name": "Severance: kiinua mgongo", "query": "query: nikipewa kiinua mgongo nakatwa kodi gani", "anchor": "Severance au kiinua mgongo",
     "from": "AUTHORED natural phrasing", "why_this_anchor": "the colloquial word now leads the row; it ranked 7 before"},
    # ---- 2026-12-07: the eight scope rows, royalties (a live wrong answer), the renamed maintenance fee. Two natural phrasings each; the anchor is a clause that exists only in that row. ----
    {"name": "VAT: unprocessed produce exempt", "query": "query: mboga na matunda zinatozwa VAT?", "anchor": "ambazo hazijasindikwa", "from": "AUTHORED natural phrasing", "why_this_anchor": "the produce list exists only in the new row"},
    {"name": "VAT: farm produce (second phrasing)", "query": "query: mazao ya kilimo yana VAT au yamesamehewa?", "anchor": "ambazo hazijasindikwa", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "VAT: exports zero-rated", "query": "query: mauzo ya nje yana VAT kiasi gani?", "anchor": "nje ya Jamhuri ya Muungano", "from": "AUTHORED natural phrasing", "why_this_anchor": "the export definition exists only in the new row"},
    {"name": "VAT: exports (second phrasing)", "query": "query: bidhaa ninazouza nje ya nchi zina VAT?", "anchor": "nje ya Jamhuri ya Muungano", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "VAT: school fees", "query": "query: ada za shule zinatozwa VAT?", "anchor": "iliyoidhinishwa na Waziri wa elimu", "from": "AUTHORED natural phrasing", "why_this_anchor": "the educational services row"},
    {"name": "VAT: university fees (second phrasing)", "query": "query: chuo kikuu kinatoza VAT kwenye ada?", "anchor": "iliyoidhinishwa na Waziri wa elimu", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "VAT: residential rent", "query": "query: kodi ya nyumba ya kupangisha ina VAT?", "anchor": "upangishaji wa nyumba ya kuishi", "from": "AUTHORED natural phrasing", "why_this_anchor": "the residential property row"},
    {"name": "VAT: selling a plot", "query": "query: kuuza kiwanja kuna VAT?", "anchor": "upangishaji wa nyumba ya kuishi", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "VAT: insurance", "query": "query: bima inatozwa VAT?", "anchor": "bima mtawanyo", "from": "AUTHORED natural phrasing", "why_this_anchor": "the insurance kinds row"},
    {"name": "VAT: life insurance (second phrasing)", "query": "query: bima ya maisha ina VAT?", "anchor": "bima mtawanyo", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "VAT: school books", "query": "query: vitabu vya shule vina VAT?", "anchor": "ensaiklopidia", "from": "AUTHORED natural phrasing", "why_this_anchor": "the education materials row"},
    {"name": "VAT: newspapers (second phrasing)", "query": "query: magazeti yanatozwa VAT?", "anchor": "ensaiklopidia", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "NSSF: who is covered", "query": "query: NSSF inamhusu nani?", "anchor": "Sheria inahusu Tanzania Bara", "from": "AUTHORED natural phrasing", "why_this_anchor": "the coverage row"},
    {"name": "NSSF: self-employed (second phrasing)", "query": "query: mtu aliyejiajiri anahusika na NSSF?", "anchor": "Sheria inahusu Tanzania Bara", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "TIN: who must apply", "query": "query: nani anatakiwa kuomba TIN?", "anchor": "Mtu yeyote anayeanza ajira", "from": "AUTHORED natural phrasing", "why_this_anchor": "the TIN scope row"},
    {"name": "TIN: a foreigner (second phrasing)", "query": "query: mgeni anayeanza biashara anaomba TIN?", "anchor": "Mtu yeyote anayeanza ajira", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": "Royalties: rate", "query": "query: mirabaha inakatwa kodi ya zuio asilimia ngapi?", "anchor": "haina kiwango tofauti tangu 1 Julai 2026", "from": "AUTHORED natural phrasing", "why_this_anchor": "the revised royalties row (a live wrong answer until it ships)"},
    {"name": "Royalties: sports club", "query": "query: mirabaha ya klabu ya michezo ni asilimia ngapi?", "anchor": "haina kiwango tofauti tangu 1 Julai 2026", "from": "AUTHORED natural phrasing", "why_this_anchor": "the sports-club question the deleted limb used to answer"},
    {"name": "BRELA: company name maintenance fee", "query": "query: ada ya kutunza jina la kampuni BRELA ni shilingi ngapi?", "anchor": "ada ya kutunza jina la kampuni", "from": "AUTHORED natural phrasing", "why_this_anchor": "the renamed maintenance-fee row"},
    {"name": "BRELA: keeping the company name (second phrasing)", "query": "query: nalipa kiasi gani BRELA ili jina la kampuni yangu libaki?", "anchor": "ada ya kutunza jina la kampuni", "from": "AUTHORED natural phrasing", "why_this_anchor": "same row"},
    {"name": 'ELRA scope', "query": 'query: ELRA inamhusu nani?', "anchor": 'Zimamoto na Uokoaji', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'ELRA scope (police)', "query": 'query: sheria ya kazi inawahusu polisi na wanajeshi?', "anchor": 'Zimamoto na Uokoaji', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Night work pay', "query": 'query: kazi ya usiku inalipwa kiasi gani?', "anchor": 'baada ya saa 20:00', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Night work (second)', "query": 'query: mfanyakazi akifanya kazi usiku nimlipe ziada gani?', "anchor": 'baada ya saa 20:00', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Sick leave', "query": 'query: likizo ya ugonjwa ni siku ngapi?', "anchor": 'siku 126', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Sick leave (second)', "query": 'query: mfanyakazi akiugua analipwa mshahara kwa siku ngapi?', "anchor": 'siku 126', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Bereavement leave', "query": 'query: msiba wa mzazi mfanyakazi apewe siku ngapi?', "anchor": 'kaka au dada', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Bereavement (second)', "query": 'query: mtoto wa mfanyakazi akifariki likizo ya msiba ni siku ngapi?', "anchor": 'kaka au dada', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Unpaid leave', "query": 'query: likizo bila malipo ni siku ngapi?', "anchor": 'makubaliano ya pande mbili', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Unpaid leave (second)', "query": 'query: naweza kupewa likizo bila malipo na mwajiri?', "anchor": 'makubaliano ya pande mbili', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Six months paid leave', "query": 'query: mfanyakazi mpya wa miezi 3 ana likizo ya mwaka yenye malipo?', "anchor": 'mfanyakazi wa msimu', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Six months (second)', "query": 'query: likizo yenye malipo naipata baada ya kufanya kazi muda gani?', "anchor": 'mfanyakazi wa msimu', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Unfair termination six months', "query": 'query: nimefanya kazi miezi 4 nikiachishwa naweza kushtaki?', "anchor": 'Ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
    {"name": 'Unfair termination (second)', "query": 'query: ulinzi wa kuachishwa kazi isivyo haki unaanza lini?', "anchor": 'Ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu', "from": "AUTHORED natural phrasing", "why_this_anchor": "the ELRA row of 2026-12-07 (TanzLII 14 March 2025)"},
]


def main():
    precompute = _load_precompute()
    assert precompute.EMBED_MODEL == "intfloat/multilingual-e5-base", \
        f"unexpected embedder: {precompute.EMBED_MODEL}"

    # Build the prospective index text exactly as the regen does: the concise overrides where
    # present, the derived `key: value` fallback otherwise.
    # THE PRODUCTION BUILDER, called exactly as regenerate_rag_e5.py calls it -- never a
    # hand-rolled reconstruction (R24: build the context with the production call). Its contract
    # is (texts, keys, dropped); a 2-tuple unpack silently reorders them, which is what the
    # first run of this file did.
    texts, keys, dropped = precompute.build_fact_texts()
    assert texts and keys and len(texts) == len(keys), (
        f"builder returned {len(texts)} texts for {len(keys)} keys -- shape changed")
    # ── THE REGEN'S OWN PAYLOAD GATES, EXECUTED — NOT RE-IMPLEMENTED ────────────────────
    #
    # ⛔ THIS BLOCK USED TO BE FIVE HAND-WRITTEN ASSERTIONS ABOUT TWO ROWS, AND THAT IS WHY THIS
    # FILE SAID `SAFE TO RUN` ON A PACKAGE THE KAGGLE REGEN THEN REFUSED.
    #
    # On 2026-10-06 it reported 0 displacement across 40 committed guards, both new guards hit,
    # 184 -> 184 rows. The real run aborted on the same commit:
    #
    #     [FATAL] brela_foreign_late_filing_penalty ASSERTS the superseded value ['USD 25']
    #
    # Twelve facts were amended; the old block checked `brela_filing_fees` and
    # `company_registration_ladder` -- the two rows whoever wrote it remembered changing. R33 in
    # the validator layer: a check authored by the author of the change, scoped to the change the
    # author had in mind. The comment above it even said the right thing ("the regen has its own
    # payload gates, but a dry run that measures only RANKS can report SAFE TO RUN...") and then
    # answered it by re-deriving a subset.
    #
    # Sharper still: THIS FILE ALREADY KNEW NOT TO RE-DERIVE THE REGEN'S TABLES. It parses
    # ACCEPTED_AMBIGUOUS and the committed critical queries straight out of regenerate_rag_e5.py,
    # precisely so the two cannot disagree (see the two parsers below). That discipline was
    # applied to two tables and skipped for the third.
    #
    # The gates now live in scripts/rag_payload_gates.py and both runs import them, so this file
    # cannot pass a package the real run would reject. The count is asserted for the same reason
    # the regen asserts it: a gate list that silently shrinks is R20's check-that-cannot-fail.
    _gates = _load_module("scripts/rag_payload_gates.py", "rag_payload_gates")
    n_gates = _gates.run_payload_gates(keys, texts)
    assert n_gates >= 43, (
        f"only {n_gates} payload gate(s) ran; the regen enforces sixteen. A dry run with fewer "
        f"gates than the run it models is the defect this block was rewritten to close.")
    print(f"payload gates executed from scripts/rag_payload_gates.py: {n_gates}")
    if dropped:
        print(f"builder dropped {len(dropped)} key(s): {sorted(dropped)[:8]}")
    print(f"prospective index: {len(texts)} rows")

    # --- A. anchor uniqueness, including the committed guards -------------------------------
    deployed = json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"),
                              encoding="utf-8"))
    anchor_rows = []
    for g in NEW_GUARDS:
        hits = [i for i, t in enumerate(texts) if g["anchor"].lower() in t.lower()]
        anchor_rows.append({"guard": g["name"], "anchor": g["anchor"], "matches": len(hits),
                            "rows": hits})
    ambiguous = [a for a in anchor_rows if a["matches"] != 1]
    assert not ambiguous, (
        f"a new guard's anchor does not resolve to exactly one fact: {ambiguous}. A dead anchor "
        f"never fires; an ambiguous one can pass on a fact it does not mean.")

    # ⛔⛔ EVERY COMMITTED ANCHOR, NOT JUST THE NEW ONES. THIS IS WHY THE 2026-10-05 KAGGLE RUN
    # FAILED AND WASTED A CYCLE.
    #
    # The first version of this harness checked only the two anchors this package ADDS. The
    # regen then blocked on an anchor this package did not touch: 'asilimia 10', the NSSF
    # employer guard's, which became ambiguous because the NEW rent_wht_rate row also states a
    # 10% rate. Everything substantive passed -- 184 facts, 0 self-retrieval failures, all 36
    # critical queries, rank gate 39/17/6 -- and nothing uploaded.
    #
    # THE PROPERTY THE HARNESS MISSED: inserting a row perturbs its neighbours' ANCHORS as well
    # as their RANKS. The displacement arm below already covers ranks; nothing covered anchors.
    # A new correct fact can therefore invalidate an OLD guard with no edit to any guard at all
    # -- which is the nat_23 45->46 lesson in the guard layer, and is exactly the shape where a
    # per-change check that only looks at the change itself is blind by construction.
    #
    # ACCEPTED_AMBIGUOUS is read FROM the regen rather than re-listed here, so the two cannot
    # drift. (My first local attempt at this check re-derived the set with a regex that silently
    # missed it across the intervening comment lines, and reported the OSHA/WCF guard as a
    # second real ambiguity -- a bad specimen in the instrument, where the Kaggle log had been
    # right all along. Parsed by name below, and asserted non-empty so a parse failure cannot
    # masquerade as "no exceptions".)
    import re as _re2
    _src = open(os.path.join(REPO, "kaggle", "regenerate_rag_e5.py"), encoding="utf-8").read()
    _blk = _re2.search(r"ACCEPTED_AMBIGUOUS\s*=\s*\{(.*?)\n\}", _src, _re2.S)
    assert _blk, "could not locate ACCEPTED_AMBIGUOUS in the regen -- refusing to guess it empty"
    accepted = set(_re2.findall(r"^\s*'([^']+)',", _blk.group(1), _re2.M))
    assert accepted, ("parsed ACCEPTED_AMBIGUOUS as EMPTY. It is not empty in the regen, so this "
                      "is a parse failure, and an empty exception set would report every "
                      "adjudicated-benign guard as a fresh defect.")

    all_anchor_faults = []
    for name, query, anchors in _re2.findall(
            r"\(\s*'([^']+)'\s*,\s*'(query: [^']+)'\s*,\s*\[([^\]]*)\]\s*\)", _src):
        for a in _re2.findall(r"'([^']*)'", anchors):
            hits = [(i, keys[i]) for i, t in enumerate(texts) if a.lower() in t.lower()]
            if len(hits) == 1:
                continue
            all_anchor_faults.append({
                "guard": name, "anchor": a,
                "kind": "DEAD" if not hits else "AMBIGUOUS",
                "matches": [{"row": i, "key": k} for i, k in hits][:6],
                "accepted_benign": name in accepted})
    blocking_anchor_faults = [f for f in all_anchor_faults if not f["accepted_benign"]]

    # --- embed -------------------------------------------------------------------------------
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(precompute.EMBED_MODEL)
    emb = model.encode([f"passage: {t}" for t in texts], batch_size=16,
                       show_progress_bar=False, convert_to_numpy=True)
    emb = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)

    def top(query, n=3):
        q = model.encode([query], convert_to_numpy=True)[0]
        q = q / (np.linalg.norm(q) + 1e-10)
        s = emb @ q
        idx = np.argsort(s)[-n:][::-1]
        return [(int(i), float(s[i])) for i in idx]

    # --- B. the two new guards reach their row ----------------------------------------------
    new_results = []
    for g in NEW_GUARDS:
        t3 = top(g["query"])
        hit = any(g["anchor"].lower() in texts[i].lower() for i, _ in t3)
        # full rank, so a near-miss is diagnosable rather than a bare red X
        q = model.encode([g["query"]], convert_to_numpy=True)[0]
        q = q / (np.linalg.norm(q) + 1e-10)
        order = np.argsort(emb @ q)[::-1]
        rank = next((r for r, i in enumerate(order, 1)
                     if g["anchor"].lower() in texts[i].lower()), None)
        new_results.append({**{k: g[k] for k in ("name", "anchor", "from", "why_this_anchor")},
                            "in_top3": bool(hit), "rank": rank,
                            "top3": [texts[i][:110] for i, _ in t3]})
        print(f"  [{'PASS' if hit else 'FAIL'}] {g['name']}  rank={rank}")

    # --- C. DISPLACEMENT: no committed guard may regress ------------------------------------
    # Parsed out of the regen script's own critical_queries list so this cannot drift from it.
    src = open(os.path.join(REPO, "kaggle", "regenerate_rag_e5.py"), encoding="utf-8").read()
    committed = parse_committed_guards(src)
    assert len(committed) >= 101, f"parsed {len(committed)} committed critical queries; the regen runs at least 101"
    # ⛔ A BASELINE ARM IS MANDATORY HERE, NOT A REFINEMENT (R24, and this file's own precedent).
    # The first run of this script reported 4 "displacement regressions" and a DO-NOT-RUN
    # verdict. A guard failing on the PROSPECTIVE index is only displacement if it PASSES on the
    # DEPLOYED one. regenerate_rag_e5.py already records exactly this trap: nat_37/nat_38 were
    # found to "ALREADY FAIL against the currently deployed index -- confirmed independent of
    # any change in this cycle by testing them against kaggle/rag_facts_text.json as-is, before
    # any of this session's edits", and wiring guards for already-failing rows would only have
    # blocked that cycle's real wins. Without this arm the package would have been abandoned on
    # four failures it did not cause.
    base_emb = model.encode([f"passage: {t}" for t in deployed], batch_size=16,
                            show_progress_bar=False, convert_to_numpy=True)
    base_emb = base_emb / (np.linalg.norm(base_emb, axis=1, keepdims=True) + 1e-10)

    def base_top(query, n=3):
        q = model.encode([query], convert_to_numpy=True)[0]
        q = q / (np.linalg.norm(q) + 1e-10)
        s = base_emb @ q
        return [(int(i), float(s[i])) for i in np.argsort(s)[-n:][::-1]]

    print(f"\ndisplacement check over {len(committed)} committed guards "
          f"(prospective vs DEPLOYED baseline):")
    regressions, preexisting = [], []
    for name, query, want in committed:
        if not want:
            continue
        t3 = top(query)
        hit = any(any(a.lower() in texts[i].lower() for a in want) for i, _ in t3)
        if hit:
            print(f"  [ok] {name[:62]}")
            continue
        b3 = base_top(query)
        base_hit = any(any(a.lower() in deployed[i].lower() for a in want) for i, _ in b3)
        rec = {"guard": name, "anchors": want,
               "prospective_top3": [texts[i][:100] for i, _ in t3],
               "deployed_top3": [deployed[i][:100] for i, _ in b3],
               "passes_on_deployed_index": base_hit}
        if base_hit:
            regressions.append(rec)            # genuine displacement caused by this package
            print(f"  [REGRESSED] {name[:52]}  <- passes on deployed, fails here")
        else:
            preexisting.append(rec)            # already broken; not this package's doing
            print(f"  [pre-existing fail] {name[:46]}  <- fails on deployed index too")

    # --- D. the two CHANGED rows still self-retrieve ----------------------------------------
    # No row is ADDED in this package, so "the new row self-retrieves" has no referent here. The
    # analogous risk for a CHANGED row is that the edit pushed it off its own text -- which is
    # what happened to electrical_test_fee_reduction (a before/after fee pair at 0.925 cosine, so
    # neither could be retrieved as itself). The ladder grew by four bands, which is the kind of
    # edit that can do it.
    self_checks = []
    for _k in ("efd_threshold_tzs_11m", "efd_not_every_business", "minimum_monthly_contributions_maternity_benefit", "GN605A_rate_range", "paye_penalty_rate", "late_return_penalty", "severance_pay_income_tax", "zanzibar_individual_income_tax_same_bands", "royalties_wht_rate", "company_name_maintenance_fee", "presumptive_tax_bands", "presumptive_tax_ceiling", "vat_exempt_unprocessed_agricultural_produce", "vat_exports_zero_rated", "vat_education_services_exempt", "vat_residential_property_exempt", "vat_insurance_exempt_kinds", "vat_exempt_education_materials", "nssf_coverage_scope", "tin_apply_duty_scope", "elra_application_scope", "elra_night_work", "elra_sick_leave", "elra_other_paid_leave", "elra_unpaid_leave", "elra_paid_leave_six_months", "elra_unfair_termination_six_months"):
        i = keys.index(_k)
        hit = i in [j for j, _ in top(f"query: {texts[i]}")]
        self_checks.append({"key": _k, "row": i, "self_retrieves": bool(hit)})
        print(f"  [{'ok' if hit else 'FAIL'}] self-retrieval: {_k} (row {i})")
    self_ok = all(c["self_retrieves"] for c in self_checks)


    # --- 2026-12-08: where do rows 57/58 rank for the LEFTOVER-GROUP question (both rows now carry the manual-receipt sentence, so either may answer it) ---
    leftover = []
    for q in ("query: sina VAT, duka langu si la sekta iliyoorodheshwa na mauzo ni chini ya milioni 11, natoa risiti gani?",
              "query: mauzo yangu ni chini ya milioni 11 na sina VAT, ninahitaji mashine ya EFD au risiti ya mkono?"):
        qe = model.encode([q], convert_to_numpy=True)[0]
        qe = qe / (np.linalg.norm(qe) + 1e-10)
        order = list(np.argsort(emb @ qe)[::-1])
        leftover.append({"query": q, "rank_row_57": order.index(keys.index("efd_threshold_tzs_11m")) + 1, "rank_row_58": order.index(keys.index("efd_not_every_business")) + 1,
                         "best_of_the_two": min(order.index(keys.index("efd_threshold_tzs_11m")), order.index(keys.index("efd_not_every_business"))) + 1})
        print("  leftover-group ranks:", leftover[-1])

    out = {
        "_what": "Local offline dry-run of the HELD R15 regen package refreshed 2026-12-07 (224 -> 233): in-place revisions, the Zanzibar row, eight scope-fact rows, two renames and the royalties correction, before Kaggle.",
        "_model": precompute.EMBED_MODEL,
        "_offline": "HF_HUB_OFFLINE=1; weights already cached locally. The regen header's "
                    "'weights do not download locally' is true of DOWNLOADING, not of loading.",
        "prospective_row_count": len(texts),
        "deployed_row_count": len(deployed),
        "⚠️_rag_fact_count_must_be_bumped": {
            "from": len(deployed), "to": len(texts),
            "where": "kaggle/chike_config.json rag_fact_count",
            "⛔_WHEN": "IN THE SAME COMMIT AS THE FETCHED .npy/.json ARTIFACTS, NEVER BEFORE. "
                      "modal_app.py asserts this count against the loaded index and REFUSES TO "
                      "SERVE on a mismatch (verified live 2026-08-24: HTTP 500). The config is "
                      "fetched from GitHub at runtime, so bumping it while production still "
                      "holds the old index takes production DOWN.",
        },
        "anchor_uniqueness_new_guards": anchor_rows,
        "anchor_faults_ALL_committed_guards": all_anchor_faults,
        "anchor_faults_blocking": blocking_anchor_faults,
        "new_guards": new_results,
        "displacement_regressions_caused_by_this_package": regressions,
        "pre_existing_failures_not_caused_by_this_package": preexisting,
        "changed_rows_self_retrieve": self_checks,
        "efd_leftover_group_ranks": leftover,
        "verdict": ("SAFE TO RUN"
                    if not regressions and not blocking_anchor_faults
                    and all(r["in_top3"] for r in new_results) and self_ok
                    else "DO NOT RUN -- see regressions / anchor faults / failed guards"),
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)

    print(f"\nrows {len(deployed)} -> {len(texts)}  (rag_fact_count must follow, WITH the "
          f"artifacts)")
    print(f"changed rows self-retrieve: {self_ok}")
    print(f"anchor faults across ALL {len(all_anchor_faults) and 'committed' or 'committed'} "
          f"guards: {len(all_anchor_faults)} ({len(blocking_anchor_faults)} blocking, "
          f"{len(all_anchor_faults)-len(blocking_anchor_faults)} adjudicated-benign)")
    for f in blocking_anchor_faults:
        print(f"   [{f['kind']}] {f['guard']}: {f['anchor']!r} -> {f['matches']}")
    print(f"displacement regressions CAUSED BY THIS PACKAGE: {len(regressions)}")
    print(f"pre-existing failures (fail on the deployed index too): {len(preexisting)}")
    print(f"\nVERDICT: {out['verdict']}")
    print(f"wrote {OUT}")
    return 0 if out["verdict"].startswith("SAFE") else 1


if __name__ == "__main__":
    sys.exit(main())
