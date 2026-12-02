# 2026-12-02 — Locality + coverage on the fact path (founder decisions)

## Origin
R16 live check of deploy 936d6b7 (`eval/results/verify_oos_terms_deploy_live_2026_12_02.json`). The out-of-scope gate and the widened supported terms behaved, but four widened replies stated figures no retrieved fact supported:
Class C permit fee "TZS 250,000" (the only 250,000 in the index is an unrelated OSHA course-fee row); interest and digital-services withholding "10%" (10% is the rent rate; royalties are 15%); AMT on "mapato ghafi"
(the fact says turnover and carries a three-year-loss condition); a Kenyan employee answered as a Tanzanian one (no fact covers employing a non-citizen under GN 487A). Founder: "a supported term only avoids refusal;
whether we ANSWER is decided by coverage."

## What was built (`chike/locality.py`, one pure module)
1. LOCALITY: a figure passes only if it traces to the user's words or to a fact retrieved for this answer — to a fact ABOUT the subject when the question names one. Notation-aware ("milioni 100" = "100M" = 100,000,000); list markers are not figures.
2. COVERAGE: a question naming a listed subject needs a retrieved fact about it, carrying the figure the ask needs (fee / rate); else "Sina uhakika na hilo; thibitisha na <authority>".
Subjects (closed, each backed by a live specimen): Class C permit, interest withholding, digital/software withholding, alternative minimum tax, non-citizen employee under GN 487A.

## DECISION 1 (founder, accepted): the v1-written path uses the NARROW form
Priced before deploy (`eval/controls/price_locality_guard_2026_12_02.py` → `eval/results/locality_guard_price_2026_12_02.json`). Population: the 234 gate rows answered on the v1 fact path, stored model replies × the served top-3 facts
(an ESTIMATE of the in-container input; the gate is a SEEN population).

| form | flagged of 234 | of which judged correct by the last gate |
|---|---|---|
| GLOBAL figure trace, before notation-aware figures | 72 | 59 |
| **GLOBAL figure trace, after notation-aware figures** | **59** | **48** |
| **subject-only (the v1-path form)** | **0** | 0 |

The global form would decline about a fifth of correct fact answers (notation, figures derived from the user's own numbers, list markers). Declining a correct answer is the expensive direction (R21), so the v1 path acts ONLY on a question that names a listed
subject. The PHRASE step keeps the global trace: a rejection there falls back to the v1 answer, never silence. Widening the v1 form is a decision, pinned by `tests/test_locality_2026_12_02.py::test_the_v1_path_acts_only_on_a_named_subject_but_the_phrase_checker_is_global`
and the through-the-orchestrator wiring test. The independent test is the founder's hold-out, not the gate.
Instrument note: the first pricing run read `[MODEL-WRITTEN TEXT]` (core_cp4_gate redacts model text) and reported 0 flags; caught by counting figures in the replies it saw, and the script now asserts real text.

## DECISION 2 (founder): similarity floor 0.80 stays the default (indicative)
Calibration (`eval/results/phrase_calibration_2026_12_02.json`, 454 rows, 0 errors; the gate is the calibration population, so indicative only): floor 0.80 keeps 42/42 covered number rows and puts 1/16 out-of-corpus rows below the floor; 0.84 keeps 39/42 and drops 9/16.
Re-check on the founder's hold-out v2 later.

## DECISION 3 (founder): the kaggle gate script does not yet pass `locality_guard` — QUEUED
`kaggle/eval_gate_production_*.py` builds its own Orchestrator without the flag, so the gate does not measure the guard. It is an R10 directory: the change is PROPOSED at the next gate refresh, not edited now. Until then the gate measures a system without this guard (the
v1-path form flags 0 of the gate's fact rows, so no gate number is expected to move; the live side-by-side is the measurement).

## Enforcement
`tests/test_locality_2026_12_02.py` (the five live specimens on the real index rows, positive controls, flag-off control, no control characters in compiled patterns), 12 plants on a throwaway copy (`scratch/plants_locality.py`, caught 12/12; one first missed → test added).
The v1 guard is `Orchestrator(locality_guard=...)`, default OFF (47 fixture-stub tests build facts that do not carry their figures), ON in `chike-inference/modal_app.py`; read defensively (`getattr`) because a test calls the unbound method with a stub.
