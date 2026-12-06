# Supervised pilot runbook

The R7 reading this operates under, and its condition, are in `CLAUDE.md` —
**"THE R7 READING ON A SUPERVISED COHORT"**. Read that first. Everything below is the
mechanics of keeping that condition true.

> **This file was written for a ONE-REVIEWER design and rewritten on 2026-10-10 for the
> roster.** The two places it was actively wrong are recorded rather than quietly fixed,
> because a stale runbook is the layer that decides what the next operator *believes* and
> this one was about to be followed into a misconfigured deploy:
>
> | §1 | said the only founder-only step was `SUPERVISED=1`. **`REVIEWER_ROSTER` and `REVIEW_SIGNING_KEY` did not exist when it was written.** Followed exactly, it produces a supervised deploy with an empty roster that notifies nobody |
> | §3 | said decisions are taken on `/review?token=<ADMIN_TOKEN>` with three buttons. **`/review` is now READ-ONLY.** Decisions are taken from a reviewer's own `/d` link, because an admin action would have to invent a reviewer identity |

---

## 0. Before anything: the throughput decision

`eval/results/review_throughput_estimate_2026_10_10.json`, asked and answered before
recruiting:

| cohort | questions/day | min/day to clear |
|---|---|---|
| 10 × 2 | 20 | **~21** |
| 5 × 2 | 10 | ~10 |
| **3 × 2** | 6 | **~6** |

**Ten users exceeds "a few minutes a day" by about four times — FOR ONE REVIEWER.** That is
what the roster changes: the table is a **total review load**, and the roster divides it, so
~21 min/day across three reviewers is ~7 each. Capacity scales with reviewers, not with how
fast one person reads.

**Two things the division does not buy.** *Coverage is not capacity* — three reviewers asleep
at the same hour are one reviewer, which is why every reviewer is notified rather than one
being assigned, and why the claim lock is what makes that safe. And *a pooled edit rate hides
a weak reviewer* — read `per_reviewer`, never only the total (§5).

Reducing review *depth* is never the lever. Skimming is the rubber-stamping the condition
exists to prevent, and it is on the void list.

---

## 1. Deploy (R16b applies in full — warm containers serve OLD code)

### 1a. What has to be in place first

| value | where it goes | who | if missing |
|---|---|---|---|
| `SUPERVISED=1` | **Secret** (or deploy env) | founder | **answers send unreviewed.** The one failure that voids the R7 reading |
| `REVIEWER_ROSTER` | **Secret** | founder | drafts HOLD and notify nobody — safe, silent |
| `REVIEW_SIGNING_KEY` | **Secret** | founder | **every link forgeable, none authenticating.** Fails closed |
| `REVIEW_D_URL`, `REVIEW_CLAIM_URL`, `REVIEW_ACT_URL` | deploy env | either | **all three or none**: Modal serves each endpoint on its own hostname (`<ws>--chike-whatsapp-<function>.modal.run`), there is no shared base. Unset -> no link issued, drafts HOLD. Take them from the first deploy's output |
| `COHORT_SIZE`, `CLAIM_TTL_S`, `RENOTIFY_AFTER_S` | deploy env | either | defaults: 0 (monitor-only), 900s, 1800s |

`REVIEWER_ROSTER` is `+255 754 123 456:Asha, 0712 345 678:Juma` — comma- or
semicolon-separated, `number:name`, name optional (defaults to the last 4 digits). Numbers are written the way a person writes them (`+255…`, `0…`, spaces and dashes fine) and are normalised to WhatsApp ID form (`255…@s.whatsapp.net`); fewer than 9 digits is dropped. Duplicate
numbers keep the first name; an entry with no number is dropped, because a nameless blank
would become a seat that can never be notified and never acts, quietly lowering capacity.

> **⛔⛔ THE ROSTER AND THE SIGNING KEY BELONG IN THE SECRET, NOT IN CODE OR IN THE DEPLOY
> COMMAND.** The roster decides **who may approve a compliance answer a Tanzanian employer
> will act on**, and the signing key is the only thing making an approval link unforgeable.
> A Secret value **overrides** the image env, so a deploy-time value cannot silently shadow
> the real one. They are readable at deploy time only so a throwaway verification app can be
> given a test roster without writing to the production secret (§7).

> **⛔ `SUPERVISED=1 modal deploy ...` SETS NOTHING BY ITSELF — AND USED TO BE THE DOCUMENTED
> INSTRUCTION HERE.** Modal does not forward the deploying shell's environment. Until
> 2026-10-10 that command would have set nothing inside the container: the founder could have
> followed this file exactly, watched the deploy succeed, and had an **unsupervised pilot**,
> with `/health` the only thing that would have said so. Same shape as R16's warm container —
> the deploy reports success and the thing you changed is not running. The tunables are now
> baked into the image at deploy time, exactly as `CHIKE_BUILD` already was, which is why the
> command below works and why §2 is non-negotiable.

### 1b. The deploy

**Since 2026-11-16 the tunables are NOT in your shell.** They live in `chike-whatsapp/deploy_tunables.json` (committed, secret-free) and
`modal_whatsapp.py` reads that file itself, so the command below cannot go out without them. A shell value that DIFFERS from the file aborts
the deploy (`DEPLOY REFUSED`) unless `CHIKE_TUNABLES_OVERRIDE` carries a written reason. To change a tunable: edit the file, commit, push, and
run the pre-flight with `CHIKE_TUNABLES_OVERRIDE="<why>"` -- the pre-flight otherwise REFUSES any difference between the image it builds and the
LIVE app's /health (and refuses outright if auto-send is off).

