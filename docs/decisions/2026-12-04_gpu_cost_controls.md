# 2026-12-04 GPU cost controls (founder-approved)

**Trigger.** Modal credits fell from $30 to about $6 before Chike has any participant. The audit (read-only, same day) found no GPU container running, no old GPU app deployed, and four CPU timers; it found
two GPU wake sources by design: the daily model canary and the inbound pre-warm. Bottom-up arithmetic from the run artifacts explained only part of the drop, so the Modal Usage page (by app, last 7 days) is the
authoritative breakdown and the founder is reading it; this record does not claim to have found "the" cause.

**Decisions (founder, 2026-12-04).**
1. **No timer ever wakes a GPU.** The daily canary is CPU-only (`run_cpu_canary`: one plain GET of chike-inference `/health`, which the CPU web tier answers; `?deep=1` is never sent). The GPU canary `run_model_canary`
   stays, UNSCHEDULED, for when the founder asks. Enforced by `tests/test_prewarm_cost_2026_12_04.py`, which walks the call graph of every scheduled function and fails if any reaches `ChikeModel` / `CORE_QWEN`.
   **The CPU canary proves the web tier is up; it does NOT prove the model answers.** Its dashboard label says so.
2. **Pre-warm restricted, not turned off.** It fires only for an inbound message that will reach a model. Never for: a duplicate, a reviewer reply or command (TUMA), a non-roster drop, a greeting, ACHA/FUTA or the FUTA
   confirmation, a bare menu digit 1-9, or a message made only of greeting/thanks/acknowledgement/farewell words. Core is warmed only for CORE_V2 senders. **Cap 4 per hour, a hard ceiling in code** (an env value above 4 is
   clamped). **This reverses the 2026-11-28 "warm on greeting" rule.** Unreadable slot store fails closed (no warm-up).
3. **scaledown_window 600 -> 150 s on chike-core and chike-inference**; `max_containers=1` was already shipped; no min_containers / keep_warm. The "recently warm" window moved 300 -> 90 s with it.
   Revisit at the cohort switch. **Before a demo, run the pre-warm command ~5 minutes ahead (`python scripts/post_deploy_warm.py`)**, because a 150 s window means the first question after a quiet spell is cold (~130 s).
4. `chike-core-dev` undeployed (unused since 2026-12-01).
5. **New R-rule (R46):** every live/GPU run states its estimated GPU cost first; over about $1 needs the founder's OK; runs are batched into one window per day.

**Not done / unknown.** The real per-app GPU-hours (the founder's Usage reading). Whether the 22:30 chike-inference container on 2026-12-04 was GPU or web tier (the container record does not say).
