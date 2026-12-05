# Card path stays OFF; and the 15:06 / 15:10 GPU wake — 2026-12-05

## 1. Decision (founder, 2026-12-05): the judge-free card path stays OFF
Built and measured today (`db3eaf7`, `2403b05`; `eval/results/cards_window_2026_12_05.json`, `..._report_...json`, `cards_margin_choice_2026_12_05.json`). Not deployed; `CORE_V2_CARD_SENDERS` stays empty. Today's numbers, in-process with the real Qwen frame on the 100 authored calibration probes:
- Suite v2 with the new frame: 302/327 (was 301/326), 0 conversations changed, 1 new (`live2_05`, passes).
- ask_type accuracy 76/100 (71/86 on non-ambiguous labels; builder's labels, one labeller).
- Cards served 12/100; in-card recall 8/63. Not served: margin 18, floor 10, not reached 21, topic mismatch 3.
- **Wrong cards: 2 clear** (`cal_nm_072` tourism VAT, `cal_nm_073` export VAT, both given card_022's 18%), **1 arguable** (`cal_nm_076`). Required: 0.
- Named probes: SDL deadline -> no card (right); VAT professional -> no card (a fixed statement answers it); W.C.F -> no card_011 (score 0.794 < 0.84); mining wage -> no card_018 (0.834 < 0.84, frame topic 'wcf'); two-part TIN -> v1.
Reopen only with: a qualifier guard, a recall plan (floor/margin), and a fresh held-out probe set (these probes are read and burned for tuning).

## 2. The wake at 15:06 / 15:10: finding
Founder sent no message. Sources checked: Modal logs of chike-whatsapp, chike-inference, chike-core, chike-bridge (`modal app logs --since`), the container list with start times, the harness artifact.

**chike-core (started 15:04:28 EAT, engine up 15:06:07, shut down 15:13:54): the card-path measurement harness of 2026-12-05, resuming after the PC slept.** The artifact shows one row, `cal_in_050`, with `secs = 22,717.5` (6.3 h) between rows taking 4.5-5 s each; the 57 rows after it at ~4.7 s each fit 15:06-15:11, and the core's last request (shutdown 15:13:54 minus the 150 s scaledown = 15:11:24) matches. The harness calls chike-core directly; the PC's sleep froze its in-flight call, and on wake the call resumed and cold-started core. Not the product.

**chike-inference "container started 15:10:28" (and 15:28:25, 15:30:33): not the GPU class.** The inference logs for the last 3 h contain only `[config] ...` lines and `GET / -> 200 OK` (health) — 23 pings in 45 minutes (one per ~2 min). They come from `chike-whatsapp`'s bridge-poll (`_inference_web_status`, a SHALLOW check by design, "does NOT wake the GPU"), and each shows as a ~2.7 s web-tier container start. There is NO model-load line in 3 h of inference logs. `modal container list` lists web-tier (CPU) containers under the same app name, which the 2026-12-04 cold-to-warm artifact had already flagged as ambiguous.

**chike-whatsapp:** no webhook, pre-warm, or answer line in the last 45 min (only bridge-poll and reconcile ticks; the log is dominated by `AsyncUsageWarning` noise).

So: **no product code woke a GPU.** Not a live cost bug; no hotfix is warranted, and none was deployed.

## 3. Standing hazards recorded (cost, found while checking)
- A measurement harness that holds an RPC across a machine sleep can wake a GPU hours later. `cp4_run`/`cards_window` should carry a per-row wall-time ceiling and abort (fail loudly) past it. Not changed today (it is a harness, not production), recorded here.
- `modal container list` conflates CPU web tiers with GPU containers; a GPU check must use app logs (model-load lines) as well as the list.
- The 2-minute shallow health poll starts a cold CPU web container each time (2.7 s). Cheap, but it is a standing cost; a longer poll interval or a `min_containers`-free keep-warm is a decision for the founder, not made here.

## 4. 30-minute confirmation (no messages)
**RESULT (watch 15:28:23 - 16:01:09 EAT, 30 samples one minute apart, no messages sent, nothing run by me against Modal):**
- chike-core containers seen: **0 of 30 samples.**
- chike-core app logs for the last 40 minutes: **0 lines** (no engine init, no request).
- chike-inference app logs for the same window: 48 lines, **every one a `[config]` line or a health `GET / -> 200`** (20 pings, ~one per 2 minutes); **zero non-health lines** (no model load, no run). The `chike-inference` entries in the container list (one every ~2 minutes) are those CPU web-tier containers.
- **Conclusion: 30 minutes with no GPU activity and no messages.** Priority 1 is closed: no product wake source exists; the 15:06 wake was the harness resuming after the PC slept.