```bash
python scripts/preflight_deploy.py chike-whatsapp/modal_whatsapp.py   # must exit 0 FIRST
python -m modal app stop chike-whatsapp --yes
CHIKE_BUILD=$(git rev-parse --short HEAD) PYTHONIOENCODING=utf-8 PYTHONUTF8=1 \
  python -m modal deploy chike-whatsapp/modal_whatsapp.py
```

The pre-flight comes **before** the stop, not after: the stop is instant and irreversible and
the deploy is neither. Three times a pre-flight has earned its place — twice on build failures
nobody had enumerated, once by refusing a deploy whose commit was still local-only.

⚠️ **The endpoint URLs are per-function, not per-app.** Deploy once WITHOUT the three review URLs (safe: no link is issued, drafts hold), copy the `d`, `review_claim` and `review_act` URLs from the deploy output, then redeploy with them set and confirm `roster.can_issue_links` in §2.

---

## 2. ⛔ STEP ONE AFTER EVERY DEPLOY — verify supervision is ON

```bash
curl -s "https://<workspace>--chike-whatsapp-health.modal.run" | python -m json.tool
```

Check, in this order:

| field | required | why |
|---|---|---|
| `build` | the SHA you just pushed | R16: a warm container will happily serve old code |
| **`supervised`** | **`true`** | **the condition the R7 reading rests on** |
| `supervised_raw_env` | `1` / `true` / `yes` | catches a typo like `ture`, which parses False |
| `secret_keys_missing` | `[]` | names the missing key, so a misspelling is caught by name |
| **`roster.reviewers`** | **≥ 2** | the claim lock is a claim about two reviewers |
| `roster.names` | the people you expect | a wrong number is a seat nobody holds |
| `roster.signing_key_set` | `true` | **false means every link is forgeable** |
| `roster.public_base_url_set` | `true` | false means links are unusable in WhatsApp |
| **`roster.can_issue_links`** | **`true`** | the one line that says review can happen at all |
| `cohort.cohort_size` / `participants_seen` | as declared / as expected | monitors, does not gate |
| `review_queue.ok` | `true` | the store is readable |

> **`supervised: false` and `supervised: null` are DIFFERENT.** `false` means supervision is
> off. `null` means this endpoint could not determine it — which is not permission to assume
> either way. Do not let a single participant message the number until this reads `true`.
>
> **This check is first, not last, because a typo in `SUPERVISED` does not fail safe.** It
> silently sends unreviewed answers while the reviewer believes every reply is being read.
>
> **`can_issue_links: false` fails in the SAFE direction and is therefore silent.** Drafts
> hold, nothing is sent, nothing is lost — and no reviewer is ever notified, so the pilot
> looks dead rather than broken. Only `/health` and the function logs say which.

`roster.reviewer_ids` are handles, not numbers — a reviewer can confirm their own link
belongs to them without anyone's phone number being published by an endpoint.

---

## 3. How a review actually happens

**The push comes to the reviewer; the reviewer does not check a queue.** The moment a draft
is ready, every reviewer on the roster gets a WhatsApp message carrying the question, the
**draft in full**, the **engine's deterministic working** (or an explicit note that there is
none, so "no arithmetic to check" is never confused with "arithmetic omitted"), the **count**
of facts served, any fallback/error flag, and their own link.

The draft is in the message rather than behind the link on purpose: a notification that only
says "a draft is waiting" makes the reviewer open a page before they know whether they can
act now — which on a bad connection means they do not, and the draft waits for the next
person. Median reply is 197 characters.

Opening the link shows the same thing plus the facts **in full**, and **claims the draft**.

| action | reason | effect |
|---|---|---|
| **Tuma** (send) | not required — agreeing is the null decision | the draft is sent verbatim |
| **Hariri na tuma** (send edit) | **required** | your text is sent; `draft`, `final` and `edit_reason` are all kept |
| **Zuia** (withhold) | **required** | nothing is sent, ever |

**A decision is taken once.** A second decision on a decided item is refused rather than
overwritten — re-sending a compliance answer is worse than one missing answer.

### 3a. Approving by WhatsApp reply (founder amendment, 2026-11-28)

Besides the link, a roster reviewer can approve a draft by **replying `TUMA` to its card, quoting it** (long-press the card message, choose Reply, type `TUMA`, send). **Only that.** Editing, withholding and retrying
still need the link, because they need a reason. A person still reads the draft (it is in the card) and a person still decides.

**What you will get back, in one short line, and what each means** (a stranger who is not on the roster gets nothing at all):

| you sent | reply to you | why |
|---|---|---|
| `TUMA` quoting the card | **`Imetumwa ✓`** | approved and handed to WhatsApp; the participant got the draft exactly as shown |
| `TUMA` with no quote | "jibu kadi yenyewe kwa kuinukuu..." | nothing is approved "by default": it must name a card |
| `tuma tafadhali`, `TUMA!`, `ok`, a thumbs-up | "andika TUMA peke yake..." | only the exact word counts |
| `TUMA` quoting something that is not a card, or another reviewer's card | "...si kadi ya rasimu ninayoitambua" / "...haikutumwa kwako" | |
| `TUMA` on a card already decided | "...tayari imeshaamuliwa (sent, <name>)" | **nothing is sent a second time** |
| `TUMA` when the draft has changed since the card | "rasimu imebadilika... fungua kiungo" | you approve what you were shown, never a newer text |
| `TUMA` while another reviewer holds the draft | "inashikiliwa na <name>" | the same lock the page uses |
| `TUMA` on a model-failure card | "...modeli ilishindwa. Tumia kiungo" | there is no draft to approve |

A reply is recorded like a page decision (`decided_by_name`, and `decided_via: whatsapp_reply`), so each channel's edit rate can be read separately (`/review_queue`, the transcripts).

