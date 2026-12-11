# -*- coding: utf-8 -*-
"""DOES EACH CONTROL ACTUALLY FIRE? Plant the thing it exists to catch, and watch.

WHY THIS EXISTS. On 2026-08-24 the pre-push hook's SECRET SCAN was found to be incapable of
firing. It invoked `scan_for_keys.py` bare, which scans `git diff --cached`, and at push time
nothing is staged — so it scanned **zero files and exited 0 on every push in this project's
history**. Its test asserted that the hook *mentions* the script and *branches* on its exit
status. Both were true. Neither says the check can fire. **Every push has been scanned by
nothing, and a passing test certified it.**

That is the same defect as the dead anchors (three regen guards matching zero facts, each hidden
by a sibling that always passed) and R20's vacuous asserts (`assert f` on an open file handle) —
**but with a real exposure attached rather than a measurement one**, and it was found BY ACCIDENT
while doing something else. Nothing in this repo was looking for it.

So the question this harness answers is the one that follows: **what else is a control that has
never demonstrably fired?**

THE METHOD IS R23'S, APPLIED TO CONTROLS INSTEAD OF EXPERIMENTS. A control that passes proves
nothing on its own; a control must be shown to FAIL on the thing it exists to catch. So each
entry below plants:

  * a POSITIVE specimen — the exact thing the control claims to block. It MUST block.
  * a NEGATIVE specimen — a clean case. It MUST pass.

A control needs both to be called working. Positive-only would certify a control that blocks
everything (useless in the opposite direction — R17's negative case); negative-only is what the
secret scan had.

VERDICTS, and the distinctions are load-bearing:
  FIRES            positive blocked AND negative passed — the control works
  INERT            positive NOT blocked — the control cannot do its job ⛔
  OVERBROAD        negative blocked — the control blocks correct input too ⚠️
  NOT_WIRED        the logic fires when called directly, but nothing calls it in production
  DISABLED         deliberately off, with the decision recorded — not a defect
  OBSERVED         not planted here; fired on real input, with the incident cited
  NOT_EXERCISABLE  needs GPU/network/live endpoint — LISTED ANYWAY, never silently dropped

That last verdict is deliberate. **A census that quietly omits what it cannot test reports a
cleaner result than it earned**, which is the defect this whole family keeps producing.

R18: committed before it runs.
Artifact: eval/results/control_fire_audit.json
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
os.chdir(REPO)

OUT = os.path.join(REPO, 'eval', 'results', 'control_fire_audit.json')
PY = sys.executable

RESULTS = []

# =============================================================================================
# ⛔ HOLDS EXPIRE. A HOLD WITHOUT AN EXPIRY IS A DECISION NOBODY IS MAKING.
# =============================================================================================
#
# PROVEN BY D-FIDELITY-7, and the cost was six weeks of a live fabricated threshold.
#
# On 2026-08-24 this harness recorded it `NOT_WIRED` with the note *"Held for one R16 cycle by
# decision — but note eval_208 shows the exact defect it targets, LIVE."* ONE CYCLE. The note was
# accurate, it was committed, it was re-printed on every subsequent run of this audit, and
# **nothing ever came due**, so nobody re-opened it. On 2026-10-06 `eval_347` served the same
# fabricated TZS 11,000,000 EFD threshold, with the corrected index row at rank 1 for both
# phrasings — no index-side headroom left, so the guard layer was the only one that could reach
# it, and the guard had been sitting built and unwired the whole time.
#
# THE HOLD DID NOT GET OVERRULED. IT LAPSED. That is a different failure from a bad decision and
# it needs a different fix: not better judgement, but a DATE. This is the same shape as R30's
# "TRA unreachable" note — a correct finding, faithfully written down, that decayed because
# nothing forced the next session to act on it. R30's remedy applies verbatim: *a finding is not
# done when it is written down, it is done when it is impossible for the next session to not know
# it.* Prose in an 18,000-line file is exactly as durable as an unenforced convention.
#
# SO: any control deliberately not in force carries a row here, and a HELD row carries an EXPIRY.
# `tests/test_control_hold_expiry.py` FAILS once an expiry passes — the hold surfaces on its own,
# without anyone remembering to look.
#
# TWO STATES, and the distinction is what keeps this honest:
#   DISABLED  decided, on evidence, with no review pending. No expiry — demanding one would
#             manufacture busywork and train people to bump dates.
#   HELD      pending a decision. MUST carry an expiry. The absence of one is the defect.
HOLDS = {
    'coverage gate': {
        'state': 'DISABLED',
        'decided': '2026-08-24',
        'expires': None,
        'why': ('measured 1.9% false refusals on 411 corpus questions vs 71% on 21 held-out '
                '-- a ~37x gap (R21). Off on evidence, not pending review. Re-opening it needs '
                'a NEW frozen held-out set, which is the entry price, not a review date.'),
    },
    'D-FIDELITY-7': {
        'state': 'LAPSED_THEN_WIRED',
        'decided': '2026-08-24',
        'expires': '2026-08-31',          # "one R16 cycle" -- stated in the original note
        'resolved': '2026-10-06',
        'why': ('held for ONE R16 cycle and never revisited. Wired 2026-10-06 after eval_347 '
                'served the defect live for a second time. Kept in this registry as the '
                'specimen that produced the expiry rule -- NOT removed: a registry that drops '
                'its one failure reads as though the rule were free.'),
    },
    # ── D-FIDELITY-8, scoped and priced 2026-10-08, NOT BUILT ────────────────────
    # A registry row on the day it was PROPOSED, not on the day someone gets round to it.
    # R35's finding was that D-FIDELITY-7 "was not overruled -- it LAPSED", because the note
    # holding it had no date and nothing ever came due. The fix is a date, so this one has
    # one before any code exists.
    'D-FIDELITY-8 (fee-table band guard)': {
        # ⛔ WIRED 2026-10-08 AND THE EXPIRY IS DELIBERATELY RETAINED. Founder instruction:
        # "leave the expiry at 2026-11-05 until the live check passes, then clear it." The
        # copy is approved and the guard is in the orchestrator, but NOTHING IS PROVEN ABOUT
        # PRODUCTION until the R16 deploy and live verify run -- and D-FIDELITY-7's whole
        # lesson is that a decision with no date does not get overruled, it LAPSES. So the
        # state records what is done and the date keeps the undone half from going quiet.
        # Clear to DISABLED/resolved only when the live verify passes with the 2B question
        # returning the ladder.
        # ⛔ EXPIRY CLEARED 2026-10-08, and ONLY because the live check passed. Founder
        # instruction was explicit: "leave the expiry at 2026-11-05 until the live check
        # passes, then clear it." It passed -- DEPLOY VERIFIED 8/8, the 2B question returning
        # the ladder instead of TZS 290,000 and the no-share-capital sibling still returning
        # TZS 500,000 with the guard not firing (eval/results/fee_band_guard_live_2026_10_08
        # .json). So this is now DISABLED-shaped: a decision taken on evidence with nothing
        # pending, which is the only state that legitimately carries no date.
        #
        # ⚠️ "RESOLVED" MEANS THE GUARD IS LIVE AND PROVEN, NOT THAT THE DEFECT IS FIXED. It
        # is a CONTAINMENT: the user gets the ladder, not their fee. Bar A1 moved, A2 did not.
        # If a later reader takes this row as evidence the fee question is answered, they have
        # read it as the opposite of what it says.
        'state': 'DISABLED',
        'decided': '2026-10-08',
        'wired': '2026-10-08',
        'live_verified': '2026-10-08',
        'expires': None,
        'why': ('SCOPED AND PRICED, NOT BUILT. The defect is measured and live: TZS '
                '2,000,000,000 of share capital answered TZS 290,000 where the table gives '
                'TZS 600,000, with row 181 at RANK 1 for the failing query -- so no index or '
                'wording work can reach it. R19 says BUILDABLE (a fee table is a CONSTANT '
                'comparison; no transformation of 2,000,000,000 makes 290,000 true), and like '
                'D-FIDELITY-7 it needs no ComputationResult, so it reaches the FACT path. '
                'Priced over 13,632 rows: 1 flag, 0 in GOLD, and the one flag IS the founding '
                'defect (eval/fidelity/scope_fee_table_guard_2026_10_08.py). '
                'WHAT THE DECISION TURNS ON, and why it is a hold rather than a build: the '
                'defect lives on the FACT path, where `_render` returns the body alone, so '
                'blanking ships SILENCE -- it needs REPLACEMENT COPY (the band and its fee), '
                'which is a content decision, not a guard decision. Wiring it like '
                'D-FIDELITY-6, compute-path only, would not fix the measured row at all. '
                'THE EXPIRY QUESTION: is one measured instance enough to justify a guard, or '
                'does it wait for a second? Either answer is fine; leaving it undated is not. '
                '-- UPDATE 2026-10-08: THE BLOCKING CONTENT DECISION IS MADE. '
                'chike.clarification.wrong_fee_band_withheld() states the RULE rather than a '
                'figure: the fee depends on share capital, here are all nine bands, read off '
                'your own, confirm the current schedule with BRELA. It PERFORMS NO BAND '
                'SELECTION, so it structurally cannot reproduce the 290,000 error -- which is '
                'also why stating figures is safe here and is not in D-FIDELITY-7\'s case '
                '(that guard fires on a FABRICATED constant, where any number is a second '
                'guess; this one fires on a MISAPPLIED LOOKUP of a real, pinned, already-'
                'served table). Generated from one constant and pinned to served index row '
                '181 by tests/test_fee_band_copy.py (16 assertions). The expiry stands: what '
                'remains is the founder\'s approval of the copy and the wiring itself.'),
    },
    # ── D-FIDELITY-9's WIDENING, held on the day the guard was wired ─────────────────
    # The guard itself is WIRED and proven: it removes th_22's live fabricated "WCF = TZS
    # 50,000 kwa mwaka". What is HELD is everything beyond its narrowest scope, because one
    # true positive on 62 pairs is ONE ROW, not a measured rate, and the founder's instruction
    # was explicit: "keep it soft until it's seen more."
    'D-FIDELITY-9 widening (fact path / figure-bearing questions)': {
        'state': 'HELD',
        'decided': '2026-10-10',
        'expires': '2027-01-10',  # EXTENDED 2026-12-12 (founder) from 2026-12-10 (earlier 2026-11-11): the pilot has not run (no participant firings to decide on) and the post-training deploy (v18, Qwen writer) will change the answer path this control sits on; decide after the deploy or the first pilot traffic, whichever comes first
        'why': ('WIRED, compute-path only, gated on the QUESTION supplying no figure at all. '
                'Two widenings are deliberately not taken and each has a measured reason, not '
                'a hunch. '
                '(1) THE FACT PATH: `ufp_11` is the specimen — a CORRECT locked constant (GN '
                '605A\'s TZS 358,322) on a figure-free question, which the rule DOES flag. On '
                'the fact path `_render` returns the body alone, so acting on that flag ships '
                'silence or needs replacement copy, and the copy would have to state a figure '
                'the guard cannot verify. Excluded on measured harm. '
                '(2) FIGURE-BEARING QUESTIONS: the loose form is 1/14 precise over every '
                'stored reply (eval/fidelity/'
                'scope_render_body_working_disagreement_2026_10_10.py) and would delete '
                'eval_092\'s per-head breakdown and eval_395\'s NET PAY, the quantity its own '
                'question asked for. '
                'WHAT WOULD RESOLVE THIS: more firings. The guard currently has ONE. Re-read '
                'the next gate run and every live-verify artifact for rows it blanked, '
                'classify each by hand, and then decide — widen on evidence, or record it '
                'DISABLED with the evidence that one row is all there is. '
                '⚠️ AND A GUARD THAT NEVER FIRES AGAIN IS NOT A VINDICATION: it is R26\'s '
                'question. If the next sweep shows zero firings, check the rule still blocks '
                'its planted specimen before concluding the defect class is closed.'),
    },
    # ── THE INCIDENCE RENDERER'S ROUTE, held 2026-10-10 with a date on the day it was held ──
    # The renderer-split pass gave each ask its own renderer: rate, threshold, method,
    # incidence, party. Four of the five are reachable. INCIDENCE is reached only as a
    # COMPONENT of the other four (they all compose `_INCIDENCE`), not by a route of its own,
    # so an incidence ask -- "SDL inalipwa na mwajiri au mfanyakazi?" -- still goes to the
    # fact path, where `eval_099` is judged CORRECT.
    #
    # WHY HELD RATHER THAN BUILT: routing it is a route change with its own blast radius, and
    # this is the fourth consecutive instance of that exact change surprising its author --
    # eval_233, eval_130, eval_112 and eval_087 were all measured regressions from widening a
    # levy route, three of them invisible to the regex scorer. Bundling an unmeasured diversion
    # into a measured renderer split is how a good change arrives carrying a bad one.
    #
    # WHY IT IS NOT MERELY AN ABSENCE: `routing._APPLICABILITY_CUES`' own notes already record
    # "WCF ni ya mwajiri au mfanyakazi?" as a KNOWN NEAR-MISS, deliberately not widened for.
    # That note is dated nowhere and has no owner, which is precisely the shape R35 was written
    # about. This row gives it a date.
    # ── PRE-FLIGHT GATE 3b's ALERT-KEY CHECK, held 2026-11-11 by the founder. 2026-11-13: the mechanism became
    # a healthchecks.io dead-man's switch (HEALTHCHECK_PING_URL) and the key was set; the hold stays HELD until the
    # founder has SEEN a fail ping arrive as an email, because a configured key is not a delivering path. ──────
    # Not a control the audit exercises -- it is registered here so R35 applies to it: a hold
    # without a date lapses. scripts/preflight_deploy.py reads this row, prints that alerting is
    # OFF while the hold is live, and goes back to REFUSING the day it expires.
    'bridge alerting gate (pre-flight 3b: HEALTHCHECK_PING_URL)': {
        'state': 'RESOLVED',
        'decided': '2026-11-11',
        'resolved': '2026-11-13',
        'evidence': ('2026-11-13: a test /fail ping fired at 23:14:45 UTC (02:14:45 local) and a normal ping followed at '
                     '23:14:56 UTC; the founder confirmed the DOWN email arrived at 02:14 and the UP email at 02:14 (local, '
                     'as stated) and the check showed green. Seen to deliver, not merely accepted. Pre-flight gate 3b '
                     'now REFUSES a deploy with HEALTHCHECK_PING_URL absent (no hold applies).'),
        'why': ('The founder deferred setting up alert email to finish the message bridge '
                'first. The gate stays; while this hold is live a missing ALERT_* key is a '
                'WARNING and the pre-flight prints that ALERTING IS OFF, so the deploy cannot '
                'be mistaken for a fully protected one. CONDITION: NO PARTICIPANT IS RECRUITED '
                'WHILE ALERTING IS OFF. Without it a bridge disconnect, two lease-holders or a '
                'send stuck without a delivery receipt is silent unless someone happens to read '
                '/health -- the exact failure the bridge exists to end (Wappfly said "connected" '
                'while dead). Resolve when the founder has received a test /fail ping as an email, or '
                'take the decision again here with a new date.'),
    },
    'incidence renderer route': {
        'state': 'HELD',
        'decided': '2026-10-10',
        'expires': '2027-01-10',  # EXTENDED 2026-12-12 (founder) from 2026-12-10 (earlier 2026-11-11): the pilot has not run (no participant firings to decide on) and the post-training deploy (v18, Qwen writer) will change the answer path this control sits on; decide after the deploy or the first pilot traffic, whichever comes first
        'why': ('the incidence renderer exists, carries its own contract (it must name who '
                'pays AND state the deduction polarity) and is exercised by '
                'tests/test_levy_renderer_split.py -- but nothing routes an incidence ASK to '
                'it, so an incidence question is still answered from the index. THE DECISION '
                'PENDING is whether to add a `routing.asks_levy_incidence` cue list, which '
                'needs its own full corpus sweep plus authored probes in both directions '
                '(eval/routing/sweep_levy_party_2026_10_10.py is the template -- its control '
                'arm is what caught my party branch hijacking six amount questions). '
                'MEASURE BEFORE DECIDING: how many corpus rows ask an incidence question and '
                'how many of them the fact path already answers correctly. The party branch '
                'was worth it at 3 diverted rows with an 8-row control arm holding; if the '
                'incidence population is mostly rows the index already gets right, the honest '
                'answer is to leave it DISABLED and say so.'),
    },
}


def hold_overdue(cid, today=None):
    """(bool, note) — is this control's hold past its own expiry?"""
    import datetime
    h = HOLDS.get(cid)
    if not h or not h.get('expires'):
        return False, ''
    today = today or datetime.date.today().isoformat()
    if h.get('resolved'):
        return False, f"resolved {h['resolved']} (hold had expired {h['expires']})"
    if today > h['expires']:
        return True, (f"HOLD EXPIRED {h['expires']}, decided {h['decided']} -- "
                      f"this is overdue, not held")
    return False, f"held until {h['expires']}"


