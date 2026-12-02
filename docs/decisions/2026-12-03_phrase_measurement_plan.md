# 2026-12-03 — PLAN (not run): measuring the PHRASE step, the path to retiring the v1 8B model and its GPU

Founder's decision 5 (2026-12-03): the phrasing step stays OFF (`CORE_V2_PHRASE=0`) until measured on the suites and the founder's hold-out. This is the plan for that measurement. **Nothing here has been run**; the phrase prompt (`chike.core_v2.pipeline.PHRASE_SYSTEM`), the figure-tracing checker (`chike.core_v2.checker`) and the gating are built and unit-tested only.

## What is being decided
Today every v2 reply is the existing path's text: an engine answer (model-free), a fixed statement (model-free), a fixed v2 string, or a **fact-path answer written by the v1 8B model (AfriqueLlama-8B + adapter v15, on a T4)**. The fact path is the only place the 8B model still writes words that reach a participant. **234 of the 400 gate rows are pure fact-path** (145 engine-only, 19 refusal/other), so the question is whether Qwen3-14B, given the SAME retrieved facts, can write those replies as well or better, so the 8B model, its adapter pipeline and its GPU can be retired.

## The comparison is phrasing, not retrieval
Both arms get the identical retrieved facts (`ChikeModel.retrieve_facts`, single-arm, the served index) for the identical question. That isolates the writer. Arms:
- **A: v1 live** = `ChikeModel.run` (v15 + the D-FIDELITY guards), the production system.
- **B: v2 phrase** = Qwen phrase from the retrieved facts + the deterministic checker; on a checker block it falls back to A's text (so B can never be worse than A on a figure, and the fallback rate is itself a result).
- **C: v2 phrase without the checker** (diagnostic only): shows how often Qwen invents a figure and what the checker is worth.

## Populations (named, because a number without its population is not evidence: R22)
1. **The 234 pure fact-path gate rows**: the population where B replaces A. Compared per row against the recorded replies, not only by headline (R12c step 4).
2. **The conversation-suite fact classes** (`M_fact`, `L_fixed` fact parts) and every turn that lands on `fact`.
3. **The founder's hold-out** (`holdout_v1.jsonl`): scored ONCE per arm, reported separately. Never used to change the prompt.
4. **Refusal behaviour (Bar B)**: `eval/refusal_gate/` sets. An untuned Qwen is not trained to refuse; measure OOC refusal for A and B on the same sets. A guard cannot hide a Bar B regression: it must be measured.
5. **In-scope adversarial probes** (must NOT be refused): `ooc_adversarial_in_scope_015`.

## Metrics
- **Traceability (hard gate): 100% of figures, rates and dates in any B reply trace to a retrieved fact, a tool output or the user's own words.** The checker enforces it; the measurement counts C's violations to prove the checker is not inert (R26).
- **A1 (confident wrong answers) and A2 (answered correctly), reported separately** (R7 two-number framing), by hand adjudication of a bracket: judge-augmented upper bound, queue-fully-upheld lower bound (R12b). The judge is a floor; the rows are read.
- **Read by hand**: every row where A and B differ in substance, plus a random 40 where they agree. The two defect classes the judge cannot see (wrong BASE, added fabrication) are looked for explicitly (CLAUDE.md R12b caveat).
- Refusal rate on the OOC sets; false-refusal rate on in-scope probes.
- Latency (median / p95), cost per answer (L4 seconds x $0.000206), fallback-to-A rate.

## Retirement rule (all must hold; the founder signs off)
1. B has 0 untraceable figures on every population above.
2. B's A2 >= A's A2 on the 234 rows (hand-adjudicated bracket, not the regex), and B's A1 <= A's.
3. B's OOC refusal rate >= A's on the refusal sets, and no new false refusals on the in-scope probes.
4. B passes the founder's hold-out at least as well as A.
5. No class regresses against A in the per-class table (a pooled number hides a regression).
6. Decision, not just data: then a SHADOW period (A answers, B runs beside it and is compared on real traffic) before A is switched off; the T4 app stays deployable for rollback for a stated number of weeks.

## Discipline carried from the project rules
Harness and fixtures committed before any result is written up (R18). The run writes its artifact after every row, resumes from it (carrying measurements, re-deriving every verdict: R16). Synthetic and authored text only until the founder's separate decision on participant text; no message text to any external API. A targeted check per change, not the full gate to confirm one prediction (R12c); the full gate only when several changes have landed. A population is checked by its positive limb (R39): the harness asserts it saw the 234 rows.

## What must be built first
A batch harness over the 234 + suite + hold-out items that, for each question, calls `retrieve_facts` once and feeds both arms; the judge integration (`chike.judge`) for the bracket; the C diagnostic switch; the per-class table. The prompt must be frozen in git before the run (no tuning on the populations it will be scored on: a second prompt iteration needs a fresh authored set).