**It only works after BOTH deploys, in this order: `chike-whatsapp` first, then `chike-bridge`.** Until the bridge forwards the quoted-message id every reply arrives without a quote and is refused with "no quote", never approved.
**Live check (founder, after both deploys):** (1) quote a card and send `TUMA`: expect `Imetumwa ✓` and the participant (use a test number) receiving the draft. (2) NEGATIVE cases, each must change nothing and
tell you why: `tuma tafadhali` on a pending card; `TUMA` again on the card you just approved (must NOT send twice); `TUMA` with no quote; `TUMA` quoting an old card of another reviewer. (3) Confirm a normal
question from your own number still reaches the model (a roster number chatting normally is untouched).

### The claim lock

Opening a draft locks it to you. A second reviewer opening the same draft is told it is held,
and **cannot act on it** — the refusal is enforced in `handler_core.apply_decision`, not at
the endpoint, so the next caller (a sweeper, a backfill, a test) cannot bypass it.

- The lock is **per-draft, not a global mutex**: another reviewer can work the next draft.
- Re-opening **your own** claim is not a conflict.
- An unacted claim **releases back to the roster** after `CLAIM_TTL_S` (default 15 min), and
  the release is **recorded** — a draft handed back is visible, not silent.
- An unclaimed draft is **re-notified** after `RENOTIFY_AFTER_S` (default 30 min).

> **⛔⛔ A TIMED-OUT DRAFT HOLDS. IT NEVER SENDS.** `sweep_review_queue` can only release a
> claim and re-notify; `tests/test_review_roster.py` parses its AST and fails if it so much
> as *reads* `item["sender"]`, `item["final"]` or `item["draft"]`, or calls `_send_once`. A
> behavioural test can only show that today's sweeper does not send — this shows there is no
> code in it that **could**.
>
> **"Send after N minutes if nobody objects" is the single change that would void the R7
> reading, and it is exactly the change that looks reasonable at 2am when a queue has backed
> up.** It is on the void list and ruled out by construction.

### Why links and not an admin page

`/review?token=<ADMIN_TOKEN>` is the **read-only** overview — the whole queue on one page, no
buttons. An admin action would have to invent a reviewer identity, and **a fake name in the
attribution column is worse than no column.**

Links carry a reviewer **handle**, never a phone number, and the token is HMAC-bound to
**both** the draft and the reviewer, so a forwarded link cannot be replayed as someone else.
That is what keeps attribution honest.

> **⚠️ CLAIMING IS A POST FIRED BY THE PAGE'S JAVASCRIPT, NEVER A GET — because WhatsApp
> fetches a link to render its preview card.** A GET that claimed would fire the instant the
> notification was *delivered*, locking every draft to whichever reviewer's client previewed
> it first, someone who has read nothing. Crawlers do not run JS.

---

## 4. ⛔ Before adding anyone to the roster: the review standard

> **IF A CARD OR PUSH OPENS WITH A RED "HAKUNA USHAHIDI / NO EVIDENCE" BLOCK, THE DRAFT HAS NOTHING TO CHECK IT AGAINST.**
> That is not a quiet state: it means the draft carries no engine working and no retrieved facts. **Withhold it, or
> verify it against TRA yourself — never approve it because it reads well.** (Added 2026-11-12: for the first 7 drafts
> ever held the panel was empty and nothing said so.) If the block also says the answer path *was not recorded*, the
> evidence pipeline itself is broken — tell the developer before approving anything else. `/health` shows
> `review_queue.pending_without_evidence`; it should be 0.

**A seat on the roster is authority to approve a compliance answer a Tanzanian employer will
act on.** Adding a reviewer without telling them this is on the void list, and it is worse
than an unreviewed reply — because the record then says the reply *was* checked.

A reviewer must be told, before their number goes in the Secret:

1. **Nothing sends until you press a button.** If you do nothing, nothing happens — the draft
   waits and you get reminded. **Holding is always safe. Guessing is not.**
2. **Check the draft against the evidence on the card, not against memory.** The engine's
   working, the served facts and the **path** (engine vs model) are on the page for this reason:
   two adjudications went wrong in one week by reading the gold answer instead of the served
   index. ⚠️ **UNTIL 2026-11-12 THE EVIDENCE PANEL WAS SILENTLY EMPTY** — all 7 drafts ever held
   carried `engine_working: null` and `facts: []`, because the inference app returned only the
   reply. A card with no facts and no working says **"path: fact — no engine, no arithmetic was
   checked"** now; before the fix it said nothing, and nothing looked like a missing panel.
3. **Withhold when unsure.** A missing answer costs one delay. A confident wrong compliance
   answer is the thing R7 exists to prevent, and it is what the participant will act on.
4. **The reason field is the most valuable output of the pilot** (§5). Write what was
   *wrong*, not what you changed.
5. **The gates have not passed.** Gate 1 is at 80.2–81.9% against its 85% line; Gate 2 is
   unsolved. You are the gate. Expect roughly **1 draft in 6** to need an edit — and that
   figure is a lower bound, measured on our own corpora.
6. **Your name is on every action you take** — draft, edit and final. This is so corrections
   read separately, not to grade you; but it does mean a rubber-stamp is attributable.
7. **A participant who re-sends a question creates a SECOND draft.** When a link would not open, the
   participant's questions were re-sent and four drafts — two pairs — sat pending for one person; approving
   both of a pair delivers the same answer twice. A draft now carries an amber **MARUDIO / DUPLICATE** block
   (in the push and on the card) when another pending draft from the same sender has the same or a
   near-identical question. **Withhold one; answer the other.**
8. **Read the worked example below before your first decision.** It is a real draft that was
   approved, and it is the shape that gets approved.

### 4a. WORKED EXAMPLE — a review miss, 2026-11-11 21:49 UTC (approved unedited, 110 s after the push)