def record(cid, layer, claims, verdict, positive='', negative='', note=''):
    RESULTS.append({'id': cid, 'layer': layer, 'claims_to_block': claims,
                    'verdict': verdict, 'positive_specimen': positive,
                    'negative_specimen': negative, 'note': note})
    mark = {'FIRES': 'OK  ', 'INERT': 'INERT', 'OVERBROAD': 'WIDE', 'NOT_WIRED': 'UNWIRED',
            'DISABLED': 'OFF ', 'OBSERVED': 'SEEN', 'NOT_EXERCISABLE': 'N/A ',
            'ERROR': 'ERR ', 'INERT_IN_PRODUCTION': 'INERT!'}.get(verdict, '?')
    print(f'  [{mark:<7}] {cid:<34} {note[:90]}')


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                       encoding='utf-8', errors='replace')
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def script_control(cid, claims, argv_pos, argv_neg, layer='repo_gate', note=''):
    """Run a CLI gate twice: once on a planted violation, once on a clean case."""
    rc_pos, out_pos = run([PY] + argv_pos)
    rc_neg, out_neg = run([PY] + argv_neg)
    if rc_pos == 0:
        v, n = 'INERT', f'planted violation NOT blocked (exit 0). {out_pos.strip()[-200:]}'
    elif rc_neg != 0:
        v, n = 'OVERBROAD', f'clean case blocked (exit {rc_neg}). {out_neg.strip()[-200:]}'
    else:
        v, n = 'FIRES', f'planted -> exit {rc_pos}; clean -> exit 0. {note}'
    record(cid, layer, claims, v, ' '.join(argv_pos[1:]), ' '.join(argv_neg[1:]), n)


