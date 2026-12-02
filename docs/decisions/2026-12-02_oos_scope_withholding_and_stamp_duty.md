# 2026-12-02: out-of-scope frame rule scope decisions (founder)

1. WITHHOLDING is IN scope (locked facts exist: rent, services, dividends, professional fees). `zuio`, `withholding` (and spelling variants), `wht` are SPECIFIC supported terms (`chike/core_v2/policy.py`), never generic.
   Measured `eval/results/oos_wht_terms_2026_12_02.json`: 5 of the 5 withholding questions the narrow rule refused now proceed (6 incl. a software-licence withholding question).
   NEW-LEAK candidates (out-of-scope rows that mention a withholding term): 4 rows / 2 distinct questions: an orthographic hold-out row (royalty to an author, WHT rate) and an authored out-of-corpus training row
   (dividends to a foreign-company member, WHT). Both are arguably in scope by the locked facts: the labels, not the rule, are the open question (for the founder).
2. Stamp duty, digital services tax and depreciation are OUT of scope for now (stamp duty per R11; no locked facts for DST or depreciation). The refusal is the approved polite text (`classification.REFUSAL_TEXT`:
   "liko nje ya mada yangu ... wasiliana na TRA"), which does not claim they do not exist. They come in scope ONLY with verified locked facts.
3. Router escape (`routing.detect_intent != 'none'` => in scope) approved (commit 091d257).