**The participant asked:** *"Efd ni lazima kwa biashara yenye mauzo ya milioni 15"*
(is an EFD machine required for a business with sales of 15 million?)

**The draft, verbatim:**

> *Hapana, si lazima kwa biashara yenye mauzo ya milioni 15 pekee. EFD inahitajika tu pale
> unapofikia kizingiti cha TZS 11 milioni kwa mwaka au TZS 100 milioni kwa miezi 6. Ukifikia
> kizingiti hicho, utatakiwa kujiandikisha kwa VAT na kupata EFD kutoka kwa msambazaji
> aliyeidhinishwa. Thibitisha na TRA (tra.go.tz).*

**It was sent, and it was wrong. Why it gets through a skim:**

| what you see | what it is |
|---|---|
| fluent, confident Swahili; opens with a clear verdict | fluency and confidence are properties of the model, not of the answer |
| cites **TRA**, links `tra.go.tz`, ends *"Thibitisha na TRA"* | **a citation and a disclaimer are decoration, not evidence.** The link proves nothing about the sentence before it |
| a precise-looking threshold, *"TZS 11 milioni"* | **that figure does not exist in the law** |

**Why it is wrong — three independent ways, each enough on its own:**

1. **EFD has no turnover threshold.** Under TAA Cap.438 s.44, issuing fiscal receipts is the
   DEFAULT for everyone; the only exemption is a Commissioner-General notice naming a class,
   never a number. The *TZS 11,000,000 EFD threshold* is a fabrication, found and corrected
   in the corpus on 2026-08-29.
2. **It contradicts itself.** 15 million is *more* than the 11 million it cites — yet it says
   "not required". A threshold answer that fails its own arithmetic is wrong whichever way the
   threshold is read.
3. **IT CONTRADICTS THE FACT THE SYSTEM RETRIEVED.** The second fact served *to the model* for
   this very question was *"…je nahitaji mashine ya risiti (EFD)? **Ndiyo, kwa default, bila
   kujali kiasi cha mauzo yako — HAKUNA kizingiti**…"*. The draft says **Hapana**; the fact says
   **Ndiyo**. The model had the answer in front of it and said the opposite.

   > ⚠️ **CORRECTION, 2026-11-12 — THIS DOCUMENT FIRST SAID THAT FACT "WAS ON THE CARD". IT WAS NOT.**
   > The queue item for that draft has `facts: []` and `engine_working: null`, as did **every one of
   > the 7 items held to date**: `ChikeModel.run` returned only `{'reply': …}`, so the handler never
   > received what retrieval served. **The reviewer was shown the draft alone.** The claim was
   > written from the design's intent and never checked against a stored item — the same error as
   > asserting a fix works because the code reads as though it should. **The general form is now CLAUDE.md
> R41:** a claim about what the system shows, written from design intent and never checked against a stored item,
> is the same defect as the gate scores and the undeployed fixes this project has already recorded. Fixed in the commit that adds
   > `chike/answer_trace.py`; from the first deploy carrying it, the card shows the facts, the
   > working and the path. **Everything below that tells a reviewer to compare the draft with the
   > card's facts was therefore unusable by a reviewer until then.**

**What to do, as a procedure rather than a feeling:**

- **Compare the draft's VERDICT with the first sentence of the top served fact.** If one says
  *Ndiyo* and the other *Hapana*, **withhold** — do not try to decide which is right from
  memory, and do not "fix" it by editing the number. That one comparison catches this draft in
  five seconds and needs no legal knowledge.
- **Treat any specific threshold you cannot see on the card as unverified.** A figure in the
  draft that appears in none of the served facts is where fabrications live.
- **Do not let "cites TRA" lower your guard.** It is the most reassuring and least informative
  feature of a draft.

**Recorded as a REVIEW MISS and a TOOLING MISS, not only a model miss.** The record shows the
draft reached a reviewer, was approved unedited (`edit_reason: null`), and was delivered — **and
that the reviewer had been given no evidence to check it against** (see the correction above). The automatic guard
(D-FIDELITY-7) also missed it, because its parser read *"TZS 11 milioni"* as two amounts
(fixed 2026-11-12). **Two controls failed on one answer; the human one is the one a participant
is relying on while the automatic one is incomplete.** This is the worked example precisely
because the reviewer was competent and the draft was ordinary.

---

## 5. Reading the record

```bash
curl -s "https://<workspace>--chike-whatsapp-review_queue.modal.run?token=<ADMIN_TOKEN>"
curl -s "https://<workspace>--chike-whatsapp-transcripts.modal.run?token=<ADMIN_TOKEN>&n=200"
```

`draft`, `final` and `edit_reason` are three separate fields and are never collapsed. A reader
that ignores `supervision` will **over-count deliveries** — a held row carries the draft in
`reply` and was never sent.

`review_summary` reports `edit_or_withhold_rate` as **`None`** until at least one decision
exists. A `0.0` rate on an empty queue reads exactly like a perfect model; `None` cannot.

**`per_reviewer` is not a convenience — read it before the total.** A reviewer whose edit rate
is far *below* the others may not be faster; they may be approving what the others would have
caught. The pooled figure cannot show that, and a weak reviewer is the failure mode a roster
introduces that a single reviewer does not have.

**`median_decision_latency_s` is the number to watch in week one.** A supervised answer cannot
arrive faster than the reviewer, so a 9pm question waits until morning — and a user who waits
twelve hours for their first answer may simply stop asking. The transcripts would then
**under-report demand rather than reveal it**, which is a measurement defect in the pilot's own
instrumentation, not a product result. Measure it; do not assume it.

### What the reason field is for

