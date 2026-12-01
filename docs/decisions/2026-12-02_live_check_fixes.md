# 2026-12-02 — fixes from the 2026-12-01 live checks (A-G), one deploy

Source: the founder's live checks (12:30-12:38 EAT, test phone). Every stored row was read first. Findings that differ from the brief are marked **DIFFERS**.

## A. "The bridge flapped again" — **DIFFERS: it did not.**
The failed send (check 8, 12:38:42 EAT) stored `send_error: "send ceiling reached (recipient): refused"`. The per-recipient ceiling is **20 sends/hour**; the test phone had been sent **20 messages in ~8 minutes**
(an ack AND an answer for every held question). The bridge showed `disconnects_24h 0`, `last_disconnect null`, `connected_for_s` unbroken since the 09:18 UTC deploy, `reconnect_attempts 0`; its logs hold only Signal-session housekeeping.
So the fix is not "retry on reconnect": it is **retry through the ceilings, and send fewer messages** (B and F).

## B. Outbox
A send that fails for a TRANSIENT reason is queued under an idempotency key (the review id, or a hash for an instant send) and retried by the existing one-minute sweep (no new scheduled function: the workspace is at its limit of 5).
Classes (`handler_core.classify_send_failure`): `ceiling` and `unreachable` retry; `ambiguous` (PENDING_RECEIPT) is NEVER retried (a resend could duplicate); anything else is permanent. Retries go through `_send_once`, i.e. the SAME ceilings.
Bounded: 5 attempts, 2 h, backoff 60 s / 180 s / 600 s / 1800 s / 3600 s. An attempt is marked inflight BEFORE the send; an inflight entry whose outcome never arrived is reported AMBIGUOUS and never resent (at-most-once beats a duplicate answer).
The deciding reviewer gets "sent after retry" or a final-failure message; a final failure also fail-pings healthchecks (at most hourly). FUTA deletes queued answers. R7: the sweep sends only `entry["text"]` to `entry["to"]` (what a reviewer decided, or a closed-table instant string); pinned by AST in `tests/test_review_timeout.py`.

## C. Engine answers are the engine's text only
The four sites that generated a model "body" around an engine result now return the engine's text alone; ONE closing verify line (`Thibitisha na TRA (tra.go.tz).` / NSSF / WCF / Wizara ya Kazi) is added last for the whole reply, once per distinct authority, from a fixed table (no entry = no line: a wrong authority is a fabricated source).
**Consequences measured, not assumed** (`eval/results/sweep_engine_only_2026_12_02.json`, 2,707 corpus questions, before = HEAD): 314 rows gained only the verify line (figures identical), 31 are the PAYE copy change, 2 are PAYE-total guard route changes (both read), 0 unexpected.
- **Auto-send widening (needs your eye):** a compute answer still counts one model call (the extractor's fallback, which writes no text) so it stays NOT model-free. An applicability VERDICT (headcount read deterministically) is now `model_calls 0`, which makes it eligible for the existing 15-minute allowlist (`engine:sdl/nssf/wcf`). Measured: **46 corpus questions newly auto-send-eligible, 186 eligible in total.** The allowlist, the guards and `AUTOSEND_ENGINE` are unchanged; this is the 2026-11-13 amendment applying to answers that used to fail its model-free limb. If you do not want it, the one-line remedy is to add the routes to `AUTOSEND_EXCLUDED_ENGINE_ROUTES`.
- The D-FIDELITY guards that blanked a compute body can no longer fire on the compute path (no body). Their "positive control" tests were rewritten to assert the stronger invariant (the wrong text cannot ship even with the guard unwired); the guards stay as defence in depth and still protect the fact path.
- The NHIF coverage note is appended by `answer()` AFTER the verify line, so on that one shape the line is not last.

## D. SDL amount
An SDL verdict "applies" whose question also states the payroll appends `SDL = 3.5% × TZS <payroll> = TZS <amount>`: `tuko 12, mshahara jumla 8,000,000` -> 280,000. The payroll passes the extractor's own base checks (wage evidence, mauzo/faida/mtaji rejected, foreign currency, vague figures) with NO model fallback; at fewer than 10 employees or with a non-payroll figure the reply stays the verdict alone. The rate is `rates.SDL_RATE` (the engine cannot read `locked_facts.json` at runtime); tested to follow the constant.

## E. PAYE is per employee
- The no-figure ask is `PAYE_SALARY_ASK`: one employee's monthly salary before deductions. It is model-free and in the instant table.
- **PAYE is never computed on a total.** Found live and by the sweep: `PAYE ya jumla ya mishahara ya wafanyakazi wote TZS 8,000,000` returned 2,228,000 as ONE salary. A total cue, or several employees with no sign of a single one, now gets `PAYE_PER_EMPLOYEE` (explain, then ask per employee).
- **My first guard was too broad and the sweep caught it:** it blocked a correct per-employee computation ("mmoja anapata 400000 mwingine 1100000") and a one-employee question that mentioned the headcount. Narrowed: not a total when a per-person marker ("kila mmoja"), an enumeration of individual salaries, or a named single employee's salary is present. The per-employee explanation is only for plural/total questions; a single employee with ambiguous figures gets the one-salary ask.
- Instant eligibility is PAIR-based: (exact text, exact route). The compute-path PAYE ask still runs the extractor (a model call), so it is held; the instant PAYE ask is the fact-path guard's (model-free).

## F. Acks
At most ONE ack per 30-minute conversation (`ACK_SESSIONS`, FUTA-covered), only if nothing has reached the participant within the threshold, and one sentence: `Nimepata swali lako`. `SLOW_ACK_AFTER_S` 12 -> **60** (`deploy_tunables.json`: the deploy needs `CHIKE_TUNABLES_OVERRIDE`, because the live app reads 12). The wait applies in the session-aware mode production uses; a caller that supplies neither callback keeps the immediate ack.

## G. Blank draft
A reply with nothing readable (empty, whitespace, zero-width characters, punctuation only) is a logged `no_reply_field` and becomes the standard FALLBACK; it can never be held or sent blank. **Root cause of the blank is NOT established:** for `Natakiwa kulipa SDL kwa wafanyakazi wa nyumbani?` the orchestrator's merge-time empty guard runs a second generation and that is also blank (2 model calls). Routing and prompts are identical in the old and new trees offline, so it is probably pre-existing and arises in the live GPU layer or the cleanup; it could not be replayed because the previous build was replaced. The domestic-workers SDL fact (`sdl_domestic_workers_scope`, "NOT SETTLED") should probably get its own statement: queued.

## Other findings
- `kazi.go.tz` is in CLAUDE.md's Tier 1A list and already cited in served copy, but NOT in `sources/whitelist.json` (which governs training sources). The minimum-wage verify line therefore cites an authority the machine-readable list does not hold; recorded, not changed.
- Baseline residual: `sina wafanyakazi` re-asks the headcount instead of answering "Hapana" (the SDL applicability branch never reads a stated zero). Not fixed here; in the suite (class A).