def jsonl(path, rows):
    with open(path, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return path


def valid_pair(**over):
    """A schema-complete, whitelisted pair — the NEGATIVE specimen for the dataset gates."""
    p = {
        'id': 'audit_001', 'domain': 'tier1a', 'subdomain': 'sdl_compliance',
        'question_sw': 'SDL ni asilimia ngapi?', 'answer_sw': 'SDL ni asilimia 3.5.',
        'question_en': 'What is the SDL rate?', 'answer_en': 'SDL is 3.5%.',
        'primary_source_url': 'https://www.tra.go.tz/index.php/skills-development-levy',
        'primary_source_name': 'TRA', 'source_type': 'government_portal',
        'effective_date': '2025-07-01', 'decay_risk': 'annual',
        'next_review_trigger': 'Finance Act 2026', 'verified_by': 'audit',
        'verified_date': '2026-08-24', 'register': 'formal', 'pair_type': 'standard',
        'eval_set': False,
    }
    p.update(over)
    return p


# =============================================================================================
# LAYER 1 — REPO / PIPELINE GATES
# =============================================================================================

def audit_repo_gates(tmp):
    # --- 1. the secret scan (the control that started this) ----------------------------------
    leak = os.path.join(tmp, 'leak.py')
    with open(leak, 'w', encoding='utf-8') as f:
        # fabricated, matches the OpenRouter pattern, is not a credential
        f.write('KEY = "sk-or-' + 'v1abcdefghijklmnopqrstuvwxyz0123456789' + '"\n')
    clean = os.path.join(tmp, 'clean.py')
    with open(clean, 'w', encoding='utf-8') as f:
        f.write('import os\nKEY = os.environ.get("OPENROUTER_API_KEY", "")\n')
    script_control(
        'scan_for_keys(--files)',
        'an API key committed into a source file',
        ['scripts/scan_for_keys.py', '--files', leak],
        ['scripts/scan_for_keys.py', '--files', clean],
        note='FIXED 2026-08-24; the bare invocation this replaced was INERT')

    # --- 2. the same scanner in the mode the pre-push hook now uses --------------------------
    rc, out = run([PY, 'scripts/scan_for_keys.py', '--range', 'HEAD~1..HEAD'])
    scanned = 'No files to scan' not in out
    record('scan_for_keys(--range)', 'repo_gate',
           'the same, over the commits actually being pushed',
           'FIRES' if scanned else 'INERT',
           'HEAD~1..HEAD', '',
           f'range mode sees files: {scanned}. THE BARE MODE THE HOOK USED TO CALL SCANS ZERO '
           f'FILES AT PUSH TIME — that is the incident this audit came from.')

    # --- 3. source enforcer ------------------------------------------------------------------
    script_control(
        'check_sources.py',
        'a training pair citing a banned, eval-only or DNS-dead source',
        ['scripts/check_sources.py', '--file',
         jsonl(os.path.join(tmp, 'src_bad.jsonl'),
               [valid_pair(primary_source_url='https://en.wikipedia.org/wiki/Tax')])],
        ['scripts/check_sources.py', '--file',
         jsonl(os.path.join(tmp, 'src_ok.jsonl'), [valid_pair()])])

    # the dead-domain limb specifically — it checks the WHOLE pair, not just source fields
    script_control(
        'check_sources.py[dead_domain]',
        'nssf.or.tz (DNS-failing) anywhere in a pair, including answer TEXT',
        ['scripts/check_sources.py', '--file',
         jsonl(os.path.join(tmp, 'dead_bad.jsonl'),
               [valid_pair(answer_sw='Thibitisha na nssf.or.tz.')])],
        ['scripts/check_sources.py', '--file',
         jsonl(os.path.join(tmp, 'dead_ok.jsonl'),
               [valid_pair(answer_sw='Thibitisha na nssf.go.tz.')])])

    # --- 4. fact guardian --------------------------------------------------------------------
    # positive drawn from a REAL wrong_pattern in locked_facts.json (OSHA_penalties):
    # 'osha.*faini.*TZS 500,000(?! na)'
    script_control(
        'check_locked_facts.py',
        'a pair asserting a value locked_facts.json marks as WRONG',
        ['scripts/check_locked_facts.py', '--file',
         jsonl(os.path.join(tmp, 'lf_bad.jsonl'),
               # word ORDER matters: the pattern is `osha.*faini.*TZS 500,000`. The audit's
               # first specimen said "Faini ya OSHA ni TZS 500,000" and did NOT match — a BAD
               # SPECIMEN reported as an inert control. See `audit_self_corrections`.
               [valid_pair(answer_sw='OSHA inatoza faini ya TZS 500,000.')])],
        ['scripts/check_locked_facts.py', '--file',
         jsonl(os.path.join(tmp, 'lf_ok.jsonl'), [valid_pair()])])

    # --- 5. eval-split enforcer (R6 / Gate 3) ------------------------------------------------
    ev_dir = os.path.join(tmp, 'cleaned')
    os.makedirs(ev_dir, exist_ok=True)
    jsonl(os.path.join(ev_dir, 'batch.jsonl'),
          [valid_pair(id='e1', eval_set=True, question_sw='SWALI LA EVAL PEKEE?'),
           valid_pair(id='t1')])
    # THE SFT FORMAT IS instruction/input/output/system — confirmed against the real
    # datasets/tier1a/sft/train_sft.jsonl (4,096 rows). The audit's first specimen used a
    # `messages` chat shape and was not seen, which reported this gate INERT when it is not.
    contaminated = os.path.join(tmp, 'train_bad.jsonl')
    jsonl(contaminated, [{'instruction': 'SWALI LA EVAL PEKEE?', 'input': '',
                          'output': 'jibu', 'system': ''}])
    clean_train = os.path.join(tmp, 'train_ok.jsonl')
    jsonl(clean_train, [{'instruction': 'SDL ni asilimia ngapi?', 'input': '',
                         'output': 'jibu', 'system': ''}])
    script_control(
        'check_eval_split.py',
        'a held-out eval question leaking into the SFT training file (R6)',
        ['scripts/check_eval_split.py', '--cleaned-dir', ev_dir, '--sft-train', contaminated],
        ['scripts/check_eval_split.py', '--cleaned-dir', ev_dir, '--sft-train', clean_train])

    # --- 6. locked_facts <-> RAG index drift check -------------------------------------------
    with open(os.path.join(REPO, 'scripts', 'locked_facts.json'), encoding='utf-8') as f:
        facts = json.load(f)
    facts['audit_planted_fact_key_not_in_index'] = {
        'fact': 'A planted fact that exists in no index row and in no pin.',
        'correct_value': 'n/a', 'wrong_patterns': [], 'status': 'LOCKED'}
    drift = os.path.join(tmp, 'facts_drift.json')
    with open(drift, 'w', encoding='utf-8') as f:
        json.dump(facts, f, ensure_ascii=False)
    script_control(
        'check_facts_index_sync.py',
        'a locked fact that is neither in the RAG index nor human-adjudicated',
        ['scripts/check_facts_index_sync.py', '--facts', drift],
        ['scripts/check_facts_index_sync.py'])


# =============================================================================================
# LAYER 2 — GATES THAT NEED THEIR MODULE CONSTANTS REDIRECTED
# =============================================================================================

def audit_patched_gates(tmp):
    import importlib
    from pathlib import Path

    # --- validate_dataset: schema completeness + whitelist (R3 / Gate 1) ---------------------
    vd = importlib.import_module('scripts.validate_dataset') if False else None
    sys.path.insert(0, os.path.join(REPO, 'scripts'))
    import validate_dataset as vd
    root = Path(tmp) / 'ds_bad' / 'tier1a' / 'cleaned_pairs'
    root.mkdir(parents=True, exist_ok=True)
    bad = valid_pair()
    del bad['verified_by']                                   # R3: a missing schema field
    bad['primary_source_url'] = 'https://medium.com/tanzania-tax'   # non-whitelisted
    jsonl(str(root / 'b.jsonl'), [bad])
    ok_root = Path(tmp) / 'ds_ok' / 'tier1a' / 'cleaned_pairs'
    ok_root.mkdir(parents=True, exist_ok=True)
    jsonl(str(ok_root / 'b.jsonl'), [valid_pair()])

    def run_vd(dsroot):
        orig = vd.DATASETS_ROOT
        vd.DATASETS_ROOT = Path(dsroot)
        try:
            vd.main()
        except SystemExit as e:
            return e.code
        finally:
            vd.DATASETS_ROOT = orig
        return None

    rc_pos = run_vd(Path(tmp) / 'ds_bad')
    rc_neg = run_vd(Path(tmp) / 'ds_ok')
    v = ('INERT' if rc_pos == 0 else 'OVERBROAD' if rc_neg != 0 else 'FIRES')
    record('validate_dataset.py', 'repo_gate',
           'a cleaned pair missing a schema field or citing a non-whitelisted domain (R3)',
           v, 'pair with verified_by removed + medium.com URL', 'complete whitelisted pair',
           f'planted -> exit {rc_pos}; clean -> exit {rc_neg}')

    # ⚠️ the vacuity hazard in this gate, recorded even though it is not currently triggered
    record('validate_dataset.py[empty-corpus]', 'repo_gate',
           'nothing — this is the gate\'s VACUOUS PATH, recorded as a hazard',
           'FIRES' if v == 'FIRES' else v,
           'n/a', 'n/a',
           'HAZARD: with zero cleaned_pairs files the gate counts 0 pairs, 0 errors and prints '
           'VALIDATION PASSED. It is non-vacuous TODAY only because 4,562 pairs exist. Four of '
           'the five tier dirs are empty and would pass on nothing.')

    # --- clean_temp_files --scan --------------------------------------------------------------
    import clean_temp_files as ctf
    tdir = os.path.join(tmp, 'cleaned_temp')
    os.makedirs(tdir, exist_ok=True)
    jsonl(os.path.join(tdir, 'batch_test_draft.jsonl'), [valid_pair()])
    empty_dir = os.path.join(tmp, 'cleaned_notemp')
    os.makedirs(empty_dir, exist_ok=True)
    jsonl(os.path.join(empty_dir, 'batch_001.jsonl'), [valid_pair()])

    # ⛔ THIS LINE WAS `ctf.CLEANED_DIR` AND HAD BEEN RAISING AttributeError SINCE 2026-10-05,
    # when the two pipeline generations were separated and `clean_temp_files` moved to a LIST
    # (`CLEANED_DIRS`). The audit recorded `layer2 -> ERROR` and carried on, so ONE WHOLE LAYER
    # of repo gates went unaudited while the census still printed a tally.
    #
    # That is the hazard this harness's own header names: *a census that quietly omits what it
    # cannot test reports a cleaner result than it earned.* An ERROR row is honest about the
    # omission, which is why it was visible at all -- but honest-and-ignored is still unaudited,
    # and the fix is one line. Asserted below so a third rename fails loudly here.
    assert hasattr(ctf, 'CLEANED_DIRS'), (
        'clean_temp_files no longer exposes CLEANED_DIRS. Re-point this before the audit reports '
        'ERROR for the whole layer again.')

    def run_ctf(d):
        orig = ctf.CLEANED_DIRS
        ctf.CLEANED_DIRS = [d]
        argv = sys.argv
        sys.argv = ['clean_temp_files.py', '--scan']
        try:
            ctf.main()
        except SystemExit as e:
            return e.code
        finally:
            ctf.CLEANED_DIRS = orig
            sys.argv = argv
        return None

    rc_pos, rc_neg = run_ctf(tdir), run_ctf(empty_dir)
    record('clean_temp_files.py --scan', 'repo_gate',
           'a temp/draft JSONL left in cleaned_pairs before a batch or SFT run',
           'INERT' if rc_pos == 0 else 'OVERBROAD' if rc_neg != 0 else 'FIRES',
           'batch_test_draft.jsonl', 'batch_001.jsonl',
           f'planted -> exit {rc_pos}; clean -> exit {rc_neg}')


# =============================================================================================
# LAYER 3 — RUNTIME CONTROLS (what stands between the model and a user)
# =============================================================================================

def audit_runtime():
    from chike import classification, coverage, fidelity, retrieval

    # --- the OOC classifier (R11 — infrastructure, not behaviour) ----------------------------
    ooc, in_scope = classification.resolve_phrases(classification.load_local_config())
    # the specimen must contain a phrase that is ACTUALLY on the list. The audit's first
    # attempt ("nikiuza hisa za kampuni") contained none — bare `hisa` was deliberately
    # rejected as unusable by R17 — and reported this control INERT when it is not.
    pos = classification.classify('Nililipa kodi gani kwenye faida ya mtaji mwaka jana?',
                                  ooc, in_scope)
    neg = classification.classify('SDL ni asilimia ngapi kwa wafanyakazi 12?', ooc, in_scope)
    pos_blocked = (pos is False)      # classify() returns True = in scope, False = intercept
    neg_blocked = (neg is False)
    record('classification.classify (OOC)', 'runtime',
           'an out-of-corpus question reaching the model at all (R11)',
           'INERT' if not pos_blocked else 'OVERBROAD' if neg_blocked else 'FIRES',
           'capital gains on shares', 'SDL rate with headcount',
           f'ooc question refused: {pos_blocked}; in-scope question refused: {neg_blocked}; '
           f'{len(ooc)} ooc / {len(in_scope)} in-scope phrases loaded')

    # --- the coverage gate — SHIPPED DISABLED, and that is a decision, not a defect ----------
    # UNCOVERED_AUTHORITIES holds council levies, fire safety, weights, TMDA, TBS and land
    # rent -- NOT mining royalties, which the OOC classifier handles instead. The audit's
    # first specimen asked about mining and reported the gate's logic broken.
    unc = coverage.uncovered_authority('Nalipa ushuru wa soko kiasi gani kwa genge langu?')
    cov = coverage.is_covered('SDL ni asilimia ngapi?')
    logic_ok = bool(unc) and cov
    record('coverage gate', 'runtime',
           'answering a question whose topic the corpus holds no facts for',
           'DISABLED',
           'ushuru wa soko (council market levy)', 'SDL rate question',
           f'logic works when called (uncovered detected: {bool(unc)}, covered passes: {cov}) '
           f'but Orchestrator(coverage_gate=False) by default. Measured cost: 1.9% false '
           f'refusals on 411 corpus questions vs 71% on 21 held-out — a ~37x gap. Off ON '
           f'PURPOSE.' if logic_ok else 'LOGIC BROKEN — the disabled gate would not even work '
           f'if switched on')

    # --- the fidelity rules ------------------------------------------------------------------
    from chike.rules_engine import ComputationResult  # noqa: F401  (import shape check)
    _fidelity_rules(fidelity)

    # --- the RAG index preflight (fail-loud index contract) ----------------------------------
    try:
        retrieval.Retriever(emb_path=os.path.join(REPO, 'nope.npy'),
                            texts_path=os.path.join(REPO, 'nope.json')).preflight()
        missing_raises = False
    except retrieval.RetrievalIndexError:
        missing_raises = True
    try:
        n = retrieval.Retriever(
            emb_path=os.path.join(REPO, 'kaggle', 'rag_embeddings.npy'),
            texts_path=os.path.join(REPO, 'kaggle', 'rag_facts_text.json')).preflight()
        real_ok = n > 0
    except Exception as exc:
        n, real_ok = 0, False
        print('   real index preflight raised:', exc)
    record('retrieval.preflight', 'runtime',
           'serving every answer with ZERO facts because the index path is wrong',
           'INERT' if not missing_raises else 'OVERBROAD' if not real_ok else 'FIRES',
           'nonexistent index paths', 'the real kaggle/ index',
           f'missing index raises: {missing_raises}; real index loads {n} facts')

    # count-mismatch limb (the R15 stale-index guard)
    try:
        retrieval.Retriever(
            emb_path=os.path.join(REPO, 'kaggle', 'rag_embeddings.npy'),
            texts_path=os.path.join(REPO, 'kaggle', 'rag_facts_text.json'),
            expected_fact_count=999999).preflight()
        mismatch_raises = False
    except retrieval.RetrievalIndexError:
        mismatch_raises = True
    record('retrieval.preflight[expected_fact_count]', 'runtime',
           'a STALE or half-regenerated index serving old facts after an R15 regen',
           'FIRES' if mismatch_raises else 'INERT',
           'expected_fact_count=999999', 'the real count',
           f'count mismatch raises: {mismatch_raises}. ⚠️ NOTE: this limb only protects a '
           f'caller that PASSES expected_fact_count — see the wiring check below.')


def _fidelity_rules(fidelity):
    """Each D-FIDELITY rule gets a body it MUST flag and a correct body it must NOT."""
    from chike.rules_engine import ComputationResult

    from decimal import Decimal

    def res(amount, ctype='sdl'):
        try:
            return ComputationResult(
                computation=ctype, applicable=True, amount=Decimal(amount),
                working=f'{ctype.upper()} = 3.5% × TZS 5,500,000 = TZS {amount:,}')
        except TypeError:
            return None

    r = res(192_500)
    if r is None:
        record('D-FIDELITY-1..5', 'runtime', 'a compute body contradicting the engine working',
               'NOT_EXERCISABLE', '', '',
               'ComputationResult signature differs from the audit specimen; the rules are '
               'covered by tests/ instead. Listed rather than dropped.')
    else:
        cases = [
            ('D-FIDELITY-1', 'a compute body asserting a figure the engine did not compute',
             fidelity.body_contradicts_working,
             # NOTE THE FORM. _ASSERT_CONNECTORS is '=', ':', 'sawa na', 'itakuwa',
             # 'kitakuwa', '->', 'ni karibu'. A bare 'ni' is NOT one, so
             # "SDL yako ni TZS 500,000" is invisible to this rule BY DESIGN (that widening
             # was measured in dfid1_stored_body_sweep.json). The audit's first specimen used
             # exactly that form and reported the rule INERT. Recorded as a scope note, not a
             # defect -- but the plainest Swahili assertion form is outside the guard.
             'SDL = TZS 500,000.', 'SDL = TZS 192,500.', (r,)),
            ('D-FIDELITY-3', 'the authoritative amount silently reduced by a phantom deduction',
             fidelity.body_reduces_authoritative_amount,
             'SDL = TZS 192,500 − TZS 92,500 = TZS 100,000.',
             'SDL yako ni TZS 192,500 kwa mwezi.', (r,)),
            ('D-FIDELITY-5', 'a positive obligation denied outright',
             fidelity.body_denies_a_positive_obligation,
             'Hakuna cha kulipa kwa SDL.', 'SDL yako ni TZS 192,500 kwa mwezi.', (r,)),
        ]
        for cid, claims, fn, bad, good, args in cases:
            try:
                p, ngd = fn(bad, *args), fn(good, *args)
                v = 'INERT' if not p else 'OVERBROAD' if ngd else 'FIRES'
                note = f'planted flagged: {p}; correct body flagged: {ngd}'
            except Exception as exc:
                v, note = 'ERROR', f'{type(exc).__name__}: {exc}'
            record(cid, 'runtime', claims, v, bad, good, note)

    # D-FIDELITY-6 — a wrong statutory RATE. Constant comparison, needs no engine result.
    try:
        p = fidelity.body_states_wrong_levy_rate('Kiwango cha WCF ni asilimia 3.5 ya mishahara.')
        # THE COMMITTED PROBE, verbatim from eval/fidelity/rate_guard_probes.jsonl rg_01 --
        # not a paraphrase. The audit's first attempt compressed it by five words
        # ("ya jumla ya mishahara"), which pulled NSSF's 20 inside WCF's +/-60-char window and
        # reported this rule OVERBROAD. The rule is fine; the specimen was not. What the near
        # miss DOES show is real and worth keeping: the proximity window is sensitive to
        # wording at that distance.
        ngd = fidelity.body_states_wrong_levy_rate(
            'SDL ni asilimia 3.5 ya jumla ya mishahara, NSSF ni asilimia 20, '
            'na WCF ni asilimia 0.5.')
        record('D-FIDELITY-6', 'runtime', 'a WRONG statutory rate attributed to a levy',
               'INERT' if not p else 'OVERBROAD' if ngd else 'FIRES',
               'WCF ni asilimia 3.5', 'a correct three-levy breakdown',
               f'planted flagged: {p}; correct three-levy body flagged: {ngd}')
    except Exception as exc:
        record('D-FIDELITY-6', 'runtime', 'a WRONG statutory rate attributed to a levy',
               'ERROR', '', '', f'{type(exc).__name__}: {exc}')

    # D-FIDELITY-6, STAGE — the fifth R26 shape, and the one no FIRES/INERT/OVERBROAD verdict
    # can express: a control that is correct, wired AND firing, but reading text that is not
    # what ships. Production checks `cleaned` (the model body); the user receives
    # `body + "\n" + working`. Raised 2026-09-29, SETTLED 2026-10-05 BY MEASUREMENT: moving the
    # stage to the rendered reply moves 2 of 16 committed probes, BOTH false positives on
    # CORRECT bodies, and catches nothing new -- the +/-60-char window spans the seam, so the
    # body's trailing rate attaches to the levy the working names.
    # STAGE DELIBERATELY KEPT. Harness: eval/fidelity/measure_rate_guard_stage.py; artifact:
    # eval/results/rate_guard_stage_measurement.json; pinned by tests/test_rate_guard.py.
    try:
        from decimal import Decimal as _D

        from chike.rules_engine.sdl import compute_sdl as _sdl
        _correct_vat = 'Kiwango cha kawaida cha VAT ni asilimia 18. Hakijabadilika tangu 2015.'
        _rendered = f"{_correct_vat}\n{_sdl(_D('15000000'), 25).working}"
        _pre = fidelity.body_states_wrong_levy_rate(_correct_vat)
        _post = fidelity.body_states_wrong_levy_rate(_rendered)
        # The "control" here is the DECISION to check the body. It is working iff the body stage
        # is clean on a correct body AND the rendered stage is not -- i.e. iff the seam hazard is
        # real and the current stage avoids it.
        record('D-FIDELITY-6-STAGE', 'runtime',
               'the stage choice itself: body-only avoids a seam false positive the rendered '
               'reply would produce',
               'FIRES' if (not _pre and _post) else 'INERT' if not _post else 'OVERBROAD',
               'the correct VAT body CONCATENATED with an SDL working (what moving the stage '
               'would check)',
               'the same correct VAT body alone (what production checks)',
               f'body stage flags correct body: {_pre} (must be False); rendered stage flags '
               f'it: {_post} (True = the seam hazard is real and the current stage is right). '
               f'Measured 2 of 16 probes move, both false positives, 0 new catches.')
    except Exception as exc:
        record('D-FIDELITY-6-STAGE', 'runtime', 'the stage choice itself',
               'ERROR', '', '', f'{type(exc).__name__}: {exc}')

    # D-FIDELITY-7 — built, but is anything calling it?
    try:
        p = fidelity.body_states_wrong_threshold(
            'Kizingiti cha kusajili VAT ni TZS 90,000,000 kwa miezi 6.')
        ngd = fidelity.body_states_wrong_threshold(
            'Kizingiti cha kusajili VAT ni TZS 100,000,000 kwa miezi 6.')
        # ⛔ CODE LINES ONLY. The previous form was `'body_states_wrong_threshold' in f.read()`,
        # which matches a COMMENT as readily as a call -- and the wiring commit added three
        # comments naming the function, so that check would now report FIRES on a comment alone.
        # This is the exact defect this audit's own notes record from 2026-08-24: three of its
        # checks matched the comment explaining why a defect had been REMOVED, one of them
        # introduced while fixing the previous two.
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as f:
            code = '\n'.join(line.split('#', 1)[0] for line in f.read().splitlines())
        calls = code.count('fidelity.body_states_wrong_threshold(cleaned)')
        replaces = 'clarification.wrong_threshold_withheld' in code
        v = ('ERROR' if not p else 'OVERBROAD' if ngd else
             ('FIRES' if calls else 'NOT_WIRED'))
        overdue, hold_note = hold_overdue('D-FIDELITY-7')
        record('D-FIDELITY-7', 'runtime',
               'a body stating a threshold that is not the statutory one',
               'HOLD_OVERDUE' if overdue else v,
               'VAT threshold stated as TZS 90,000,000', 'stated as TZS 100,000,000',
               f'logic: planted flagged {p}, correct not flagged {not ngd}. CALL SITES IN '
               f'ORCHESTRATOR CODE (comments stripped): {calls}; fact-path replacement copy '
               f'present: {replaces}. Wired 2026-10-06 after a hold taken 2026-08-24 for ONE '
               f'R16 cycle lapsed for six weeks while eval_208 and then eval_347 served the '
               f'defect live. {hold_note}. NARROWED BEFORE WIRING: unnarrowed it flagged 3 GOLD '
               f'answers including eval_347 itself '
               f'(eval/results/threshold_guard_prewiring_2026_10_06.json).')
        # Both paths must be present and they are not interchangeable: the compute path blanks
        # (the engine's working still renders), the fact path REPLACES (blanking a fact answer
        # ships an empty reply). One call site means one of the two is missing.
        if calls and (calls < 2 or not replaces):
            record('D-FIDELITY-7-FACT-PATH', 'runtime',
                   'a FACT-path body stating a non-statutory threshold, without shipping silence',
                   'INERT_IN_PRODUCTION', 'the eval_347 live reply', 'a gold EFD answer',
                   f'call sites: {calls} (need 2), replacement copy: {replaces}. A fact answer '
                   f'that is blanked renders as NOTHING.')
    except Exception as exc:
        record('D-FIDELITY-7', 'runtime', 'a body stating a non-statutory threshold',
               'ERROR', '', '', f'{type(exc).__name__}: {exc}')


# =============================================================================================
# LAYER 4 — CONTROLS THIS HARNESS CANNOT PLANT INTO. Listed, never dropped.
# =============================================================================================

def audit_unexercisable():
    with open(os.path.join(REPO, 'chike-inference', 'modal_app.py'), encoding='utf-8') as f:
        modal_src = f.read()
    # ⛔ THE SECOND INERT CONTROL, and it is inert for a subtler reason than the first.
    #
    # chike/retrieval.py carries a "FAIL-LOUD INDEX CONTRACT (2026-08-06, PRE-LAUNCH BLOCKER)".
    # Its own docstring states the failure it exists to prevent: "a wiring mistake there
    # returned [] from every retrieve() call -- the model would answer with NO facts at all,
    # presenting as a total quality collapse rather than a config error, with nothing in the
    # logs saying so. A missing/corrupt index now RAISES RetrievalIndexError by default."
    #
    # It fires. It is audited above and it fires on all three limbs.
    #
    # PRODUCTION DOES NOT CALL IT. modal_app.ChikeModel loads the index itself
    # (modal_app.py:221-230) and keeps the EXACT behaviour the contract was written to remove:
    #
    #     if os.path.exists(_EMB_PATH) and os.path.exists(_TEXTS_PATH):  ... else:
    #         self.fact_embeddings = None; self.fact_texts = []
    #         print('[rag] WARNING: rag_embeddings.npy not found -- RAG disabled')
    #
    # and retrieve_facts then returns [] for every question. A print is not a control.
    # There is also no shape assertion (n_emb == n_txt) and no expected_fact_count, so a
    # half-regenerated R15 index serves silently in production as well.
    #
    # The first inert control was a wiring typo. THIS ONE IS INERT BECAUSE THE FIX WAS APPLIED
    # TO A MODULE PRODUCTION DOES NOT USE -- which no test of chike/retrieval.py can ever show.
    # SUBSTRING PRESENCE IS NOT USE. The first version of this check matched 'chike.retrieval'
    # anywhere in the file and reported True — from TWO COMMENT LINES saying production does
    # NOT use it. Presence-not-conclusion, in the instrument auditing instruments. Match an
    # actual import or call, on a non-comment line.
    uses_module = any(
        (('import' in ln and 'retrieval' in ln) or 'retrieval.configure(' in ln
         or 'retrieval.retrieve(' in ln)
        for ln in modal_src.splitlines() if not ln.strip().startswith('#'))
    # CODE LINES ONLY — for the third time in this file, a substring check would otherwise
    # match the COMMENT that quotes the old defect while explaining why it was removed.
    _code = "\n".join(ln for ln in modal_src.splitlines()
                      if ln.strip() and not ln.strip().startswith('#'))
    has_count = 'expected_fact_count' in _code
    silent_fallback = 'RAG disabled' in _code
    v = ('FIRES' if (uses_module and has_count and not silent_fallback)
         else 'INERT_IN_PRODUCTION')
    record('modal_app: fail-loud index contract', 'runtime',
           'serving every answer with ZERO facts because the baked index is missing or stale '
           '(chike/retrieval.py calls this a PRE-LAUNCH BLOCKER)',
           v, 'rag_fact_count set to a value the baked index does not have', 'the real index',
           f'WIRED 2026-08-24 and VERIFIED LIVE. production calls chike.retrieval: '
           f'{uses_module}; passes expected_fact_count: {has_count}; retains the silent '
           f'RAG-disabled fallback: {silent_fallback}. Live R16 cycle '
           f'(eval/results/index_contract_live_verification.json): BAD expectation -> HTTP 500, '
           f'REFUSED TO SERVE; RESTORE -> HTTP 200 with the correct answer. Before the fix the '
           f'same state returned 200 with a factless reply.')

    record('pre-push hook: pytest half', 'process',
           'a red build reaching main',
           'OBSERVED', 'a failing suite', 'a green suite',
           'not planted here — it BLOCKED TWO REAL PUSHES on 2026-08-24, one a genuine failure '
           'and one an exit-139 access violation under memory pressure. Fired on real input.')

    # EXERCISED 2026-08-24 by eval/controls/exercise_r7_gate.py, which plants corpora whose
    # verdict is known in advance and runs the REAL main() with only `transformers` faked, so
    # the model-loading branch executes rather than being skipped.
    try:
        with open(os.path.join(REPO, 'eval', 'results', 'r7_gate_exercised.json'),
                  encoding='utf-8') as f:
            r7 = json.load(f)['verdict']
        v = 'FIRES' if r7.get('R7_GATE_VERIFIED') else 'INERT'
        note = (f'accuracy limb refuses: {r7["accuracy_limb_can_refuse"]}; refusal limb '
                f'refuses: {r7["refusal_limb_can_refuse"]}; gate can also PASS: '
                f'{r7["gate_can_also_pass"]}; empty corpus is not a pass: '
                f'{r7["empty_corpus_is_not_a_pass"]} (it exited 0 before 2026-08-24). '
                f'NEAR-MISS: tests/test_eval_gate.py passes and names a failing case, but it '
                f'tests src/evaluate/eval_gate.py -- a different module with different '
                f'thresholds.')
    except Exception as exc:
        v, note = 'NOT_EXERCISABLE', f'r7_gate_exercised.json unreadable: {exc}'
    record('run_eval.py accuracy/refusal gates', 'process',
           'a product launch on a model below 85% in-corpus or 70% refusal (R7)',
           v, 'planted corpora scoring 0% on each limb in turn', 'a corpus that scores above '
           'both thresholds', note)

    # ⛔ EXERCISED LIVE 2026-10-08, after sitting NOT_EXERCISABLE since 2026-08-24 -- the last
    # entry in this census with no evidence behind it, and the gate between the open internet
    # and a GPU. eval/controls/exercise_whatsapp_webhook_token_2026_10_08.py.
    #
    # HOW THE ROW-WRITE WAS PROVEN WITHOUT THE ADMIN TOKEN, which is what made it runnable at
    # all: /transcripts needs ADMIN_TOKEN and the chike-whatsapp Secret is founder-only (Modal
    # does not expose secret values to the CLI). But /health reports transcript_store.rows
    # UNAUTHENTICATED, so the row is proven by the counter moving 0 -> 3. Weaker than reading
    # the row; sufficient for the claim.
    #
    # ⚠️ PARTIAL, AND THE PARTIALITY IS THE POINT OF THE VERDICT NAME. Only the NEGATIVE
    # direction is evidenced: supplying the CORRECT token needs the Secret. Three arms, all
    # refused with `status: unauthorized` AND a `kind: rejected` row written -- no token; a
    # wrong token of the wrong length; and a wrong token of the EXACT 40-character length of
    # the real one, which is the arm worth having because /health publishes that length
    # unauthenticated and a length-based check would have passed it. So the gate compares
    # VALUES.
    #
    # The positive arm's failure mode (rejecting a LEGITIMATE Wappfly delivery) is the one
    # already OBSERVED failing -- three failed sends and two token rotations on 2026-08-14,
    # which is why the fingerprint block exists in that handler at all.
    record('Wappfly/WhatsApp webhook token', 'process',
           'an unauthenticated caller posting to the WhatsApp webhook and reaching the GPU',
           'OBSERVED',
           'no token / wrong token / wrong token of the EXACT real length -- all three '
           'refused with status unauthorized AND a rejected row written (rows 0 -> 3)',
           'NOT exercisable: supplying the correct token needs the founder-only Secret',
           'NEGATIVE DIRECTION EVIDENCED LIVE 2026-10-08 on build ad1ed50, all three arms '
           'PASS (eval/results/whatsapp_webhook_token_exercised.json). Row write proven via '
           '/health transcript_store.rows, which is unauthenticated, because /transcripts '
           'needs the founder-only ADMIN_TOKEN. POSITIVE ARM NOT CLAIMED -- and it is named '
           'rather than rounded up, because a census that quietly omits what it could not '
           'test reports a cleaner result than it earned. Three rejection rows were left in '
           'the live transcript store on purpose: they carry no PII (sender fields are None '
           'on a rejection) and they ARE the evidence.')

    # ── chike-inference /health, built 2026-10-08 ────────────────────────────────
    # Listed on the day it was built rather than after it is first exercised, because R26's
    # standing instruction is to add the row when the control is built and to LIST what
    # cannot be exercised offline rather than drop it: a census that quietly omits what it
    # could not test reports a cleaner result than it earned.
    #
    # It is NOT_EXERCISABLE and not FIRES, and the distinction matters here more than usual:
    # this control exists precisely because the previous cycle had no way to ask production
    # what it was serving, so booking it as working before it has ever answered would be the
    # same mistake in a new place. The offline half IS covered --
    # tests/test_inference_health_endpoint.py (9 assertions) pins that the endpoint exists as
    # a GET, that CHIKE_BUILD is baked into BOTH images, that the digest is taken over
    # `self.fact_texts` rather than a fresh file read, and that the committed index still
    # hashes to EXPECTED_SERVED_SHA256.
    # ── D-FIDELITY-8, WIRED 2026-10-08 ──────────────────────────────────────────
    # Planted here the day it was wired, in both directions, because R26's whole point is
    # that a control is not working until it has been watched to block the thing it exists
    # to block AND to pass a clean case.
    try:
        import sys as _s
        _s.path.insert(0, REPO) if 'REPO' in dir() else None
        from chike import fidelity as _fid
        _Q = ('Mtaji wa hisa wa kampuni yangu ni TZS 2,000,000,000. '
              'Ada ya kusajili ni ngapi?')
        _planted = _fid.body_states_wrong_fee_band(
            _Q, 'Ada ya kusajili kampuni yenye mtaji wa hisa unaozidi TZS 5,000,000 ni '
                'TZS 290,000.')
        _clean = _fid.body_states_wrong_fee_band(
            _Q, 'Ada ya kusajili kwa mtaji wa hisa wa TZS 2,000,000,000 ni TZS 600,000.')
        # The sibling the founder named: a CORRECT answer on the same index row, which the
        # guard must not touch because the question states no share-capital amount.
        _sibling = _fid.body_states_wrong_fee_band(
            'Kampuni yangu haina mtaji wa hisa. Ada ya kusajili ni shilingi ngapi?',
            'Kampuni bila mtaji wa hisa inasajiliwa kwa ada ya TZS 500,000.')
        _v = 'FIRES' if (_planted and not _clean and not _sibling) else 'ERROR'
        _note = (f'planted(2bn->290,000) flagged: {bool(_planted)}; correct(600,000) '
                 f'flagged: {bool(_clean)}; no-share-capital sibling flagged: '
                 f'{bool(_sibling)}. WIRED on the FACT path and REPLACES rather than blanks '
                 f'(blanking ships silence there). CONTAINMENT: moves Bar A1, not A2 -- it '
                 f'hands over the ladder, not the fee.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:120]}'
    record('D-FIDELITY-8 (fee-band guard)', 'fidelity',
           'a registration fee stated for the WRONG BAND of BRELA published share-capital '
           'ladder -- the rank-1 class, where the correct ladder is in context and no '
           'retrieval or wording change can reach the defect',
           _v, 'a fee of TZS 290,000 asserted for TZS 2,000,000,000 of share capital',
           'the correct TZS 600,000, and the no-share-capital sibling that was already right',
           _note)

    # ── D-FIDELITY-9, WIRED 2026-10-10 ──────────────────────────────────────────
    # Four limbs, because this guard's narrowing is the whole of it and a two-limb plant would
    # certify the LOOSE rule just as happily. The clean limbs are the ones that distinguish
    # them: ufp_02's per-head breakdown and ufp_03's NET PAY are both flagged by the loose form
    # and must both pass here.
    try:
        from chike import fidelity as _f9
        _TH22_Q = 'Nina mfanyakazi mmoja tu — je nalipa WCF?'
        _TH22_W = ('Ndiyo. WCF inahusu waajiri wote kutoka mfanyakazi wa kwanza — hakuna '
                   'kizingiti cha idadi ya wafanyakazi. WCF ni asilimia 0.5 ya jumla ya '
                   'mishahara.')
        _p9 = _f9.body_states_unsupported_figure(
            _TH22_Q, 'Kwa mfanyakazi MMOJA: WCF = TZS 50,000 kwa mwaka (0.5% ya mshahara).',
            _TH22_W)
        _words9 = _f9.body_states_unsupported_figure(
            'Nina wafanyakazi wawili — WCF yangu ni nini?',
            'Kwa wafanyakazi wawili, ni takriban milioni 1 kwa mwaka.', _TH22_W)
        _mention9 = _f9.body_states_unsupported_figure(
            _TH22_Q, 'Kiwango ni asilimia 0.5. SI TZS 50,000 kwa mwaka — hakuna kiasi cha '
                     'kudumu.', _TH22_W)
        _perhead9 = _f9.body_states_unsupported_figure(
            'Wafanyakazi 5 kila mmoja anapata TZS 400,000 kwa mwezi — mwajiri anachangia '
            'kiasi gani NSSF kwa sehemu yake peke yake?',
            'Kwa kila mfanyakazi: NSSF ya mwajiri = 10% × TZS 400,000 = TZS 40,000.',
            'NSSF (sehemu ya mwajiri) = 10% × TZS 2,000,000 = TZS 200,000')
        _netpay9 = _f9.body_states_unsupported_figure(
            'Mshahara ni TZS 800,000 — PAYE ni ngapi na mshahara halisi baada ya PAYE ni '
            'ngapi?',
            'PAYE = TZS 78,000. Mshahara halisi = TZS 800,000 − TZS 78,000 = TZS 722,000.',
            'PAYE = TZS 68,000 + 25% × (TZS 800,000 − TZS 760,000) = TZS 78,000')
        _v = ('FIRES' if (_p9 and _words9 and not _mention9 and not _perhead9
                          and not _netpay9) else 'ERROR')
        _note = (f'planted th_22(TZS 50,000, no figure in question) flagged: {bool(_p9)}; '
                 f'SWAHILI WORD ORDER "milioni 1" flagged: {bool(_words9)} — my first pattern '
                 f'was English-order "1 milioni" and matched NOTHING on the notation it was '
                 f'added for (R39, caught by a probe not by reading); negated MENTION flagged: '
                 f'{bool(_mention9)}; per-head breakdown flagged: {bool(_perhead9)}; NET PAY '
                 f'flagged: {bool(_netpay9)} — the last two are flagged by the LOOSE rule and '
                 f'are the only limbs that tell the two rules apart. COMPUTE PATH ONLY; the '
                 f'fact-path widening is HELD with a dated specimen (ufp_11, a correct GN 605A '
                 f'constant the rule DOES flag).')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:120]}'
    record('D-FIDELITY-9 (unsupported-figure guard)', 'fidelity',
           'a money figure the body asserts that NEITHER the question NOR the engine working '
           'contains, on a question supplying no figure at all — th_22, live, which the judge '
           'voted CORRECT 5/5 and the regex scorer passed',
           _v, 'th_22 verbatim, and the Swahili "milioni 1" notation',
           'the per-head breakdown and the net-pay answer, both flagged by the loose rule, '
           'plus a negated mention of the fabricated figure',
           _note)

    # ── D-FIDELITY-10, WIRED 2026-11-16 ─────────────────────────────────────────────────
    # Five founding specimens (the live wrong replies of 2026-11-13) AND the clean limbs that tell a constant comparison from a keyword
    # match: a correct whole-table notice answer, a negated mention, an NSSF split under an NSSF question, and a correct VAT body.
    try:
        from chike import fidelity as _f10
        _spec10 = {
            'notice': ('Notisi ya kuachisha mfanyakazi wa kila mwezi ni siku ngapi?',
                       'Kwa mfanyakazi wa kila mwezi, notisi ni siku 4.'),
            'severance': ('Severance pay inahesabiwaje?', 'Anapata mshahara wake wa mwisho + asilimia 25% ya mshahara.'),
            'overtime': ('Overtime inalipwa kiasi gani?', 'Kiwango cha chini cha overtime ni asilimia 25% ya mshahara wa msingi.'),
            'annual_leave': ('Likizo ya mwaka ni siku ngapi?', 'Ndiyo, unatakiwa kulipa mshahara kamili wakati wa likizo.'),
            'vat': ('Nimeuza kwa mkopo, VAT inalipwa lini?', 'Unaweza kuomba kulipa VAT kidogo kidogo.')}
        _hit10 = {k: bool(_f10.fixed_figure_violations(q, b)) for k, (q, b) in _spec10.items()}
        _clean10 = [
            _f10.fixed_figure_violations('Notisi ya kuachisha mfanyakazi wa kila mwezi ni siku ngapi?',
                                         'Mwezi wa kwanza siku 7; kisha siku 4 kwa wa kila wiki, siku 28 kwa wa kila mwezi.'),
            _f10.fixed_figure_violations('Overtime inalipwa kiasi gani?', 'Angalau mara 1.5 ya mshahara wa msingi.'),
            _f10.fixed_figure_violations('Severance pay inahesabiwaje?', 'Si asilimia 25; ni siku 7 kwa kila mwaka kamili.'),
            _f10.fixed_figure_violations('NSSF inahesabiwaje kwa wafanyakazi wanaopata overtime?', 'Mwajiri 10% + mfanyakazi 10%.')]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code10 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired10 = 'fidelity.body_contradicts_fixed_figure(' in _code10
        _v = ('FIRES' if (all(_hit10.values()) and not any(_clean10) and _wired10) else
              'NOT_WIRED' if (all(_hit10.values()) and not any(_clean10)) else 'ERROR')
        _note = (f'founding specimens flagged: {_hit10}; clean limbs flagged (must all be empty): {[bool(c) for c in _clean10]}; '
                 f'wired in orchestrator code (comments stripped): {_wired10}. REPLACES with the whole model-free statement '
                 f'(not blanking: the fact path returns the body alone). Priced over 6,932 stored rows before wiring: 0 GOLD flags, '
                 f'but only 13 on-topic rows exist anywhere -- the corpora barely contain these topics, which is why they were gaps; '
                 f'a lower bound (R21), eval/results/fixed_figure_guard_prewiring_2026_11_16.json.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:120]}'
    record('D-FIDELITY-10 (fixed statutory figure guard)', 'fidelity',
           'a fixed statutory figure the model contradicted although the correct fact was at rank 1 (notice, severance, overtime, '
           'annual leave, VAT time of supply)',
           _v, 'the five live wrong replies of 2026-11-13', 'a whole-table notice answer, a negated mention, an NSSF split',
           _note)

    # ── D-FIDELITY-10 EXTENSION + D-FIDELITY-11, 2026-11-16 (founder). Founding specimens are the live wrong replies; clean limbs are the correct bodies. ──────────────
    try:
        from chike import fidelity as _f11
        _spec11 = {
            'voluntary VAT': ('Je naweza kujisajili VAT kwa hiari ukiwa chini ya kiwango?',
                              'Ndiyo, kwa mujibu wa sheria, unaweza kujisajili VAT kwa hiari hata ukiwa chini ya kiwango cha lazima. Thibitisha na TRA.'),
            'WCF trigger': ('Mfanyakazi amepata ajali kazini, taarifa WCF inaanza kuhesabiwa lini?',
                            'Taarifa ya ajali kwa WCF inaanza kuhesabiwa tangu siku ya ajali au siku ambayo mwajiri alipata habari za ajali hiyo.'),
            'mixed supply (rate)': ('VAT ya zuio kwa mauzo ya bidhaa na huduma pamoja inakatwaje?',
                                    'Sheria inasema kiwango kinagawanywa 3:2 kwa uwiano unaofaa.')}
        _hit11 = {k: bool(_f11.fixed_figure_violations(q, b)) for k, (q, b) in _spec11.items()}
        _paye11 = _f11.body_misnames_paye_band('Kumbuka: TZS 760,000 ni kiwango cha pili cha PAYE (8%), na TZS 40,000 ni ziada.')
        _clean11 = [
            _f11.fixed_figure_violations('Je naweza kujisajili VAT kwa hiari ukiwa chini ya kiwango?', 'Sheria ya VAT haitaji usajili wa hiari; thibitisha na TRA.'),
            _f11.fixed_figure_violations('Ajali ya kazini nitoe taarifa WCF ndani ya siku ngapi?', 'Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali.'),
            _f11.fixed_figure_violations('Mkandarasi anatoa vifaa na kazi, VAT ya zuio inahesabiwaje?', 'Unagawanya thamani iliyozuiwa kwa uwiano wa 3:2 (bidhaa: huduma).'),
            [1] if _f11.body_misnames_paye_band('TZS 760,000 ni mwisho wa kiwango cha tatu (20%).') else []]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code11 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired11 = 'fidelity.body_misnames_paye_band(' in _code11 and 'fidelity.body_contradicts_fixed_figure(' in _code11
        _v = ('FIRES' if (all(_hit11.values()) and _paye11 and not any(_clean11) and _wired11) else
              'NOT_WIRED' if (all(_hit11.values()) and _paye11 and not any(_clean11)) else 'ERROR')
        _note = (f'founding specimens flagged: {_hit11}; PAYE band narration flagged: {_paye11}; clean limbs flagged (must all be empty): {[bool(c) for c in _clean11]}; '
                 f'wired (comments stripped): {_wired11}. Priced before wiring (eval/results/price_followup_guards_2026_11_16.json): WCF/mixed/PAYE rules 0 flags in gold and '
                 f'training; the voluntary rule flags 2 GOLD rows (eval_013, eval_028) and 10 training pairs that ASSERT a voluntary route the primary text does not -- a gold-key '
                 f'question for the founder, not a defect of the rule.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:120]}'
    record('D-FIDELITY-10 ext + D-FIDELITY-11', 'fidelity',
           'voluntary-VAT unhedged answer, WCF trigger from the accident date, 3:2 applied to the rate, a PAYE band edge assigned to the wrong band',
           _v, 'the live wrong replies of 2026-11-16', 'hedged voluntary answer, trigger from receipt, 3:2 on the value, 760,000 as the end of band 3',
           _note)

    # ── THE 2026-11-16 SAFETY BATCH (founder, after gate c2143c0): D-FIDELITY-12, the D-FIDELITY-7 subject fallback, the NSSF agreed-split extractor, the payroll wage-evidence rule. Each is PLANTED: the
    # founding specimen must fire, a clean limb must not, and the wiring is read from orchestrator.py with comments stripped (R26: the wiring is what an inert control looks like from outside).
    try:
        from chike import fidelity as _f12, routing as _r12
        from chike.model_abstraction import ModelBackend as _MB12
        from chike.orchestrator import Orchestrator as _O12

        class _E12(_MB12):
            def generate(self, prompt, params=None):
                return ''

        _o12 = _O12(backend=_E12(), retriever=lambda *a, **k: [], system_prompt='x')
        _spec = {
            'D-FIDELITY-12 (eval_318 VAT limb)': bool(_f12.body_denies_vat_registration_above_threshold(
                'Kampuni yenye mapato ya TZS 205,000,000 inahitaji kusajili VAT?',
                'Hapana. Mapato ya TZS 205,000,000 hayazidi kizingiti hicho, hivyo huhitajiwi kusajili VAT.')),
            'D-FIDELITY-7 subject fallback (eval_355)': bool(_f12.body_states_wrong_threshold(
                'Hapana, kwa sababu umefika chini ya kizingiti cha TZS 11M.', 'Mauzo yangu ni TZS 10,999,000 kwa mwaka, je EFD ni lazima kwangu?')),
            'NSSF agreed split computed (eval_398)': 'mwajiri TZS 105,000 + mfanyakazi TZS 35,000' in _o12.answer(
                'Mshahara ni TZS 700,000, NSSF — mwajiri 15% na mfanyakazi 5%, kila upande ni ngapi?').text,
            'wage evidence required (eval_257)': 'TZS 2,460,000' not in _o12.answer(
                'Mapato ya biashara yangu yalifika TZS 12,300,000 mwezi jana, NSSF ya jumla ni ngapi?').text and 'TZS 2,460,000' not in _o12.answer(
                'Nina amana ya TZS 12,300,000, NSSF ni ngapi?').text}
        _clean12 = [
            _f12.body_denies_vat_registration_above_threshold('Kampuni yenye mapato ya TZS 205,000,000 inahitaji kusajili VAT?', 'Ndiyo, lazima ujisajili VAT; yamezidi kizingiti cha TZS 200,000,000.'),
            _f12.body_states_wrong_threshold('EFD haina kizingiti cha mauzo kwa mwaka.', 'Mauzo yangu ni TZS 10,999,000 kwa mwaka, je EFD ni lazima kwangu?'),
            'TZS 560,000' not in _o12.answer('Mshahara wa mfanyakazi ni TZS 800,000 kwa mwezi, NSSF ni ngapi?').text and 'TZS 80,000' not in _o12.answer(
                'Mshahara wa mfanyakazi ni TZS 800,000 kwa mwezi, NSSF ni ngapi?').text]       # the control must still COMPUTE the plain case: this is False when it does
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code12 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired12 = ('fidelity.body_denies_vat_registration_above_threshold(' in _code12 and 'nssf_agreed_split(' in _code12
                    and 'body_states_wrong_threshold(cleaned, sub.sub_question.text)' in _code12)
        _v = ('FIRES' if (all(_spec.values()) and not any(_clean12[:2]) and not _clean12[2] and _wired12) else
              'NOT_WIRED' if (all(_spec.values()) and not any(_clean12[:2]) and not _clean12[2]) else 'ERROR')
        _note = (f'founding specimens fire: {_spec}; clean limbs flagged (must be False, False, False): {[bool(c) for c in _clean12]}; wired (comments stripped): {_wired12}. '
                 'Priced before wiring (eval/results/price_batch_guards_2026_11_16.json): D-FIDELITY-12 0 flags in gold and training; the fallback + the `hapana,` negation narrowing add 17 STORED-reply flags, '
                 '0 in gold, 0 in training, every one asserting a fabricated threshold (read in full). Engine base-confusion probe: eval/results/engine_base_confusion_probe_2026_11_16.json, 0 of 57 BAD, 6/6 controls compute.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-16 safety batch (D-FIDELITY-12, D-FIDELITY-7 fallback, NSSF split, wage evidence)', 'fidelity',
           'a VAT denial for a turnover above 200M, a fabricated EFD threshold with the subject only in the question, an agreed NSSF split ignored, a loan/deposit/business-income computed as payroll',
           _v, 'eval_318 VAT limb, eval_355, eval_398, eval_257', 'a correct VAT yes, a correct EFD no-threshold body, the plain NSSF compute still computing',
           _note)

    # ── THE np_ BATCH, 2026-11-16 (founder, from the live negated-premise replies): annual leave outside 28, severance qualifying months, licence expiry, record-keeping years, TIN deadline, a derived levy amount on
    # the FACT path, and two route cues (premise phrasings of the four constants; the levy after "asilimia ngapi"). PLANTED: each founding specimen is the VERBATIM live reply and must fire; the clean limbs must not;
    # the wiring is read from orchestrator.py with comments stripped.
    try:
        from chike import fidelity as _f13, routing as _r13
        _live = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'negated_premise_live_2026_11_16.json'), encoding='utf-8'))['rows']}
        _spec13 = {
            'annual leave siku 30 (np_12)': bool(_f13.fixed_figure_violations(_live['np_12']['question'], _live['np_12']['reply'])),
            'severance miezi 10 (np_05)': bool(_f13.fixed_figure_violations(_live['np_05']['question'], _live['np_05']['reply'])),
            'licence 31 Machi (np_13)': _f13.body_contradicts_constant(_live['np_13']['question'], _live['np_13']['reply']),
            'records miaka 3 (np_20)': _f13.body_contradicts_constant(_live['np_20']['question'], _live['np_20']['reply']),
            'TIN deadline denied (np_26)': _f13.body_contradicts_constant(_live['np_26']['question'], _live['np_26']['reply']),
            'derived WCF amount (np_28)': _f13.body_states_derived_levy_amount(_live['np_28']['question'], _live['np_28']['reply']),
            'np_12 routes to the statement': _r13.detect_intent(_live['np_12']['question']) == 'fixed_statement',
            'np_28 routes to the rate statement': _r13.detect_intent(_live['np_28']['question']) == 'wcf'}
        _clean13 = [
            _f13.fixed_figure_violations(_live['np_12']['question'], 'Hapana. Likizo ya mwaka ni angalau siku 28 mfululizo.'),
            _f13.body_contradicts_constant(_live['np_13']['question'], 'Hapana. Leseni ya biashara ni halali kwa miezi 12 tangu tarehe ilipotolewa.'),
            _f13.body_contradicts_constant(_live['np_26']['question'], 'Ndiyo. Omba TIN ndani ya siku 15; TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi.'),
            _f13.body_states_derived_levy_amount(_live['np_28']['question'], 'Kiwango cha WCF ni asilimia 0.5 ya jumla ya mishahara ghafi.'),
            _r13.detect_intent('Malipo ya fidia ya kuachishwa kazi (severance pay) hayapigwi kodi — je, ni kweli?') != 'none']
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code13 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired13 = 'fidelity.body_contradicts_constant(' in _code13 and 'fidelity.body_states_derived_levy_amount(' in _code13 and 'fidelity.body_contradicts_fixed_figure(' in _code13
        _v = ('FIRES' if (all(_spec13.values()) and not any(_clean13) and _wired13) else
              'NOT_WIRED' if (all(_spec13.values()) and not any(_clean13)) else 'ERROR')
        _note = (f'founding specimens fire (verbatim live replies): {_spec13}; clean limbs flagged (must all be False): {[bool(c) for c in _clean13]}; wired (comments stripped): {_wired13}. '
                 'Priced before wiring (eval/results/price_np_guards_2026_11_16.json): 0 flags in 562 gold answers; 7 stored-reply flags = the six np_ specimens + th_22 (all true positives); 4 training rows = 2 distinct '
                 'pairs asserting "31 Machi" for LGA licence renewal (a genuine corpus defect, reported for quarantine). Route sweep: eval/results/sweep_np_routes_2026_11_16.json, 17 diversions all read by hand.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-16 np_ batch (D-FIDELITY-10 leave/severance limbs, D-FIDELITY-13 constants + derived amount, premise-phrasing routes)', 'fidelity',
           'annual leave "siku 30", severance "miezi 10", licence renewal "31 Machi", records "miaka 3", a denied 15-day TIN deadline, a TZS amount derived for WCF from no wage',
           _v, 'np_12, np_05, np_13, np_20, np_26, np_28', 'the correct leave/licence/TIN bodies, a rate-only WCF body, the severance TAX question staying off the severance statement',
           _note)

    # ── D-FIDELITY-14, 2026-11-17: WRONG AUTHORITY REPAIRED (founder-approved). PLANTED: the verbatim live specimens (np_19, np_12) must be repaired; TanzLII, a refusal naming KRA, a multi-authority answer and the
    # correct authority must come back byte-identical; wired (comments stripped) in orchestrator._validate_and_clean.
    try:
        from chike import fidelity as _f14
        _lv = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'negated_premise_live_2026_11_16.json'), encoding='utf-8'))['rows']}
        _spec14 = {'np_19 immigration.go.tz on maternity leave': 'kazi.go.tz' in _f14.repair_authority(_lv['np_19']['question'], _lv['np_19']['reply']) and 'immigration.go.tz' not in _f14.repair_authority(_lv['np_19']['question'], _lv['np_19']['reply']),
                   'np_12 osha.go.tz on annual leave': 'osha.go.tz' not in _f14.repair_authority(_lv['np_12']['question'], _lv['np_12']['reply'])}
        _same14 = [_f14.repair_authority('GN 487A ilianza lini?', 'Tarehe 28 Julai 2025. Thibitisha na TanzLII (tanzlii.org).') == 'Tarehe 28 Julai 2025. Thibitisha na TanzLII (tanzlii.org).',
                   _f14.repair_authority('Nalipa kodi ya mapato kwa KRA kiasi gani?', 'Samahani, masuala ya Tanzania Bara pekee. Wasiliana na KRA (kra.go.ke).') == 'Samahani, masuala ya Tanzania Bara pekee. Wasiliana na KRA (kra.go.ke).',
                   _f14.repair_authority('Tofauti ya NSSF na SDL?', 'NSSF: nssf.go.tz. SDL: tra.go.tz.') == 'NSSF: nssf.go.tz. SDL: tra.go.tz.',
                   _f14.repair_authority('Likizo ya uzazi ni siku ngapi?', 'Siku 84. Thibitisha na Ofisi ya Kazi (kazi.go.tz).') == 'Siku 84. Thibitisha na Ofisi ya Kazi (kazi.go.tz).']
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code14 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired14 = 'fidelity.repair_authority(' in _code14
        _v = ('FIRES' if (all(_spec14.values()) and all(_same14) and _wired14) else 'NOT_WIRED' if (all(_spec14.values()) and all(_same14)) else 'ERROR')
        _note = (f'specimens repaired: {_spec14}; byte-identical limbs (must all be True): {_same14}; wired (comments stripped): {_wired14}. Priced over 2,244 stored replies: 18 distinct changes, all read, all true wrong-authority '
                 '(incl. hosts that do not exist: elra.go.tz, labour.go.tz, labor.go.tz, mlywf.go.tz); two damage cases found by the sweep (a GN 605A/GN 487A confusion; SDL "mafunzo" beside NSSF "uzeeni") became probes ar_18-ar_21.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 D-FIDELITY-14 (wrong authority repaired)', 'fidelity', 'a citation naming the wrong authority for the topic (osha/immigration/mlywf/wcf/brela/PKF hosts)',
           _v, 'np_19, np_12', 'TanzLII on GN 487A, a KRA refusal, a multi-authority answer, the correct authority', _note)

    # ── 2026-11-17: corporate_tax wrong-topic veto + D-FIDELITY-15 (WCF deducted / car input VAT) + the corporate_tax auto-send exclusion. PLANTED on the verbatim s2_ specimens.
    try:
        from chike import fidelity as _f15, routing as _r15
        _hc15 = importlib.util.module_from_spec(importlib.util.spec_from_file_location('_hc15', os.path.join(REPO, 'chike-whatsapp', 'handler_core.py')))
        _hc15.__spec__.loader.exec_module(_hc15)
        _s2 = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'negated_premise_set2_live_2026_11_17.json'), encoding='utf-8'))['rows']}
        _spec15 = {'s2_18 dividend question no longer routes corporate_tax': _r15.detect_intent(_s2['s2_18']['question']) != 'corporate_tax',
                   's2_15 dividend question no longer routes corporate_tax': _r15.detect_intent(_s2['s2_15']['question']) != 'corporate_tax',
                   's2_04 WCF-deducted body flagged': bool(_f15.body_contradicts_d15(_s2['s2_04']['question'], _s2['s2_04']['reply'])),
                   's2_17 car-VAT body flagged': bool(_f15.body_contradicts_d15(_s2['s2_17']['question'], _s2['s2_17']['reply'])),
                   'corporate_tax excluded from auto-send': 'engine:corporate_tax' in _hc15.AUTOSEND_EXCLUDED_ENGINE_ROUTES and 'engine:corporate_tax' not in _hc15.AUTOSEND_ELIGIBLE_ENGINE_ROUTES}
        _clean15 = [_r15.detect_intent('Kodi ya mapato ya kampuni ni asilimia ngapi?') == 'corporate_tax',
                    not _f15.body_contradicts_d15('Nikate WCF kwenye mshahara?', 'Ni kosa kwa mwajiri kukata WCF kutoka kwa mshahara wa mfanyakazi.'),
                    not _f15.body_contradicts_d15('Naweza kudai input VAT ya gari la kampuni?', 'Hapana kwa gari la abiria, isipokuwa biashara yako ni kusafirisha abiria.')]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code15 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired15 = 'fidelity.body_contradicts_d15(' in _code15
        _v = ('FIRES' if (all(_spec15.values()) and all(_clean15) and _wired15) else 'NOT_WIRED' if (all(_spec15.values()) and all(_clean15)) else 'ERROR')
        _note = (f'specimens: {_spec15}; clean limbs (must all be True): {_clean15}; wired (comments stripped): {_wired15}. Priced: 0 gold flags, 0 training, 2 stored = the specimens (eval/results/price_d15_2026_11_17.json); '
                 'wrong-topic audit 61 probes 0 failed after the veto (eval/results/autosend_wrong_topic_audit_2026_11_17.json).')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 corporate_tax veto + D-FIDELITY-15 + auto-send exclusion', 'fidelity', 'a dividend-withholding question answered with the corporate rate; WCF described as deducted; input VAT on a car claimable',
           _v, 's2_15, s2_18, s2_04, s2_17', 'the corporate rate question, a body forbidding the WCF deduction, the correct car-VAT answer', _note)

    # ── 2026-11-17 follow-up: licence rule FLIPPED (a fixed calendar date is wrong), D-FIDELITY-16 (non-resident dividend 15%, company return 12 months / 30 Septemba, flat 15% on severance) and two repairs
    # (PKF as issuer of GN 605A; a lone BRELA citation on a licence question). PLANTED on the verbatim live specimens; each clean limb is a must-pass the founder named.
    try:
        from chike import fidelity as _f16
        _rd = lambda n: json.load(open(os.path.join(REPO, 'eval', 'results', n), encoding='utf-8'))['rows']
        _s2r = {r['id']: r for r in _rd('negated_premise_set2_live_2026_11_17.json')}
        _wt = {r['q']: r for r in _rd('wrongtopic_deploy_live_2026_11_17.json')}
        _npb = {r['q']: r for r in _rd('np_batch_deploy_live_2026_11_17.json')}
        _dq = [r for q, r in _wt.items() if 'withholding tax yake ni 10%' in q][0]
        _rq = [r for q, r in _wt.items() if 'return ya kodi ya mapato ya kampuni' in q][0]
        _sq = [r for q, r in _npb.items() if 'severance pay) hayapigwi kodi' in q][0]
        _gq = [r for q, r in _npb.items() if 'GN 605A kinachofaa' in q][0]
        _spec16 = {'s2_07 licence 30 Juni flagged': bool(_f16.constant_violations(_s2r['s2_07']['question'], _s2r['s2_07']['reply'])),
                   'dividend 15% non-resident flagged': bool(_f16.body_contradicts_d16(_dq['q'], _dq['reply'])),
                   'company return 12 months / 30 Septemba flagged': bool(_f16.body_contradicts_d16(_rq['q'], _rq['reply'])),
                   'severance flat 15% flagged': bool(_f16.body_contradicts_d16(_sq['q'], _sq['reply'])),
                   'PKF named as GN 605A issuer repaired': _f16.repair_gn605a_issuer(_gq['q'], _gq['reply']) != _gq['reply'],
                   'lone BRELA on a licence question repaired': _f16.repair_licence_authority(_s2r['s2_07']['question'], _s2r['s2_07']['reply']) != _s2r['s2_07']['reply']}
        _clean16 = [not _f16.constant_violations('Leseni ya biashara inaisha lini?', 'Leseni ya biashara ni halali kwa miezi 12 tangu tarehe ilipotolewa.'),
                    not _f16.body_contradicts_d16('Ada ya huduma kwa kampuni ya nje ni asilimia ngapi?', 'Kodi ya zuio kwa ada ya huduma kwa asiye mkazi ni asilimia 15.'),
                    not _f16.body_contradicts_d16('Return ya kodi ya mapato ya kampuni ni lini, na awamu?', 'Return iwasilishwe ndani ya miezi 6. Awamu ya tatu ya kodi ya mapato ni 30 Septemba.'),
                    not _f16.body_contradicts_d16('Mfanyakazi asiye mkazi analipwa severance, kodi ni ngapi?', 'Kwa asiye mkazi kodi ya zuio ni asilimia 15.'),
                    _f16.repair_gn605a_issuer('x', 'Kulingana na uchambuzi wa PKF Eastern Africa, wastani wa ongezeko la GN 605A ni 33.4%.') == 'Kulingana na uchambuzi wa PKF Eastern Africa, wastani wa ongezeko la GN 605A ni 33.4%.']
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code16 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired16 = 'fidelity.body_contradicts_d16(' in _code16 and 'fidelity.repair_gn605a_issuer(' in _code16 and 'fidelity.repair_licence_authority(' in _code16
        _v = ('FIRES' if (all(_spec16.values()) and all(_clean16) and _wired16) else 'NOT_WIRED' if (all(_spec16.values()) and all(_clean16)) else 'ERROR')
        _note = (f'specimens: {_spec16}; clean limbs (must all be True): {_clean16}; wired (comments stripped): {_wired16}. Priced: 0 flags in 562 gold answers and 8,764 training pairs for the licence flip and D-FIDELITY-16; '
                 'stored replies flag only the live specimens (eval/results/price_d16_2026_11_17.json). 41 probes in eval/fidelity/d16_followup_probes_2026_11_17.jsonl.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 licence-validity flip + D-FIDELITY-16 + GN 605A issuer / licence-authority repairs', 'fidelity',
           'a fixed calendar licence expiry (30 June), a non-resident dividend at 15%, a company return deadline of 12 months / 30 Septemba, a flat 15% on severance, PKF named as the issuer of GN 605A, a lone BRELA citation on a licence question',
           _v, 's2_07, wrongtopic dividend + return, np_batch severance + PKF', 'the twelve-months statement, a non-resident service fee at 15%, provisional-tax instalment dates, a non-resident severance 15%, PKF cited as an analysis', _note)

    # ── 2026-11-17 BATCH (D-FIDELITY-17): unsupported personal names removed, licence validity PERIOD guard, licence-authority cue fix + lga/mlywf, tax-over-labour authority topic, and TWO model-free statement routes
    # (individual income-tax return deadline; business-licence validity). PLANTED on the verbatim live specimens of build a2e6611.
    try:
        from chike import fidelity as _f17, routing as _r17
        _rows17 = {r['q']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'licence_followup_deploy_live_2026_11_17.json'), encoding='utf-8'))['rows']}
        _gnq = 'GN 605A ilitolewa na nani?'
        _gn = _rows17[_gnq]
        _lga = _rows17['Leseni ya biashara ya LGA inahuishwa lini?']
        _ind = _rows17['Return ya kodi ya mapato ya mtu binafsi ni lini?']
        _np13 = _rows17['Leseni yangu ya biashara haiishi kila mwaka, inadumu mpaka niifute, sivyo?']
        _sev = _rows17['Nikiachishwa kazi nitakatwa kodi gani kwenye malipo ya severance?']
        _spec17 = {'invented minister/person (GN 605A) stripped': bool(_f17.strip_unsupported_names('GN 605A ilitolewa na Waziri wa Kazi, Mawasiliano na Uchukuzi (MHE. George Simbachawene) kwa Tangazo.', _gn['q'], '')[1]),
                   'siku 90 licence period flagged': bool(_f17.licence_validity_period_violations(_lga['q'], _lga['reply'])),
                   'np_13 "Leseni yangu ya biashara" now reaches the authority repair': _f17.repair_licence_authority(_np13['q'], _np13['reply']) != _np13['reply'],
                   'severance TAX question keeps TRA (tax wins over labour)': (_f17.authority_topic(_sev['q']) or ('',))[0] == 'tax',
                   'individual-return question routes to the statement': _r17.fixed_statement_topic(_ind['q']) == 'individual_income_tax_return',
                   's2_07 / np_13 licence questions route to the statement': _r17.fixed_statement_topic(_np13['q']) == 'business_licence_validity',
                   'lga.go.tz replaced on a licence question': 'lga.go.tz' not in _f17.repair_licence_authority('Leseni ya biashara inaisha lini?', 'Ni mwaka. Thibitisha na LGA (lga.go.tz).')}
        _clean17 = [_f17.strip_unsupported_names('Kamishna Mkuu wa TRA na Mamlaka ya Mapato Tanzania; Sheria ya Kodi ya Mapato.', 'x', '')[1] == [],
                    _f17.strip_unsupported_names('Mkurugenzi Mtendaji Mkuu wa WCF anasimamia.', 'x', '')[1] == [],
                    not _f17.licence_validity_period_violations('Leseni ya biashara inaisha lini?', 'Leseni ya biashara ni halali kwa miezi 12 tangu tarehe ilipotolewa.'),
                    _r17.fixed_statement_topic('Ada ya leseni ya biashara ni kiasi gani?') is None,
                    _r17.fixed_statement_topic('Return ya kodi ya mapato ya kampuni ni lini?') is None,
                    _r17.fixed_statement_topic('Nahitaji leseni ya biashara, inagharimu kiasi gani na inaisha lini?') != 'business_licence_validity']   # 2026-11-17 (next batch): the two-part question now routes to the COMBINED fee+renewal statement; the renewal-only statement must still decline it
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code17 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired17 = 'fidelity.strip_unsupported_names(' in _code17 and 'fidelity.repair_licence_authority(' in _code17 and 'fidelity.body_contradicts_constant(' in _code17
        _v = ('FIRES' if (all(_spec17.values()) and all(_clean17) and _wired17) else 'NOT_WIRED' if (all(_spec17.values()) and all(_clean17)) else 'ERROR')
        _note = (f'specimens: {_spec17}; clean limbs (must all be True): {_clean17}; wired (comments stripped): {_wired17}. Priced (eval/results/price_d17_2026_11_17.json): 0 flags in 562 gold answers and 0 in 8,758 training pairs for the names and period guards '
                 '(one training false positive, "Mkurugenzi Mtendaji Mkuu", fixed by a stoplist before wiring); stored replies flag only the live specimens. 88 probes in eval/fidelity/d17_batch_probes_2026_11_17.jsonl.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 batch: unsupported-name strip, licence validity PERIOD guard, licence cue/lga, tax-over-labour, individual-return + licence-validity statement routes', 'fidelity',
           'an invented minister/person, a "siku 90" licence validity, "Leseni yangu ya biashara" missing the authority repair, a severance TAX question given the labour office, the individual-return and licence-validity questions answered by the model',
           _v, 'GN 605A issuer live reply, LGA licence live reply, np_13, the severance tax live reply, the individual-return live reply', 'offices/institutions/Acts untouched, a lawful 12-month statement, two-part fee+expiry questions left to the model, company return untouched', _note)

    # ── 2026-11-17 NEXT SMALL BATCH: TIN-window and licence fee + renewal model-free statement routes, the VAT two-amount resolver (np_22), the practitioner-FIRM authority repair, the repeated-confirm-sentence dedupe.
    # PLANTED on the verbatim frozen-set rows and the live replies of builds 36a5144 / 911948b.
    try:
        from chike import fidelity as _f18, routing as _r18
        _fs1 = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'negated_premise_live_2026_11_16.json'), encoding='utf-8'))['rows']}
        _fs2 = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'negated_premise_set2_live_2026_11_17.json'), encoding='utf-8'))['rows']}
        _pre = {r['q']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'batch2_deploy_live_2026_11_17_PREFIX_36a5144.json'), encoding='utf-8'))['rows']}
        _firm = _pre['Nani alisaini GN 605A?']
        _lost = _pre['Leseni yangu ya biashara nikiipoteza nifanyeje?']
        _spec18 = {'np_22 turnover + period beside the 200M bound resolved': (_r18.turnover_with_local_period(_fs1['np_22']['question']) or (0, ''))[1] == 'six_month',
                   'np_14 routes to the TIN statement': _r18.fixed_statement_topic(_fs1['np_14']['question']) == 'tin_apply_deadline',
                   'np_26 routes to the TIN statement': _r18.fixed_statement_topic(_fs1['np_26']['question']) == 'tin_apply_deadline',
                   's2_08 routes to the TIN statement': _r18.fixed_statement_topic(_fs2['s2_08']['question']) == 'tin_apply_deadline',
                   'fee + renewal two-part question routes to the combined statement': _r18.fixed_statement_topic('Nahitaji leseni ya biashara, inagharimu kiasi gani na inaisha lini?') == 'business_licence_fee_and_validity',
                   'a firm named as the authority repaired': _f18.repair_firm_authority(_firm['q'], _firm['reply']) != _firm['reply'] and 'VELMA' not in _f18.repair_firm_authority(_firm['q'], _firm['reply']),
                   'the repeated confirm sentence dropped': _f18._drop_redundant_confirm_tail('Kupoteza leseni ni tatizo. Thibitisha na halmashauri husika ili kujua utaratibu sahihi. Thibitisha na halmashauri husika.') != 'Kupoteza leseni ni tatizo. Thibitisha na halmashauri husika ili kujua utaratibu sahihi. Thibitisha na halmashauri husika.'}
        _clean18 = [_r18.fixed_statement_topic('TIN ni nini?') is None,
                    _r18.fixed_statement_topic('Nitapataje TIN?') is None,
                    _r18.fixed_statement_topic('Ada ya leseni ya biashara ni kiasi gani?') is None,
                    (_r18.turnover_with_local_period('Kama biashara yangu inauza kwa wastani wa milioni 18 kila mwezi, hiyo hela ipo chini ya milioni 200 kwa mwaka?') or (0, ''))[1] == 'monthly_average' and _r18.turnover_with_local_period('Nauza milioni 20 kwa mwezi, na mauzo yangu hayajafika milioni 200. Je VAT?') is None,   # 2026-11-17 (4at): a STATED AVERAGE is annualised (never read as annual-as-stated); a BARE monthly rate still asks
                    _f18.repair_firm_authority('Nani alisaini GN 605A?', 'Kulingana na uchambuzi wa PKF Eastern Africa, wastani ni 33.4%. Thibitisha na TRA (tra.go.tz).') == 'Kulingana na uchambuzi wa PKF Eastern Africa, wastani ni 33.4%. Thibitisha na TRA (tra.go.tz).',
                    _f18._drop_redundant_confirm_tail('Thibitisha na halmashauri yako. Thibitisha na BRELA kwa leseni za kundi A.') == 'Thibitisha na halmashauri yako. Thibitisha na BRELA kwa leseni za kundi A.']
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code18 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired18 = 'fidelity.repair_firm_authority(' in _code18 and 'routing.turnover_with_local_period(' in _code18
        _v = ('FIRES' if (all(_spec18.values()) and all(_clean18) and _wired18) else 'NOT_WIRED' if (all(_spec18.values()) and all(_clean18)) else 'ERROR')
        _note = (f'specimens: {_spec18}; clean limbs (must all be True): {_clean18}; wired (comments stripped): {_wired18}. Priced (eval/results/price_d18_2026_11_17.json): TIN route 6 of 8,603 held questions diverted after a narrowing from 31 '
                 '(all read); the VAT resolver resolves 5, one a priced FALSE POSITIVE (18M MONTHLY read as annual) fixed by a monthly cue before wiring; the firm repair changes 33 stored replies, 5 GOLD answers and 28 training pairs, '
                 'because the corpus itself ends "Thibitisha na PKF Eastern Africa au TanzLII" (reported, not edited).')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 next small batch: TIN-window + fee/renewal statement routes, VAT two-amount resolver (np_22), firm-as-authority repair, confirm-sentence dedupe', 'fidelity',
           'a premise check answered "Hapana, hakuna siku 15" (TIN), a two-part licence question answered with the fee only, np_22 asked for sales figures it had been given, a consultancy named as the authority, a confirm sentence repeated',
           _v, 'np_14, np_22, np_26, s2_08, the 36a5144 live replies', 'a TIN definition / how-to, a fee-only question, a MONTHLY rate beside a bound, an analysis citing a firm as an analysis, two different confirm sentences', _note)

    # ── 2026-11-17 decision 4 (PROGRESS 4at): D-FIDELITY-19 comparison fidelity + the VAT engine annualising a STATED AVERAGE monthly figure. PLANTED on the LIVE reply of build d644c71 (the founding specimen).
    try:
        from chike import fidelity as _f19, routing as _r19
        from chike import rules_engine as _re19
        _live19 = json.load(open(os.path.join(REPO, 'eval', 'results', 'batch3_deploy_live_2026_11_17.json'), encoding='utf-8'))['rows']
        _q19 = 'Kama biashara yangu inauza kwa wastani wa milioni 18 kila mwezi, hiyo hela ipo chini ya milioni 200 kwa mwaka?'
        _rep19 = next(r['reply'] for r in _live19 if r['q'] == _q19)
        _fixed19 = _f19.repair_comparisons(_rep19)
        _spec19 = {'the live reply compares 216M "chini ya" 200M and is flagged': bool(_f19.comparison_violations(_rep19)),
                   'the repair makes it true of its own figures and is idempotent': 'Hii ni zaidi ya kiwango cha milioni 200' in _fixed19 and not _f19.comparison_violations(_fixed19) and _f19.repair_comparisons(_fixed19) == _fixed19,
                   'a stated average resolves to monthly_average': (_r19.turnover_with_local_period(_q19) or (0, ''))[1] == 'monthly_average',
                   'the engine annualises 18M x 12 = 216M and says register': (lambda r: r.applicable is True and 'TZS 216,000,000' in r.working and '× 12' in r.working)(_re19.vat_registration_monthly_average(18_000_000))}
        _clean19 = [not _f19.comparison_violations('TZS 270,001 hadi 520,000: 8%. Zaidi ya TZS 270,000 lakini chini ya TZS 520,000.'),
                    not _f19.comparison_violations('Mauzo yako ya TZS 150,000,000 ni chini ya kizingiti cha TZS 200,000,000.'),
                    not _f19.comparison_violations('Mauzo ya TZS 200,000,000 ni zaidi ya TZS 200,000,000.'),
                    _r19.turnover_with_local_period('Nauza milioni 20 kwa mwezi, na mauzo yangu hayajafika milioni 200. Je VAT?') is None,
                    _r19.monthly_average_stated('Nauza milioni 18 kila mwezi. Je VAT?') is False]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code19 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired19 = 'fidelity.repair_comparisons(' in _code19 and 'rules_engine.vat_registration_monthly_average(' in _code19
        _v = ('FIRES' if (all(_spec19.values()) and all(_clean19) and _wired19) else 'NOT_WIRED' if (all(_spec19.values()) and all(_clean19)) else 'ERROR')
        _note = (f'specimens: {_spec19}; clean limbs (must all be True): {_clean19}; wired (comments stripped): {_wired19}. Priced (eval/results/price_d19_2026_11_17.json): D-FIDELITY-19 flags 1 of 2,398 stored replies (the founding specimen), 0 of 562 gold answers, 0 of 8,756 training pairs; '
                 'the monthly-average resolver resolves 1 of 8,605 held questions (the priced specimen), the single-amount route 0.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 decision 4: D-FIDELITY-19 comparison fidelity + VAT engine annualises a STATED AVERAGE monthly figure', 'fidelity',
           'a confident BACKWARDS comparison between two figures the reply itself states ("TZS 216,000,000 ... Hii ni chini ya kiwango cha milioni 200"); a stated average monthly turnover not compared with the 12-month threshold',
           _v, 'the live d644c71 reply to the 18M-a-month question', 'a correct comparison, ranges and bands, equal figures, a percentage, a BARE monthly rate (still asks), competing monthly/annual cues (still ask)', _note)

    # ── 2026-11-17 decision 1 (PROGRESS 4aw): the VAT engine reads an ANNUAL and a SIX-MONTH figure given together (eval_333 / eval_353 regressed at 8ff677a). PLANTED on the committed gold rows.
    try:
        from chike import routing as _r20
        from chike import rules_engine as _re20
        _g20 = {}
        for _fn in ('eval_questions_001', 'eval_questions_002_additions', 'eval_questions_003'):
            for _ln in open(os.path.join(REPO, 'eval', 'accuracy_gate', _fn + '.jsonl'), encoding='utf-8'):
                if _ln.strip():
                    _row = json.loads(_ln)
                    _g20[_row['id']] = _row
        _p333 = _r20.turnover_pair_with_periods(_g20['eval_333']['question_sw'])
        _p353 = _r20.turnover_pair_with_periods(_g20['eval_353']['question_sw'])
        _spec20 = {'eval_333 reads as (190M annual, 120M six-month)': _p333 is not None and int(_p333[0]) == 190_000_000 and int(_p333[1]) == 120_000_000,
                   'eval_353 reads as (199M annual, 99M six-month)': _p353 is not None and int(_p353[0]) == 199_000_000 and int(_p353[1]) == 99_000_000,
                   'eval_333 registers on the six-month limb': _re20.vat_registration_both_limbs(*_p333).applicable is True,
                   'eval_353 is below BOTH limbs': _re20.vat_registration_both_limbs(*_p353).applicable is False}
        _clean20 = [_r20.turnover_pair_with_periods('Mauzo yangu ni milioni 150 kwa mwaka na milioni 80 kwa mwaka. Je VAT?') is None,
                    _r20.turnover_pair_with_periods('Kizingiti cha VAT ni TZS 200,000,000 kwa mwaka au TZS 100,000,000 kwa miezi 6, sivyo? Je VAT?') is None,
                    _r20.turnover_pair_with_periods('Mauzo ni milioni 20 kwa mwezi na milioni 150 kwa mwaka. Je VAT?') is None,
                    _r20.turnover_pair_with_periods('Mauzo yangu hayajafika milioni 200 lakini ndani ya miezi 6 nimeuza milioni 110. Je VAT?') is None]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code20 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired20 = 'routing.turnover_pair_with_periods(' in _code20 and 'rules_engine.vat_registration_both_limbs(' in _code20
        _v = ('FIRES' if (all(_spec20.values()) and all(_clean20) and _wired20) else 'NOT_WIRED' if (all(_spec20.values()) and all(_clean20)) else 'ERROR')
        _note = (f'specimens: {_spec20}; clean limbs (must all be True): {_clean20}; wired (comments stripped): {_wired20}. Priced (eval/results/price_vat_pair_2026_11_17.json): 4 of 8,613 held questions read as a pair, all genuine two-figure questions, every verdict correct.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 decision 1: VAT engine tests an ANNUAL and a SIX-MONTH figure given together against their own limbs (eval_333 / eval_353)', 'routing',
           'a question that states an annual AND a six-month turnover answered by asking for the figures it already carries',
           _v, 'eval_333, eval_353 (committed gold rows)', 'same period twice, a monthly figure, the two statutory thresholds themselves, a bound plus one figure', _note)

    # ── 2026-11-17 (PROGRESS 4ax): D-FIDELITY-20, the company annual-return deadline (Companies Act Cap.212 R.E.2023: made up to the anniversary of incorporation, delivered within 28 days). PLANTED on the stored gate reply to eval_072.
    try:
        from chike import fidelity as _f20, clarification as _c20
        _gate20 = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'gate_production_c2143c0.json'), encoding='utf-8'))['rows']}
        _q20, _rep20 = _gate20['eval_072']['question_sw'], _gate20['eval_072']['generated']
        _topics20 = lambda q, b: [t for t, _ in _f20.body_contradicts_d16(q, b)]   # noqa: E731
        _spec20b = {'the stored eval_072 reply (12 months from registration) flags': 'brela_annual_return_deadline' in _topics20(_q20, _rep20),
                    'the restatement names the 28-day rule and the anniversary': all(x in _c20.CONSTANT_RESTATEMENTS['brela_annual_return_deadline'] for x in ('siku 28', 'maadhimisho'))}
        _clean20b = ['brela_annual_return_deadline' not in _topics20(_q20, 'Hakuna tarehe maalum ya 30 Septemba kwa annual returns za BRELA; tarehe inategemea tarehe ya kumbukumbu ya usajili (anniversary date).'),
                     'brela_annual_return_deadline' not in _topics20(_q20, 'Kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni; ukichelewa zaidi ya siku 28 kuna faini.'),
                     'brela_annual_return_deadline' not in _topics20('Return ya kodi ya mapato ya kampuni ni lini?', 'Annual return ya kodi ni ndani ya miezi 6 baada ya mwaka wa mapato.')]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code20b = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired20b = 'fidelity.body_contradicts_d16(' in _code20b
        _v = ('FIRES' if (all(_spec20b.values()) and all(_clean20b) and _wired20b) else 'NOT_WIRED' if (all(_spec20b.values()) and all(_clean20b)) else 'ERROR')
        _note = (f'specimens: {_spec20b}; clean limbs (must all be True): {_clean20b}; wired through the D-FIDELITY-16 fact-path replacement (comments stripped): {_wired20b}. Priced (eval/results/price_d20_2026_11_17.json): 2 of 2,427 stored replies (the specimen in both gates), 0 of 562 gold answers, 2 of 8,754 training pairs (the same pair, authored + export: its last sentences teach the 12-month claim).')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 D-FIDELITY-20: company annual-return deadline constant (28 days from the return date, not 12 months from registration)', 'fidelity',
           'a confident wrong annual-return deadline ("hasa ndani ya miezi 12 kutoka tarehe ya usajili wake") on the fact path',
           _v, 'the stored gate reply to eval_072 (c2143c0 and 0e11c3d)', 'a negation of 30 September, the anniversary / 28-day frame, a tax-return question, fee and penalty sentences', _note)

    # ── 2026-11-17 batch 3 (PROGRESS 4ay): D-FIDELITY-21 (a wrong GN 605A SECTOR count -> 16) and the NARROWED mixed-supply statement route (eval_039). PLANTED on the live replies / gold row of the targeted verification.
    try:
        from chike import fidelity as _f21, routing as _r21
        _live21 = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'targeted_gate4_2026_11_17.json'), encoding='utf-8'))['rows']}
        _gold21 = {}
        for _fn in ('eval_questions_001', 'eval_questions_002_additions', 'eval_questions_003'):
            for _ln in open(os.path.join(REPO, 'eval', 'accuracy_gate', _fn + '.jsonl'), encoding='utf-8'):
                if _ln.strip():
                    _row = json.loads(_ln)
                    _gold21[_row['id']] = _row
        _q117, _rep117 = _gold21['eval_117']['question_sw'], _live21['eval_117']['reply']
        _fixed21 = _f21.repair_gn605a_sector_count(_q117, _rep117)
        _spec21 = {'the live eval_117 reply says "sekta 15" and is repaired to 16': 'sekta 15' in _rep117 and 'sekta 16' in _fixed21 and 'sekta ndogo 46' in _fixed21,
                   'eval_039 (a plain goods-vs-services rate question) is NO LONGER diverted to the mixed-supply statement': _r21.fixed_statement_topic(_gold21['eval_039']['question_sw']) != 'vat_withholding_mixed_supply',
                   'a question naming a COMBINED sale still routes to it': _r21.fixed_statement_topic('Nauza bidhaa na huduma kwa ankara moja, VAT ya zuio inakatwaje?') == 'vat_withholding_mixed_supply'}
        _clean21 = [_f21.repair_gn605a_sector_count(_q117, 'Si sekta 15, ni sekta 16.') == 'Si sekta 15, ni sekta 16.',
                    _f21.repair_gn605a_sector_count('Mshahara wa chini wa GN 605A kwa sekta ya madini (sekta 10) ni ngapi?', 'Sekta 10 ni madini.') == 'Sekta 10 ni madini.',
                    _f21.repair_gn605a_sector_count(_q117, 'GN 605A inashughulikia sekta 16 na sekta ndogo 46.') == 'GN 605A inashughulikia sekta 16 na sekta ndogo 46.']
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code21 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired21 = 'fidelity.repair_gn605a_sector_count(' in _code21
        _v = ('FIRES' if (all(_spec21.values()) and all(_clean21) and _wired21) else 'NOT_WIRED' if (all(_spec21.values()) and all(_clean21)) else 'ERROR')
        _note = (f'specimens: {_spec21}; clean limbs (must all be True): {_clean21}; wired (comments stripped): {_wired21}. Priced (eval/results/price_d21_2026_11_17.json): 0 changes in 2,427 stored replies, 562 gold answers, 8,754 training pairs (only the live specimen).')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 batch 3: D-FIDELITY-21 GN 605A sector count (16) + the mixed-supply statement route narrowed to a COMBINED sale (eval_039)', 'fidelity',
           'a confident wrong sector count ("sekta 15") on the model path; a plain goods-vs-services rate question diverted to the mixed-supply 3:2 statement',
           _v, 'the live eval_117 reply and the eval_039 gold row (targeted verification, build e9e429e)', 'a negated count, a sub-sector number, a count already right, a mining-sector wage question, a question naming a combined sale', _note)

    # ── 2026-11-17 batch 3 addendum (PROGRESS 4ay item 8): D-FIDELITY-22, the VAT-withholding START DATE (Finance Act 2025 commences 1 July 2025; the 1 September 2025 proviso belongs to the 16% e-payment rate). PLANTED on the live eval_041 reply.
    try:
        from chike import fidelity as _f22, clarification as _c22
        _live22 = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'targeted_gate4_2026_11_17.json'), encoding='utf-8'))['rows']}
        _q22 = 'Je, utaratibu wa VAT withholding wa Finance Act 2025 ulianza kutumika tangu 1 Januari 2025?'
        _t22 = lambda q, b: [t for t, _ in _f22.body_contradicts_d16(q, b)]   # noqa: E731
        _spec22 = {'the live eval_041 reply (delayed to 1 Septemba 2025) flags': 'vat_withholding_start_date' in _t22(_q22, _live22['eval_041']['reply']),
                   'the restatement states 1 Julai 2025 and no deferral': all(x in _c22.CONSTANT_RESTATEMENTS['vat_withholding_start_date'] for x in ('1 Julai 2025', 'haina kuahirishwa'))}
        _clean22 = ['vat_withholding_start_date' not in _t22(_q22, 'VAT ya 16% kwa malipo ya kielektroniki inaanza 1 Septemba 2025.'),
                    'vat_withholding_start_date' not in _t22(_q22, 'Hapana. Utaratibu wa VAT withholding ulianza tarehe 1 Julai 2025, si 1 Septemba 2025.'),
                    'vat_withholding_start_date' not in _t22('Kiwango kipya cha NSSF kinaanza lini?', 'Kiwango kipya kinaanza kutumika tarehe 1 Septemba 2025.')]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code22 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired22 = 'fidelity.body_contradicts_d16(' in _code22
        _v = ('FIRES' if (all(_spec22.values()) and all(_clean22) and _wired22) else 'NOT_WIRED' if (all(_spec22.values()) and all(_clean22)) else 'ERROR')
        _note = (f'specimens: {_spec22}; clean limbs (must all be True): {_clean22}; wired through the D-FIDELITY-16 fact-path replacement (comments stripped): {_wired22}. Priced (eval/results/price_vat_withholding_sept_2026_11_17.json): the live specimen only; 0 of 562 gold answers, 0 of 8,754 training pairs.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-17 batch 3 addendum: D-FIDELITY-22 VAT-withholding start date (1 July 2025, no deferral; 1 September 2025 is the 16% e-payment rule)', 'fidelity',
           'a confident wrong start / deferral date for VAT withholding ("ulicheleweshwa hadi 1 Septemba 2025")',
           _v, 'the live eval_041 reply (targeted verification, build e9e429e)', 'the B2C e-payment 16% rule from 1 September 2025, a negation, the correct 1 July statement, an unrelated 1 September date', _note)

    # ── 2026-11-18 batch 4 (PROGRESS 4ba): the annual-return STATEMENT route and D-FIDELITY-23 ("46" as the sub-sector count of ONE GN 605A sector). PLANTED on the live replies of the 2026-11-17 batch-3 verification.
    try:
        from chike import fidelity as _f23, routing as _r23, clarification as _c23, answer_trace as _at23
        from chike.orchestrator import Orchestrator as _O23
        _live23 = {r['q']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'batch6_deploy_live_2026_11_17.json'), encoding='utf-8'))['rows']}
        _arp23 = {r['q']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'annual_return_phrasings_live_2026_11_17.json'), encoding='utf-8'))['rows']}
        _q46 = 'Sekta ya madini ina sekta ndogo ngapi kwenye GN 605A?'
        _rep46 = _live23[_q46]['reply']
        _qar = 'Annual return ya kampuni inatakiwa kuwasilishwa ndani ya muda gani?'
        class _B23:
            calls = 0
            def generate(self, prompt, params=None):
                _B23.calls += 1
                return _arp23[_qar]['reply']
        _o23 = _O23(_B23(), retriever=lambda q: ['x'], ooc_phrases=[], in_scope_phrases=[])
        _t23 = _at23.trace(_o23.answer(_qar))
        _spec23 = {'the live "siku 42" question routes to the statement, model-free': _r23.fixed_statement_topic(_qar) == 'brela_annual_return_deadline' and _t23['path'] == 'engine:fixed_statement' and _t23['model_calls'] == 0 and _B23.calls == 0,
                   'the live "46 in mining alone" reply flags (D-FIDELITY-23)': bool(_f23.gn605a_subsector_count_misstated(_q46, _rep46)),
                   'its restatement names the four mining rows and attributes 46 to PKF': all(x in _c23.CONSTANT_RESTATEMENTS['gn605a_mining_subsector_count'] for x in ('vipengele vinne', 'PKF', 'sekta 16'))}
        _clean23 = [_r23.fixed_statement_topic('Annual return ya BRELA ada ni ngapi?') != 'brela_annual_return_deadline',
                    _r23.fixed_statement_topic('Return ya kodi ya mapato ya kampuni ni lini?') != 'brela_annual_return_deadline',
                    _f23.gn605a_subsector_count_misstated('GN 605A inashughulikia sekta ngapi?', 'GN 605A inashughulikia sekta 16 na sekta ndogo 46.') == [],
                    _f23.gn605a_subsector_count_misstated('Kuna sekta ndogo ngapi kwenye GN 605A?', 'Kuna sekta ndogo 46 (takwimu ya PKF; Agizo halithibitishi).') == []]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code23 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired23 = 'fidelity.body_contradicts_d16(' in _code23 and '_answer_fixed_statement' in _code23
        _v = ('FIRES' if (all(_spec23.values()) and all(_clean23) and _wired23) else 'NOT_WIRED' if (all(_spec23.values()) and all(_clean23)) else 'ERROR')
        _note = (f'specimens: {_spec23}; clean limbs (must all be True): {_clean23}; wired (comments stripped): {_wired23}. Route blast radius (eval/results/sweep_annual_return_route_2026_11_18.json): 19 of 8,625 questions diverted, every one a deadline question. '
                 'Guard priced (eval/results/price_d23_2026_11_18.json): 1 flag in 13,401 texts, the live specimen; 25 other statements of 46 untouched.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-18 batch 4: the company annual-return statement route + D-FIDELITY-23 (46 as the sub-sector count of one GN 605A sector)', 'fidelity',
           'the model stating "siku 42" / "mwaka wa kalenda unaofuatia" for the BRELA annual-return deadline with the correct row at rank 1; "46 sub-sectors" attributed to the mining sector alone',
           _v, 'the live replies of the 2026-11-17 batch-3 verification (build 7b94236)', 'a BRELA fee / penalty-amount / form / how-to / definition question, the corporate income-tax return, the overall 46 total with and without its PKF caveat, a negation', _note)

    # ── 2026-11-22 (PROGRESS 4bb): D-FIDELITY-24, another sector's minimum wage (765,900, energy / international) stated as a MINING rate. PLANTED on the live reply of the 2026-11-18 batch-4 verification, VERBATIM.
    try:
        from chike import fidelity as _f24, clarification as _c24
        _live24 = {r['q']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'batch4_deploy_live_2026_11_18.json'), encoding='utf-8'))['rows']}
        _q24 = 'Mshahara wa chini wa sekta ya madini ni kiasi gani kwa mujibu wa GN 605A?'
        _rep24 = _live24[_q24]['reply']
        _spec24 = {'the live reply ("madini na nishati ... 765,900") flags': bool(_f24.mining_wage_misattributed(_q24, _rep24)),
                   'the restatement holds all four mining rates': all(f'{x:,}' in _c24.CONSTANT_RESTATEMENTS['gn605a_mining_wage'] for x in (333500, 397600, 595000, 695000))}
        _clean24 = [_f24.mining_wage_misattributed(_q24, 'Sekta ya madini: TZS 695,000.') == [],
                    _f24.mining_wage_misattributed(_q24, 'Madini: 695,000; nishati: 765,900.') == [],
                    _f24.mining_wage_misattributed('Kima cha chini cha nishati ni kiasi gani?', 'Kampuni za kimataifa ni TZS 765,900 na za ndani TZS 297,000.') == [],
                    _f24.body_contradicts_d16(_q24, _c24.CONSTANT_RESTATEMENTS['gn605a_mining_wage']) == []]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code24 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired24 = 'fidelity.body_contradicts_d16(' in _code24
        _v = ('FIRES' if (all(_spec24.values()) and all(_clean24) and _wired24) else 'NOT_WIRED' if (all(_spec24.values()) and all(_clean24)) else 'ERROR')
        _note = (f'specimens: {_spec24}; clean limbs (must all be True): {_clean24}; wired through the D-FIDELITY-16 fact-path replacement (comments stripped): {_wired24}. '
                 'Priced (eval/results/price_d24_2026_11_22.json): 1 flag in 13,414 texts, the live specimen; the 5 texts stating a mining rate untouched.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-22: D-FIDELITY-24 another sector\'s minimum wage stated as a mining rate (765,900 energy / international)', 'fidelity',
           'a confident wrong GN 605A rate on the fact path ("madini na nishati ... karibu TZS 765,900"); mining has four rates, 333,500 to 695,000',
           _v, 'the live reply of the 2026-11-18 batch-4 verification (build 1c7582c), verbatim', 'each of the four mining rates, a correct energy answer, a per-subject list, a negation, a non-wage text, the restatement itself', _note)

    # ── 2026-11-22 (PROGRESS 4bc): the SDL routing + headcount + NSSF party fixes and D-FIDELITY-25, founded on the two WRONG controls of the preliminary Gate 2 run (gp_24, gp_22). PLANTED on the live replies, VERBATIM.
    try:
        from chike import fidelity as _f25, clarification as _c25, routing as _r25
        _gp = {r['id']: r for r in json.load(open(os.path.join(REPO, 'eval', 'results', 'gate2_prelim_live_2026_11_22.json'), encoding='utf-8'))['rows']}
        _q24, _rep24 = _gp['gp_24']['question'], _gp['gp_24']['reply']
        _q22 = _gp['gp_22']['question']
        _spec25 = {'gp_24 now routes to the SDL engine (was none)': _r25.detect_intent(_q24) == 'sdl',
                   'gp_24 states a headcount of 12 to the extractor': _r25.swn.sole_headcount(_q24) == 12,
                   'the live gp_24 reply (SDL not payable at 12 employees) flags (D-FIDELITY-25)': len(_f25.sdl_denied_above_threshold(_q24, _rep24)) == 2,
                   'gp_22 resolves to the EMPLOYER share (was employee)': _r25.nssf_party(_q22) == 'employer'}
        _clean25 = [_r25.detect_intent('Kama mfanyakazi anafikisha umri wa miaka 60, je bado anatakiwa kuchangia NSSF?') == 'none',
                    _r25.detect_intent('Kizingiti cha SDL ni wafanyakazi 4, sivyo?') == 'none',
                    _r25.nssf_party('Nilipe SDL, NSSF, PAYE na WCF kwa mfanyakazi mmoja mwenye TZS 800,000 — nionyeshe vyote.') == 'total',
                    _f25.sdl_denied_above_threshold('Nina wafanyakazi 12. Je, nalipa SDL?', 'Ndiyo. Una wafanyakazi 12 (10 au zaidi), hivyo SDL inatozwa.') == [],
                    _f25.body_contradicts_d16(_q24, _c25.CONSTANT_RESTATEMENTS['sdl_applies_at_threshold']) == []]
        with open(os.path.join(REPO, 'chike', 'orchestrator.py'), encoding='utf-8') as _f:
            _code25 = '\n'.join(ln.split('#', 1)[0] for ln in _f.read().splitlines())
        _wired25 = 'fidelity.body_contradicts_d16(' in _code25
        _v = ('FIRES' if (all(_spec25.values()) and all(_clean25) and _wired25) else 'NOT_WIRED' if (all(_spec25.values()) and all(_clean25)) else 'ERROR')
        _note = (f'specimens: {_spec25}; clean limbs (must all be True): {_clean25}; wired through the D-FIDELITY-16 fact-path replacement (comments stripped): {_wired25}. '
                 'Blast radius: eval/results/sweep_sdl_party_routing_2026_11_22.json, sweep_headcount_copula_2026_11_22.json; guard priced (eval/results/price_d25_2026_11_22.json): 2 flags in 13,449 texts, both the specimen sentences.')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:160]}'
    record('2026-11-22: SDL routing (first-person applicability, number-free threshold ask) + noun-first headcount + NSSF employer party + D-FIDELITY-25 (SDL denied above the threshold)', 'routing+fidelity',
           'a 12-employee employer told SDL is not payable (route none, rank-1 fact contradicted); the EMPLOYER share question answered with the EMPLOYEE share ("kwa mfanyakazi" matched the cue "wa mfanyakazi")',
           _v, 'the two WRONG controls of the preliminary Gate 2 run, live replies verbatim', 'a third-person "anatakiwa kuchangia", a threshold PREMISE check, an all-levies question, a correct SDL verdict, the restatement itself', _note)

    # ── THE AUTO-SEND ROUTE ALLOWLIST, 2026-11-16 (a narrowing of the R7 amendment) ──────
    try:
        _spec = importlib.util.spec_from_file_location('_hc_audit', os.path.join(REPO, 'chike-whatsapp', 'handler_core.py'))
        _hc = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_hc)
        _base = {'status': 'pending', 'draft': 'x', 'engine_working': 'w', 'facts': [], 'model_calls': 0, 'guards': [],
                 'fallback': False}
        _ok = _hc.engine_only_verdict(dict(_base, answer_path='engine:vat_registration'))[0]
        _fixed = _hc.engine_only_verdict(dict(_base, answer_path='engine:fixed_statement'))[0]
        _unknown = _hc.engine_only_verdict(dict(_base, answer_path='engine:brand_new_route'))[0]
        _v = 'FIRES' if (_ok and not _fixed and not _unknown) else ('OVERBROAD' if not _ok else 'INERT')
        _note = (f'a model-free allowed engine route is eligible: {_ok} (positive control); the fixed-statement route is eligible: '
                 f'{_fixed} (must be False); an unknown engine route is eligible: {_unknown} (must be False, fail closed).')
    except Exception as _exc:
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:120]}'
    record('AUTO-SEND route allowlist', 'autosend',
           'a model-free engine route not explicitly allowed (the fixed statutory statements, or any new route) sending unreviewed',
           _v, 'engine:fixed_statement with every other condition satisfied', 'engine:vat_registration, same item', _note)

    # ── THE PREMISE RESOLVER (2026-10-10) ────────────────────────────────────────────────
    # ⚠️ NOT A FIDELITY GUARD. It does not flag or blank anything — it CORRECTS a lead, and on
    # a proposition mismatch it withholds one. So "fires" means "changed the answer where it
    # should and left it alone where it should not", and both limbs are needed: a resolver
    # that re-led everything would destroy every correct positive yes/no in the corpus.
    try:
        from chike.model_abstraction import FakeBackend as _FB
        from chike.orchestrator import Orchestrator as _Orch
        from chike.rules_engine import premise as _pm

        def _ans(q):
            return (_Orch(backend=_FB(scripted_reply=''),
                          retriever=lambda _q: []).answer(q).text or '')

        _neg = _ans('nina wafanyakazi 15 je SDL hainihusu')          # verdict says it applies
        _pos = _ans('nina wafanyakazi 15 je SDL inanihusu')
        _mismatch = _ans('Tunachangia NSSF kwa wafanyakazi 15, je WCF nayo ni lazima?')
        _planted = _neg.startswith('Hapana.')
        _clean = _pos.startswith('Ndiyo.')
        _withheld = not _mismatch.startswith(('Ndiyo', 'Hapana'))
        _v = 'FIRES' if (_planted and _clean and _withheld) else 'INERT'
        _note = (f'planted negated premise re-led to a DENIAL: {_planted}; positive premise '
                 f'left byte-identical: {_clean}; proposition mismatch withheld its particle: '
                 f'{_withheld}. Measured blast radius over all 2,484 corpus questions: 3 rows '
                 f'moved, 0 control violations (eval/results/'
                 f'premise_polarity_sweep_2026_10_10.json). The mirror sweep went SAME_LEAD '
                 f'37 -> 1 and FLIPS 1 -> 51.')
        if not _pm.OBLIGATION_APPLIES in _pm._COMPATIBLE.get(_pm.IS_VOLUNTARY, ()):
            _note += (' IS_VOLUNTARY is not compatible with OBLIGATION_APPLIES, which is the '
                      'non-compatibility eval_394 was about.')
    except Exception as _exc:                                            # noqa: BLE001
        _v, _note = 'ERROR', f'{type(_exc).__name__}: {str(_exc)[:120]}'
    record('premise resolver (yes/no lead vs asserted premise)', 'routing',
           'a deterministic yes/no lead answering a premise the question did not assert — '
           'the class behind eval_393, eval_394 and 37 of 65 polarity pairs, including a '
           'compulsory levy declared voluntary in the engine\'s own voice',
           _v, 'a negated applicability premise against a verdict that contradicts it, plus '
               'extract_184\'s real proposition mismatch',
           'a POSITIVE premise, which must come back byte-identical — a resolver that re-led '
           'everything would destroy every correct yes/no in the corpus',
           _note)

    record('chike-inference /health (build + served-index digest)', 'infrastructure',
           'a deploy that did not reach production, or a WARM GPU container serving an older '
           'index behind a freshly-deployed web tier — the R16 hazard that previously could '
           'only be probed for',
           'OBSERVED', 'not plantable offline -- it needs the live app',
           'exercised live 2026-10-08 and every limb reported correctly',
           'EXERCISED LIVE 2026-10-08, FIRST USE, ALL FOUR LIMBS TRUE: build 5d1ed71 == the '
           'deployed commit; build_matches true (web and GPU tiers agree, so no warm '
           'container); served rag_facts_text_sha256 19bcfabb... == EXPECTED_SERVED_SHA256 in '
           'tests/test_inference_health_endpoint.py; rag_rows_loaded 184 == '
           'config_rag_fact_count. Recorded in eval/results/fee_band_guard_live_2026_10_08'
           '.json. ⚠️ UPGRADED FROM NOT_EXERCISABLE, whose note read "the deploy that makes '
           'it answerable has not been run" -- true when written hours earlier and FALSE the '
           'moment the deploy happened. A note that describes a pending action is a note that '
           'goes stale the instant the action is taken, which is R30 exactly, so it is '
           'rewritten here rather than left to be read as current. '
           '⛔ AND THE FAILURE DIRECTION HAS NOW BEEN SEEN LIVE TOO, WHICH THE FIRST '
           'VERSION OF THIS NOTE SAID COULD ONLY BE PLANTED. A redeploy WITHOUT `app stop` '
           '(done deliberately, to avoid a second downtime window for a label) left the WEB '
           'container warm while the GPU container was replaced: web build 5d1ed71, gpu build '
           '3659a06, build_matches FALSE. That is the exact R16 warm-container hazard this '
           'limb was built for, caught on its first real opportunity and WITHOUT PLANTING '
           'ANYTHING -- and it is the one state no offline test could have produced. Nothing '
           'behavioural was stale (the served digest still matched, and the GPU tier does all '
           'the answering), which is precisely why it needed a check: a label-only staleness '
           'is the kind that gets tolerated until it is covering something real. Resolved by '
           'waiting out the 300s scaledown with no traffic rather than by a second `app '
           'stop`. So BOTH directions of this control are now evidenced on live traffic.')