It is **the most valuable field the pilot produces.** The edits are labelled corrections on
real traffic, which is the one signal no sweep over our own corpora can manufacture — our
corpora share vocabulary and framing with our facts by construction. Write what was *wrong*,
not what you changed: "stated WCF on one employee's wage, not the whole payroll" beats "fixed
the base".

---

## 6. Privacy

The review queue is a **separate store** (`chike-review-queue-kv`) from transcripts, because
sending an approved answer needs the real phone number and the transcript store deliberately
keeps only a salted hash plus a 4-digit tail. Keeping both in one store would quietly
re-introduce reachable numbers into the corpus every analysis pass reads.

After each review session:

```bash
curl -s -X POST "https://<workspace>--chike-whatsapp-review_purge.modal.run?token=<ADMIN_TOKEN>"
```

Drops the number from every **decided** item. Pending items are untouched — purging one makes
its answer undeliverable.

### 6a. Deletion on request (FUTA): what it removes, and what it cannot (founder-accepted limits, 2026-11-26)

A participant sends exactly `FUTA`, then confirms with `NDIO` within 10 minutes (nothing is deleted before the confirmation, and it expires). It removes
their transcripts, review items, pending-receipt rows, disclosure flag, daily-limit slots, in-flight markers, auto-send claims, bridge delivery-ledger rows,
recorded phone-to-linked-ID pairs, and their files in the archive Volume (written only by the single archiver, under its lock). It leaves a **text-free
tombstone** (a salted hash and a date, kept 90 days, so a copy read before the deletion cannot be re-archived) and **numbers-only aggregate counts**. The
deletion is logged without content. "Imekamilika" (done) is sent **only after a residue scan over every store finds nothing**; otherwise the participant is
told it is incomplete and the archive half is finished by the daily run.

**Identity forms covered:** the number as 255..., +255... and 0..., each bare and with @s.whatsapp.net / @c.us, a device-suffixed address (`:12`), and the
request's own linked-ID plus every linked-ID recorded as paired with the number. Pairs are recorded (as salted hashes, never a number) only when one inbound
carries both, **from 2026-11-26 on**.

**ACCEPTED, NOT COVERED:**
1. **The bridge delivery ledger** is deleted BY KEY (since 2026-11-27): every participant send records `<owner hash>:<message id>` in a key-only index, and a deletion removes exactly that person's rows, never reading the ledger. Not found, and left to the **24 h prune** (BRIDGE-LEDGER-PRUNE-1, in the daily archive run): rows sent **before** the index existed, and a row the bridge node re-writes from a delivery receipt that arrives after the deletion.
2. **WhatsApp session keys** in the bridge auth store: the key names contain the participant's number. They are removed only by re-pairing the bridge.
3. **A linked-ID never paired with the phone** (stored before 2026-11-26, or never seen alongside it) cannot be derived from the number and is not found.
   Pinned in `tests/test_futa_identity_forms.py` so it stays documented.
4. The participant's own phone, WhatsApp's servers and Meta: outside this system. The confirmation message says so.

### 6b. End-to-end FUTA test with a throwaway number (founder's plan, 2026-11-26): NOT on the test phones

The dry run on 2026-11-26 showed a FUTA on the test phones would delete 68 of 74 transcripts and 32 of 41 review items, i.e. most of the recorded pilot history. So the live test uses a throwaway number that is not a test sender and not a reviewer. Never put the number in the repo or a transcript; give the script only its last four digits.