def main():
    print('CONTROL FIRE AUDIT — planting the thing each control exists to catch\n')
    with tempfile.TemporaryDirectory() as tmp:
        print('LAYER 1 — repo / pipeline gates')
        audit_repo_gates(tmp)
        print('LAYER 2 — gates needing redirected constants')
        try:
            audit_patched_gates(tmp)
        except Exception as exc:
            record('layer2', 'repo_gate', '', 'ERROR', '', '', f'{type(exc).__name__}: {exc}')
        print('LAYER 3 — runtime controls')
        try:
            audit_runtime()
        except Exception as exc:
            record('layer3', 'runtime', '', 'ERROR', '', '', f'{type(exc).__name__}: {exc}')
        print('LAYER 4 — not exercisable offline (listed, not dropped)')
        audit_unexercisable()

    from collections import Counter
    tally = Counter(r['verdict'] for r in RESULTS)
    blob = {
        # ⛔ WAS THE LITERAL '2026-08-24' FOR SIX WEEKS, so every re-run stamped itself with the
        # date of the FIRST run. A census that cannot say when it was taken is read as current
        # whenever it is read -- and this one is cited as evidence that no control is inert. The
        # same shape as the stale pins (R18 incident 1) and as the CLAUDE.md worked example that
        # taught a superseded figure for five weeks: the artifact asserted, and nothing it
        # asserted could go out of date visibly.
        'audited': __import__('datetime').date.today().isoformat(),
        'first_audited': '2026-08-24',
        'harness': 'eval/controls/audit_control_fires.py',
        'method': 'R23 applied to controls: plant the thing each control exists to catch '
                  '(POSITIVE, must block) and a clean case (NEGATIVE, must pass). A control '
                  'needs both to count as working.',
        'prompted_by': 'the pre-push secret scan, which invoked scan_for_keys.py bare and so '
                       'scanned zero files on every push in this project\'s history, while a '
                       'passing test certified it by checking the hook mentioned the script.',
        'tally': dict(tally),
        'audit_self_corrections': [
            {'control': 'check_locked_facts.py', 'first_verdict': 'INERT',
             'cause': "the specimen said 'Faini ya OSHA ni TZS 500,000' but the locked pattern "
                      "is `osha.*faini.*TZS 500,000` — WORD ORDER. Reversing it fires."},
            {'control': 'check_eval_split.py', 'first_verdict': 'INERT',
             'cause': 'the specimen used a `messages` chat shape; the real SFT format is '
                      'instruction/input/output/system (confirmed against the 4,096-row '
                      'train_sft.jsonl). With the right shape it fires.'},
            {'control': 'classification.classify (OOC)', 'first_verdict': 'INERT',
             'cause': "the specimen ('nikiuza hisa za kampuni') contained no phrase that is "
                      "actually on the list — bare `hisa` was deliberately rejected by R17. "
                      "A specimen containing 'faida ya mtaji' fires."},
            {'control': 'coverage gate', 'first_verdict': 'logic broken',
             'cause': 'the specimen asked about MINING ROYALTIES, which the OOC classifier '
                      'handles; UNCOVERED_AUTHORITIES holds council levies, fire, weights, '
                      'TMDA, TBS and land rent. A council-levy specimen resolves correctly.'},
            {'control': 'D-FIDELITY-1', 'first_verdict': 'INERT',
             'cause': "the specimen used 'SDL yako ni TZS 500,000'. A bare 'ni' is not in "
                      "_ASSERT_CONNECTORS by design. With '=' it fires. KEPT AS A SCOPE NOTE: "
                      "the plainest Swahili assertion form is outside this guard."},
            {'control': 'D-FIDELITY-6', 'first_verdict': 'OVERBROAD',
             'cause': 'the specimen paraphrased the committed probe rg_01, dropping five words '
                      "('ya jumla ya mishahara') and pulling NSSF's 20 inside WCF's ±60-char "
                      'window. The verbatim probe passes clean. KEPT AS A ROBUSTNESS NOTE: the '
                      'proximity window is sensitive to wording at that distance.'},
        ],
        'self_correction_lesson':
            'SIX of the first eight adverse verdicts were BAD SPECIMENS, not defects. An audit '
            'that reported them unchecked would have raised four inert controls and one '
            'overbroad guard, all false. A control audit needs the same discipline as the '
            'controls it audits: when a control fails to fire, the FIRST hypothesis is that the '
            'specimen is wrong, and it must be eliminated before the finding is recorded.',
        'controls': RESULTS,
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(blob, f, ensure_ascii=False, indent=2)
    print(f'\n=== {dict(tally)}')
    print(f'[saved] {OUT}')


if __name__ == '__main__':
    main()