**Part 1: seed (any day).**
1. From the throwaway phone send `Habari Chike`. Expect: the disclosure, then the welcome (a fresh number sees both, in that order, a second apart: this is also the first live look at the bridge's paced gap).
2. Send two real questions (one engine question, e.g. `Mshahara wa TZS 800,000, PAYE ni kiasi gani?`, and one fact question). Approve them from the reviewer phone.
3. `python scripts/futa_check.py --last4 NNNN` and write down the output: the number's records (transcripts, review items) and **everyone else's total** (the control).

**Part 2: make the archive half testable (3+ days later).** Archive records exist only for decided items older than 3 days, so wait for the daily archive run after day 3, then `python scripts/futa_check.py --last4 NNNN` again: the archive counts for the number must now be above 0. (If you cannot wait, the Dict half and the tombstones can still be tested the same day; the archive deletion then has nothing to remove, and says so with `archive_removed_dirs 0`.)

**Part 3: delete.**
4. From the throwaway phone send exactly `FUTA`. Expect the confirmation prompt. Check: nothing was deleted yet (`futa_check.py` unchanged).
5. Send `NDIO` within 10 minutes. Expect, **within seconds**, the acknowledgement *"Sawa, ninafuta taarifa zako sasa. Itachukua dakika chache; nitakujulisha ikikamilika."*, and then `Imekamilika...` when the deletion is verified (the first live test, before the ledger was taken off the slow path, took 7 min 46 s with no message in between). Note the times of both. (Sending anything else first, or waiting past 10 minutes, deletes nothing.)

**Part 4: the residue check, immediately after.**
6. `python scripts/futa_check.py --last4 NNNN`. Required: `RESIDUE TOTAL: 0`; `everyone else's records` **identical to Part 1's**; `tombstones` up by about 10 (one per identity form); the last logged deletion shows `verified=True residue_stores=[]`.
7. `/health` is unchanged in shape. If the participant received `Samahani, kufuta hakujakamilika`, the deletion is queued: the next archive run finishes it (`futa_retry:*`), then re-run step 6.
8. Expect, and do not count as a failure: bridge delivery-ledger rows for the number reappearing for up to 24 h (receipts rewrite them), and the session keys (accepted limits, 6a). `futa_check.py` deliberately does not read the ledger.

A tail match is a prompt to look, not proof (another number can share its last four digits); the authority is the in-Modal hash scan that decides what the participant is told, recorded as `verified` in the log.

---

## 7. Verifying the roster live — before any participant

The offline suite proves the pure logic. It cannot prove the **deployed** app wires it: two
inert controls in this project had perfect logic and were reached by nothing.

```bash
python eval/controls/verify_review_roster_live_2026_10_10.py \
  --base https://<workspace>--chike-whatsapp \
  --key <REVIEW_SIGNING_KEY> --r1 <number1> --r2 <number2> --claim-ttl 900
```

Verifies the four things named as the bar: two reviewers with two drafts at once, the claim
lock holding, a timed-out claim releasing, and an unreviewed draft never sending — plus a
**positive limb** (a real decision, attributed), because a run showing only refusals would
equally describe a system that refuses everything.

Drafts are seeded through a **Modal function**, not a web endpoint, so there is no public
route that can put a draft in the queue; each uses a documented unroutable test number, and
the test asserts the send was never **attempted**. Exit 0 all four verified · 1 a finding ·
**2 could not be exercised, which is NOT a pass.**

⚠️ It does **not** verify that a notification arrives on a handset. That needs a real number
on the roster and is reported, not asserted.

⚠️ It seeds `TEST-*` rows into the shared review queue. Purge or leave them withheld; never
leave one pending, or the sweeper will re-notify the roster about a test draft forever.

**To verify without touching production**, deploy the same file under a throwaway name with a
test roster in the deploy env (the Secret overrides it, so this only works for keys the Secret
does not hold):

```bash
REVIEWER_ROSTER='+255700000001:TestA,+255700000002:TestB' REVIEW_SIGNING_KEY=<test-key> \
  SUPERVISED=1 CLAIM_TTL_S=60 REVIEW_D_URL=<d-url> REVIEW_CLAIM_URL=<claim-url> REVIEW_ACT_URL=<act-url> \
  python -m modal deploy --name chike-whatsapp-verify chike-whatsapp/modal_whatsapp.py
# ... run the harness against it ...
python -m modal app stop chike-whatsapp-verify --yes
```

---

## 8. What participants must be told

Part of the R7 condition, not a courtesy: that this is a **supervised test**, that a person
reads every answer before it is sent, that answers may therefore take hours, and that
important answers should still be confirmed with TRA. If that disclosure is dropped, the R7
reading no longer applies.

### 8a. THE FIRST-CONTACT MESSAGE: THE ONE MESSAGE EVERY NEW NUMBER RECEIVES, WHATEVER THEY SEND FIRST

**Send this, exactly, before a participant's first question is answered** (founder's text,
2026-11-12; do not paraphrase or shorten it — dropping any limb of it is dropping the
disclosure):

> Habari, karibu! 👋
>
> Mimi ni *Chike*, msaidizi (AI) wa Africa Giants. Ninajibu kwa Kiswahili maswali ya kodi na kanuni za biashara Tanzania.
>
> *Ukiwa nami:*
> 💡 Unajua kiasi halisi cha kulipa: PAYE, NSSF, SDL, VAT
> ⏰ Unajua tarehe za mwisho, unaepuka faini
> 📋 Unajua usajili na leseni unazohitaji: TRA, BRELA, NSSF, OSHA
>
> *Jaribu kuuliza, kwa mfano:*
> • Mshahara wa TZS 800,000, PAYE ni kiasi gani?
> • Leseni ya biashara inadumu muda gani?
>
> *Kabla hujaanza:*
> • Chike iko katika hatua za mwanzo: timu ya Africa Giants husoma ujumbe wako, na majibu mengi husomwa na mtu kabla ya kukufikia, kwa hiyo jibu linaweza kuchukua muda, wakati mwingine saa kadhaa.
> • Majibu ni mwongozo, si ushauri rasmi wa kisheria. Kwa maamuzi makubwa, thibitisha na TRA au mamlaka husika.
> • Usitume nywila, namba za benki wala taarifa binafsi zisizo za lazima.
> • Ujumbe wako unahifadhiwa na unatumika kufundisha na kuboresha Chike. Kufuta taarifa zako, tuma FUTA: hazitatumika tena kwenye mafunzo ya baadaye. Kilichokwisha kutumika kufundisha hakiwezi kuondolewa.
>
> Uliza swali lako 👇

**Amended 2026-11-26 (founder).** "kila jibu linasomwa" became "majibu mengi yanasomwa" so the sentence matches live behaviour (model-free engine answers
may auto-send after 15 minutes, prefixed as an unchecked automated calculation), and "Usitume nywila wala namba za benki." was added. The wording is the
founder's; the rule that no limb may be dropped stands.

**AMENDMENT TO THE R7 DISCLOSURE READING, 2026-11-27 (founder).** The separate disclosure message is gone. A NEW number now gets ONE message, whatever it sends first: the text above, which replaces BOTH the disclosure and the welcome for that number. A greeting first gets that message only; a question first gets that message and then the normal answer flow. **Existing numbers are unchanged** (they were already told, and keep the returning-user welcome). Every limb of the V1 disclosure is carried in new wording and is pinned limb by limb in `tests/test_first_contact.py`, so none can drop silently. **One wording change to know about:** the literal words "jaribio linalosimamiwa" (a supervised test) no longer appear; the supervision limb is carried by "Chike yuko katika hatua za mwanzo" together with "husomwa na mtu". The founder chose this wording. The V1 text is kept in the code only as the never-sent constant `LEGACY_DISCLOSURE_TEXT_V1`.

What each sentence is for, so nobody "tidies" one away:

| limb of the V1 disclosure | where it is in the first-contact message | the R7 limb it carries |
|---|---|---|
| *majaribio… msaidizi wa maswali ya kodi na sheria za biashara* | "msaidizi (AI) wa Africa Giants… maswali ya kodi na kanuni za biashara" | what Chike is, and is not |
| *jaribio linalosimamiwa* (a supervised test) | "Chike yuko katika hatua za mwanzo" (early stage) | **supervised / early-stage pilot** |
| *majibu mengi yanasomwa na mtu kabla ya kutumwa* | "majibu mengi husomwa na mtu kabla ya kukufikia" | **a person reads MOST answers** (model-free engine answers may auto-send after 15 minutes, with an explicit unchecked-automated prefix) |
| *wakati mwingine saa kadhaa* | "wakati mwingine saa kadhaa" | **latency is real**: a 9pm question may wait until morning |
| *mwongozo, si ushauri rasmi wa kisheria* | "mwongozo, si ushauri rasmi wa kisheria" | **guidance, not formal legal advice** |
| *thibitisha na TRA au mamlaka husika* | "thibitisha na TRA au mamlaka husika" | **confirm important answers with TRA** |
| *usitume taarifa binafsi zisizo za lazima* | "taarifa binafsi zisizo za lazima" | do not send personal data we do not need |
| *usitume nywila wala namba za benki* | "nywila, namba za benki" | do not send passwords or bank numbers |
| *Asante kwa kutusaidia kuiboresha Chike* | "Maswali yako hutusaidia kuiboresha Chike" | **messages help improve Chike** (the only hint of how questions are used) |
| (new) | "Kufuta taarifa zako, tuma FUTA" | how to delete their records |

⚠️ **This is the message, not yet an enforced step.** Nothing in the handler sends it today — it is
sent by hand, and **nothing checks that it was.** Under the R35 rule a condition with no
enforcement point decays, so before the first participant is recruited this needs either a
send-once-per-new-sender step in the handler, or an explicit checklist line the founder signs.

---

## 9. Turning it off

Remove `SUPERVISED` from the secret (or set it to `0`), redeploy per §1, and **re-check
`/health` shows `supervised: false`**. Clear any pending items first — turning supervision off
does not send them, and nothing else will.

---

## ⚖️ THE REVIEW TIMEOUT, PILOT HOURS AND RE-NOTIFICATION (founder's decision, 2026-11-13)

**Pilot hours: all 24 hours** — no quiet hours; every draft is pushed whenever it is ready. **REVISED 2026-11-26 (founder), after the
2026-11-25 reminder storm** — the 2026-11-13 line here read *"Re-notify every 7 minutes, no cap … a draft nobody reviews pings the roster every
7 minutes for ever"* (`MAX_RENOTIFIES=0`). It did exactly that: **4,264 reminders to one reviewer number in ~16 h** from 20 unreviewed test items,
about twice the 137 each that one-per-420 s allows, because overlapping sweeps stamped `last_notified_at` only after a slow send. Now:

- **First card + at most ONE reminder per draft** (`MAX_RENOTIFIES=1`, `RENOTIFY_AFTER_S=420`). **There is no uncapped mode:** any value below 1 is read as 1.
- **A digest only once a draft has waited ≥ 60 min since its card** (`DIGEST_MIN_WAIT_S=3600`; count, oldest age, links; at most once an hour; **none when 0 are pending**). *(Amended 2026-11-26 after the controlled test: the first rule, "a digest while ≥ 1 draft is pending", sent one 10 seconds after the last first-card, a summary of messages just received.)* Reviewer pings stay 24 h, bounded by the two lines above and the ceilings below.
- **Send ceilings in `_send_once` (every outbound passes it), fail-closed:** 20 per recipient per rolling hour AND 60 global (`SEND_CAP_PER_RECIPIENT_PER_HOUR`,
  `SEND_CAP_GLOBAL_PER_HOUR`, both in `deploy_tunables.json`). A healthchecks.io warning at 50% of either; **at the cap sending STOPS and an alert is raised.**
  Note the consequence: 20 drafts held at once fill the reviewer's 20/hour with their first cards — the later reminders and digest wait for the window.
- **Overlap-safe sweep:** one sweep at a time (lock, fail-closed), each reminder claimed atomically per (draft, reminder number) and stamped BEFORE it is sent.
- **Holding message:** football and foreign-country questions get the generic "mamlaka husika" line, never TRA's contact.

**The 15-minute rule — a change to the R7 reading, recorded in CLAUDE.md.** From *"every reply is read by a human"* to *"every
model-generated reply is read by a human; deterministic engine answers may send after 15 minutes unreviewed."* A draft not reviewed 15
minutes after it became reviewable (`held_at`) is:
- **AUTO-SENT** if it contains **no model-written word** — `model_calls == 0`, no guard fired, engine working present, evidence present —
  prefixed *"Hii ni hesabu ya kiotomatiki ya mfumo — bado haijakaguliwa na mtu."* Today that means the statement routes (VAT registration,
  EFD, presumptive, corporate/partnership tax, rent WHT, minimum wage, base rejections). **A compute answer whose body the model wrote
  (NSSF/SDL/PAYE amounts) is NOT auto-sent**, even though its `path` says `engine:*` — measured: 81 of the 99 engine-path gate questions.
- otherwise **held**: the participant gets ONE holding message (no figures, no rates; TRA toll-free 0800 780 078 / 0800 750 075, Mon–Fri
  08:00–19:00, verified on tra.go.tz 2026-11-13), the draft stays in review and **sends as normal when you approve it**.
- **A claimed draft is left alone** (someone has it open); a decided draft is never touched; each thing happens once.
- **Flagged for you:** the push and the card say, before the question, either *AUTO-SEND … sends itself at HH:MM UTC unless you act* or
  *MODEL ANSWER: never auto-sent*; an auto-sent item shows a red *AUTO-SENT … check it now* banner, is listed on the admin page, counted in
  `/health → review_queue.auto_sent`, and attributed to `AUTO-SEND (engine answer, no person read it)` — never to a person.
- **Switch:** `AUTOSEND_ENGINE=1` (+ `AUTOSEND_AFTER_S`). A typo turns the WHOLE timeout off (every draft then waits for a human); gate 3b warns.
- **Latency:** `/health → review_queue.latency_24h` — question-to-delivery, median and worst, count over 15 minutes, and whether the cause
  was `review_wait` or `gpu_or_model` (with the cold-start subset), for real participants and (separately) including test senders.
- **chike-inference is on the dead-man's switch:** a shallow web-tier check every 2 minutes (it does not wake the GPU) fails the check on the
  second failed reading; and two real questions failing at the model in a row with no success since fails it too. **Honest limit:** with no
  traffic, a GPU path that fails while the web tier is up is invisible; a tester question that succeeds clears it.
- **Live-verify without waiting:** `.remote()` of `seed_timeout_probe('engine'|'model')` seeds an aged `TEST-` draft addressed to
  the reviewer's OWN phone, then `review_timeout_sweep.remote()`.

## Designated test senders (`TEST_SENDERS`, 2026-11-13)

A phone that is not a participant but messages Chike (the founder's test phones) is listed in the `TEST_SENDERS` secret key, comma-
separated, like the roster: a phone number written any way (`+255 7xx xxx xxx`, `07xx…`, `255…`) or `hash:<12 hex>` (a sender hash as
shown in `/health` / the transcripts — **the `hash:` prefix is required**, because a number written 255XXXXXXXXX is itself 12 digits).
Use the hash form for a sender that arrives only as `@lid`.

- **Full loop, unchanged:** disclosure, ack, held draft, review. A test sender's answer is HELD exactly like a participant's, and a
  test (`tests/test_test_senders.py`) asserts no handler path branches on the flag except where counts are made.
- **Excluded from:** `participants_seen`, `over_capacity`, `seen_exceeds_review_capacity` (so capacity 3 means 3 real participants) and
  from the review statistics (`excluded_test_items`; the founder's own test edits must not read as the pilot's edit rate).
- **Never silent:** `/health` → `cohort.test_senders` = `{listed, rejected_entries, seen}`. A typo is COUNTED as rejected, and an entry
  that is really a participant would show up there too: **check `seen` equals the number of phones you own.**
- Adding the key needs a redeploy (the secret is read at container start).

---

## ⛔ ALERTING IS A DEAD-MAN'S SWITCH (healthchecks.io) — NO PARTICIPANT IS RECRUITED UNTIL A TEST ALERT HAS BEEN SEEN TO ARRIVE

**Mechanism (2026-11-13, replaces the SMTP design; the SMTP code is kept, unused).** `poll_bridge_status` runs every 2 minutes and pings
`HEALTHCHECK_PING_URL` (a key in the `chike-whatsapp` secret) when the bridge is healthy, and `<url>/fail` when it detects a problem:
a disconnect that repeats twice, two lease holders (at once), or sends stuck past the ceiling with NO receipt for any message. The check
(7-minute period, 5-minute grace, email to the founder) emails on a fail ping AND when pings stop — which also covers Modal's scheduler
dying. One non-connected reading sends nothing (not green, not red). A recipient whose phone is merely off is not a page.

- **The URL is a credential** (whoever holds it can mark the check healthy). It is never logged, returned, or shown in `/health`.
- **`/health` → `bridge.alerting.configured: true` only proves the key is set.** `alerting.last_ping` shows whether the last ping was
  accepted. **Delivery is proven only by firing a test:** `POST <alert_test url>?token=<ADMIN_TOKEN>&kind=fail` sends one `/fail` ping
  marked as a test; `kind=ok` sends a normal ping. **The hold is resolved only when the founder has seen the email arrive.** The next
  healthy poll (≤ 2 min) turns the check green again by itself.
- Pre-flight gate 3b refuses (after the hold) when the key is absent, and WARNS when it is set but the last ping failed.
- The hold row is `bridge alerting gate (pre-flight 3b: HEALTHCHECK_PING_URL)` in `eval/controls/audit_control_fires.py` (expires 2026-11-25).

## Before a demo, and after any deploy: pre-warm, then the end-to-end check (founder, 2026-12-04)

**Pre-warm everything (one line):**
`python scripts/post_deploy_warm.py > warm.txt 2>&1` then `type warm.txt` (PowerShell: `Get-Content warm.txt`).
**Never pipe it** (`| tail` etc.): the shell reports the LAST command's exit code, so a run that did not settle once read as success. It wakes chike-core and chike-inference and prints, per app, the build and how long the start took (a plain core start has measured 98-152 s).

**What the webhook does on its own (since build `a69d0b2`):** when a question arrives it wakes chike-inference AND chike-core together, so the two cold starts overlap instead of adding up (observed before: ~195 s = inference ~35 s, then core ~109 s, because core is only called by inference; expected now: ~130 s, **not yet measured**). Pre-warming before a demo is still the way to avoid any wait.

**The end-to-end check (R45), after any deploy that touches the answer path:** `python scripts/post_deploy_webhook_check.py`. It runs inside Modal with the Secret attached (the token and the test phone never leave Modal): it posts "nna wafanyakazi 9 sdl" and a relative follow-up through the REAL webhook, marked check-only (the handler runs the whole pipeline with the sender's real flags, then DISCARDS the draft: nothing queued, pushed, acked or sent), and reads the stored rows. The sender is the number in the Secret key `CHECK_TEST_SENDER` if it is a declared test sender, else the most recent stored draft from one (only the source label is printed). `NOT RUN` (exit 2) is never a pass.
