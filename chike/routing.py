"""Router — decide COMPUTE (rules engine) vs FACT (RAG) for one sub-question, and, for
compute, WHICH levy.

Adopted from ADR 0001 Phase 0 (docs/decisions/0001-...): the embedding and broad-keyword
routers were rejected (embedding misrouted OOC questions into compute with false confidence
and was boundary-blind; broad keyword had poor precision). The validated design is
Candidate C — a deterministic lexical router that separates compute-INTENT from topic by
requiring a money 'how-much' cue together with payroll context, NOT topic words alone.

This module is the deterministic routing layer. It is a UNION of two paths:

  1. EXPLICIT path — an explicit levy identifier (sdl/nssf/paye/wcf) + a number. Preserves the
     v15/stub behaviour for tax-named questions and the 400-gate control recall (those questions
     all name their levy). High precision on named questions.

  2. NATURAL path (Candidate C) — no levy is named, so intent is inferred from the combination
     {a number} + {payroll context} + {a money 'how-much' cue}. The levy is then read off the
     generic obligation words (pensheni->nssf, ufundi->sdl, kodi ya mapato->paye, fidia->wcf);
     if the cue is generic/multi ('makato yote') the intent is 'ambiguous_multi' (compute-intent,
     specific levy unresolved -> the compute path clarifies which one). If NO levy/obligation
     word is present at all, the {number + payroll + money-ask} combination is not treated as
     compute-intent (the number may be incidental, e.g. a gazette 'GN 605A') -> fact/RAG.

Everything here is pure string logic — no model call, no network, no GPU — so routing is free
and fully offline-testable. The model (SlotExtractor) is consulted only AFTER a compute route,
to extract field values (unchanged). The two natural questions this deterministic layer cannot
catch (net-take-home phrasing without an explicit 'kiasi gani'; a compute question whose only
number is a Swahili number-word) are the documented residual that the extractor-emitted-intent
backstop (ADR Phase A, needs GPU) is intended to close; they are NOT silently mis-answered — they
fall through to the fact/RAG path, the same honest failure as the current stub.
"""

import re

from . import swahili_numbers as swn
from . import goods_named

# The rules-engine computation types. 'ambiguous_multi' is compute-intent with an
# unresolved specific levy; 'none' means fact/RAG. 'minimum_wage' is not a levy — see path 3
# in detect_intent and chike/rules_engine/minimum_wage.py. 'corporate_tax'/'partnership_tax'
# are rate statements, not levies — see path 1b below and chike/rules_engine/corporate_tax.py.
COMPUTE_TYPES = ("sdl", "nssf", "paye", "wcf", "minimum_wage", "corporate_tax",
                 "partnership_tax", "rent_wht", "fixed_statement")

# --- explicit identifiers (path 1) ------------------------------------------
_EXPLICIT = {
    "sdl": [r"\bsdl\b", r"skills development"],
    "nssf": [r"\bnssf\b"],
    "paye": [r"\bpaye\b", r"\bp\.?a\.?y\.?e\b"],
    "wcf": [r"\bwcf\b"],
}

# --- natural-path cues (path 2, Candidate C) --------------------------------
# Generic obligation words -> levy. Ordered so a more specific cue wins; generic
# deduction words ('makato','michango') map to ambiguous_multi, not a single levy.
# ORTHOGRAPHIC VARIANTS (2026-08-14, dh->z). THE OBSERVED MISS: a real user wrote "mfuko wa
# hifazi ya jamii". No cue matched, detect_intent returned none, and the question fell to the
# fact path, which answered "TZS 20,000" against a stated salary of TZS 800,000 — the correct
# employer share was TZS 80,000. The figure was extracted correctly (parse_amounts read "laki
# nane" as 800000) and nssf_party read "employer"; ONE MISSPELLING was the entire blocker.
# Hand-written per phrase, never generated — see tests/test_orthographic_variants.py.
_LEVY_CUES = [
    # A2 (2026-08-15): `kwenye mfuko` — money going INTO the fund. Bare `mfuko` was measured
    # and rejected: it is 29 corpus rows (pocket/bag/any fund) against the SAME 2 route
    # changes, so the narrowing costs nothing in coverage and removes 20 rows of surface.
    ("nssf", ["pensheni", "uzeeni", "hifadhi ya jamii", "mchango wa hifadhi",
              "mfuko wa hifadhi", "akiba ya baadaye",
              "hifazi ya jamii", "mchango wa hifazi", "mfuko wa hifazi",
              "kwenye mfuko"]),
    ("sdl", ["ufundi", "ujuzi", "mafunzo", "maendeleo ya ujuzi", "kuendeleza wafanyakazi"]),
    ("wcf", ["fidia", "bima ya ajali", "bima ya majeraha", "majeraha kazini", "ajali kazini"]),
    # ROUTING-GAP-PAYE: PAYE's everyday word is 'kodi' (tax), which is in neither the original
    # PAYE cues nor _GENERIC_LEVY, so ordinary "tax deducted from salary" phrasings mis-routed to
    # fact and the model free-computed a wrong figure (edge_04 "kodi ya serikali inayokatwa";
    # edge_05 "kodi yake"). These everyday phrasings are added so such questions reach paye compute
    # (and thus the D-PAYE-1 non-resident branch + the D-FIDELITY-1 guard). They only participate in
    # path 2, which already requires {number + payroll context + money-ask}, and the OOC classifier
    # runs BEFORE routing (so property/capital-gains/etc. 'kodi' questions are intercepted first) —
    # so these can only fire on an in-scope salary-context money-ask, which is PAYE. Offline sweep
    # over 400+20: routes exactly edge_04/edge_05 -> paye, zero other routing changes on the 400.
    # PREREQ-2 follow-up: 'kodi ya MISHAHARA' (plural) was missing while the singular 'kodi ya
    # mshahara' was present — the same singular/plural inflection gap Run 3 identified in the
    # levy cues. nat_18 ("...kodi ya mishahara yao ni ngapi") therefore routed to fact and
    # never reached the per-individual PAYE shape that pattern B had just built to answer it.
    # Sweep over 532: matches nat_18 (and its gp_05 probe twin) only. The OOC classifier runs
    # BEFORE routing, so a property/capital-gains 'kodi' is intercepted upstream and cannot
    # reach this cue.
    # A2 (2026-08-15): what the GOVERNMENT takes from a wage, and what is SENT to TRA on a
    # wage — the everyday phrasings for PAYE that name no tax at all. Each is one observed
    # failure; see the A2 note below on why that is the honest ceiling here.
    #
    # `serikali` bare is 80 corpus rows and `kwa tra` is 34; verb-qualified they are ONE row
    # each, with identical route coverage. The levy is PAYE and not `ambiguous_multi` because
    # what the government takes FROM a salary is income tax: NSSF goes to a fund rather than
    # to the state, and SDL is paid by the employer rather than deducted from the wage.
    ("paye", ["kodi ya mapato", "kodi ya mshahara", "kodi ya mishahara", "mapato ya ajira",
              "kodi ya serikali", "kodi ya kipato", "kodi ya ajira",
              "kodi inayokatwa", "kodi ya mfanyakazi", "kodi yake",
              "serikali inachukua", "peleka kwa tra"]),
# WITHHELD: `serikali inakata`. It is the exact sibling of `serikali inachukua` above, it is
# corpus-attested (rc_10), and it is NOT ADDED — because routing that row to compute would be
# WORSE than leaving it on the fact path.
#
#   rc_10  "Ninalipwa laki mbili na hamsini kwa mwezi. Je serikali inakata kiasi gani...?"
#          gold: PAYE on 250,000 -> ZERO, below the 270,000 band.
#          sole_plausible_amount("laki mbili na hamsini") -> 5,200,000
#
# The parser reads `mbili na hamsini` as 52 and multiplies by laki. Even the unambiguous
# "laki mbili na hamsini ELFU" parses to 5,200,000. Routed to PAYE that yields roughly
# TZS 1,388,000 — served WITH A DETERMINISTIC WORKING to somebody who owes nothing. A wrong
# number on the fact path is bad; the same wrong number carrying the engine's authority is
# worse, so the cue waits for the parse.
#
# This is a PRE-EXISTING parser defect that the A2 cue merely UNMASKS, and it is its own item:
# `laki <n> na <m>` affects every money extraction in the product, so it needs its own sweep
# and cannot ride along here. test_the_withheld_serikali_inakata_cue_still_names_a_live_defect
# fails the moment the parse is fixed, which is when this line should be deleted.
]
_GENERIC_LEVY = ["makato", "michango", "tozo", "malipo kwa serikali", "kulipa serikali",
                 "kwa serikali"]

# ===========================================================================
# CONCORD CLOSURE (2026-08-15) — the classes below are CLOSED, so they are closed here.
# ===========================================================================
# Every cue list in this file grew one observed failure at a time. That is fine for open
# lexical sets, where you cannot know the next word a user will invent. It is a defect for
# CLOSED grammatical classes, which can be enumerated from the grammar in one sitting — and
# Swahili concord is exactly such a class. An audit found 11 of 37 members handled: the
# high-frequency member of each class present, the rest absent, which is the signature of
# failure-driven growth rather than of design.
#
# TWO PARADIGMS ARE CLOSED HERE:
#   possessive  -angu (my) <-> -etu (our), agreeing in noun class:
#               wangu/wetu, yangu/yetu, langu/letu, changu/chetu, vyangu/vyetu, zangu/zetu
#   subject     ni- (I) <-> tu- (we), fused with tense:
#               nina-/tuna-, nime-/tume-, nili-/tuli-, nita-/tuta-
#
# CLOSURE IS LINEAR, NOT QUADRATIC — the reason this was affordable. Concord is FUNCTIONAL:
# `mauzo` takes `yangu`/`yetu` and nothing else; `mauzo langu` is ungrammatical, not an
# unhandled variant. So each cue gains exactly ONE counterpart. The cross-product fear
# (10 nouns x 15 possessives = 150) is not a real cost.
#
# 27 OF 58 DERIVED COUNTERPARTS WERE ALREADY MATCHED, AND ONLY BY LUCK. Cue lists match with
# `phrase in text`, and the colloquial 1sg present `na-` is a substring of the 1pl `tuna-`:
# "tunauza" already matched "nauza", "tunachangia" already matched "nachangia". The luck
# runs out at every other tense — `nime-`/`nili-`/`nita-` are NOT substrings of
# `tume-`/`tuli-`/`tuta-`. So the router understood "we pay" and never understood "we PAID"
# or "we WILL pay", and no failure log would have named that pattern. Only the paradigm does.
# The additions below are the 29 that are NOT already matched; the test asserts RECOGNITION,
# not list membership, so the 27 free ones do not become 27 lines of noise.
# (`tumemuajiri` was in the lucky set via the NOUN `muajiri` = employer — coincidence, not
# morphology. It is the fragile kind and the test's recognition check is what holds it.)
#
# Blast radius over 5,510 corpus questions: ONE route change, and it is the live SDL wrong
# answer moving none -> sdl. 38 of the additions have zero corpus occurrences, which is why
# eval/refusal_gate/concord_1pl_in_scope_020.jsonl exists (R17: a clean sweep over a corpus
# that lacks the vocabulary is not evidence).
# ===========================================================================

# ===========================================================================
# OBJECT CONCORD (2026-08-15) — the THIRD person-marking paradigm, and the one the
# 2026-08-15 audit did not enumerate.
# ===========================================================================
# Swahili marks the OBJECT with an infix between the tense marker and the verb stem, and the
# class is CLOSED — exactly five members:
#
#     wa-na-NI-kata     they deduct from ME        -ni-  1sg   <- nat_08, live and wrong
#     wa-na-KU-kata     they deduct from YOU       -ku-  2sg
#     wa-na-M-kata      they deduct from HIM/HER   -m-   cl.1  (-mw- before a vowel)
#     wa-na-TU-kata     they deduct from US        -tu-  1pl
#     wa-na-WA-kata     they deduct from THEM      -wa-  cl.2
#     i-na-NI-anza      it starts on ME                        <- nat_04, live and wrong
#
# `_APPLICABILITY_CUES` already closed it for ONE verb (`-nihusu`/`-kuhusu`/`-tuhusu`), so the
# discipline existed in this file and had been applied in exactly one place — and even there
# only three of the five members were present.
#
# WHY THIS IS A REGEX AND NOT A CUE LIST, WHICH IS THE WHOLE SAFETY ARGUMENT.
# The obvious closure — put the bare infix+stem in the list, so one substring covers the
# inflection family (R17 step 4) — is UNSAFE HERE, and measurably so. Swept over 5,549 corpus
# questions, four of the five bare forms nest inside ordinary Swahili words:
#
#     `wakat`  ->  116 hits, ALL of them `waKATi` (time/when)
#     `mkat`   ->   36 hits, ALL of them `MKATaba` (employment contract)
#     `kukat`  ->   48 hits, ALL of them `kukata` (the infinitive, no object at all)
#     `nikat`  ->   12 hits, 6 of them `nikatae` (if I refuse)
#     `kuhusu` ->  154 hits, ALL of them the PREPOSITION "about"
#
# and a fifth trap has nothing to do with morphology: `lini anza` ("WHEN does it start")
# written as one word is `linianza`, which any `-ni-anza` substring cue reads as object
# concord. This is the FOURTH instance of the substring-nesting hazard CLAUDE.md records
# (`waajiri`/`wajiri`, `naagiza`/`tunaagiza`, `si mkazi`/`si mkazi wa kudumu`) and the first
# where it was found BEFORE shipping rather than after.
#
# Requiring the HOST — a subject prefix fused with a tense marker, or the tenseless habitual
# `hu-`/infinitive `ku-`/negative `ha-` — kills every one of those. `wakati` has no tense
# marker after `wa`; `mkataba` has no host at all; `kukata` has no infix between `ku` and the
# stem; `linianza` has `ni` where a tense marker must be. The host is not decoration, it is
# the discriminator.
#
# THE HONEST LIMIT, stated because the handover overstated it. The INFIX class is closed; the
# VERB it attaches to is not. So this cannot be a generic object-concord detector — each stem
# is named. The handover's "52 eval / 385 train rows exercise this" came from a bare
# `(na|me|li|ta)(ni|ku|tu)` scan and is noise: `kaMPUNI`, `kiWAngo`, `kuTUmika`, `waKATi`,
# `inaMAANisha` all match it and none contains an object infix. Host-qualified, the corpus
# carries ~120 real occurrences and `-husu` alone is ~78 of them. The sweep below is
# therefore real evidence for `-husu` and NEARLY BLIND for `-kata` and `-anza` — which is the
# SAFETY-2 situation after all, and why the authored probes are load-bearing, not a ritual.
_OBJECT_INFIX = ("ni", "ku", "m", "tu", "wa")
# `-m-` is `-mw-` before a vowel-initial stem (inamwanza) and is commonly written `-mu-`
# before a consonant (inamuhusu). Both are the SAME class member, not extra ones.
_OBJECT_INFIX_ALT = {"m": ("m", "mu", "mw")}
# HOSTS — what must sit in front of the infix for it to BE an infix. Three shapes, kept
# SEPARATE rather than folded into one alternation, and the separation is the safety property:
#
#   affirmative  subject prefix + tense marker        wa+na+NI+kata, i+ta+NI+anza
#   negative     ha- + optional subject + neg tense   ha+i+NI+husu, ha+ku+NI+husu
#   tenseless    hu- (habitual), ku- (infinitive)     hu+NI+kata, ku+NI+husu
#
# THE NEGATIVE BRANCH EXCLUDES `-ku-` AS AN OBJECT, AND THE SWEEP IS WHY. The first version
# put the negative tense in an OPTIONAL slot inside one shared host, and `haKUkata` /
# `haiKUkata` ("did NOT deduct", 4 corpus rows) matched anyway — the regex simply backtracked,
# declined to spend `ku` on the tense slot, and spent it on the object slot instead. An
# optional group cannot forbid anything. The `ku` in `hakukata` is the negative PAST MARKER
# and the word contains no object at all.
#
# The cost of the exclusion is `hakukuhusu` ("it did not concern YOU"), which is now unmatched.
# That is a deliberate trade: the form is vanishingly rare, and it is genuinely ambiguous with
# the tense reading even to a human reader, whereas `hakukata` is common and unambiguously not
# object concord. Narrowest form that closes the case, per R17.
_OC_AFFIRMATIVE = r"(?:ni|u|a|tu|m|wa|i|zi|li|ya|ki|vi)(?:na|me|li|ta|ki)"
_OC_NEGATIVE = r"ha(?:tu|wa|ni|u|i|zi|li|ya|ki|vi)?(?:ku|ta|ja|li)?"
_OC_TENSELESS = r"(?:hu|ku)"


def _object_concord(stem: str, vowel_initial: bool = False) -> str:
    """Regex source matching every object-concord form of one verb stem.

    ALL FIVE MEMBERS, ALWAYS — the point of writing the class out is that it cannot be
    half-populated by accident, which is how `_APPLICABILITY_CUES` came to hold three of five
    and how `_NSSF_EMPLOYEE_CUES` came to hold none."""
    infixes = []
    for member in _OBJECT_INFIX:
        for form in _OBJECT_INFIX_ALT.get(member, (member,)):
            # -m- surfaces as -mw- before a vowel and as bare -m-/-mu- before a consonant.
            if vowel_initial and member == "m" and form == "m":
                continue
            if not vowel_initial and form == "mw":
                continue
            infixes.append(form)
    alt = "|".join(sorted(set(infixes), key=len, reverse=True))
    # `ku` is dropped from the negative branch only — see the _OC_NEGATIVE note above.
    alt_no_ku = "|".join(sorted(set(infixes) - {"ku"}, key=len, reverse=True))
    return "|".join((
        rf"\b{_OC_AFFIRMATIVE}(?:{alt}){stem}",
        rf"\b{_OC_NEGATIVE}(?:{alt_no_ku}){stem}",
        rf"\b{_OC_TENSELESS}(?:{alt}){stem}",
    ))


# Payroll context: the question is about wages/employees (needed for a payroll levy).
_PAYROLL_CTX = ["mshahara", "mishahara", "mfanyakazi", "wafanyakazi", "waajiriwa",
                "watumishi", "analipwa", "ninalipa", "kumlipa", "ajira", "payroll", "mlipwa",
                # Informal employment phrasing (item 3 / edge_p02): real users describe
                # employing/paying staff without a formal payroll word ("nimemuajiri msichana
                # wa kazi", "nina vibarua", "namlipa fundi"). Extends the ROUTING-GAP-PAYE class
                # (3144a98 added levy cues; this closes the payroll-context gate). Blast-radius
                # sweep over 400 gate + 15 probe: routes edge_p02 none->paye (correct compute
                # = TZS 78,000), ZERO other routing changes.
                "kuajiri", "niliajiri", "nimeajiri", "nimemuajiri", "nimemwajiri", "kumuajiri",
                "kumwajiri", "muajiri", "mwajiri", "waajiri", "kibarua", "vibarua", "mtumishi",
                # CONCORD: 1pl counterparts. `tunalipa` is the one with corpus presence
                # (17 rows); the past/perfect pair is the tense gap substring luck misses.
                "tunalipa", "tuliajiri", "tumeajiri",
                # OBJECT CONCORD (nat_04): headcount GROWTH is a payroll statement even when
                # no payroll word is used — "nimeongeza watu sasa tuko kumi na mmoja" names
                # neither mshahara nor mfanyakazi, so this gate rejected it and the SDL levy
                # (already resolved from 'mafunzo') could never reach compute. ONE cue covers
                # the whole inflection family, which is what R17 asks for: `ongeza watu` is a
                # substring of nime-/nili-/nita-/nika-/tume-/tuli-/ku-ongeza watu. Kept as the
                # verb+object pair, never bare `watu` — that word is in 178 corpus rows and
                # most of them are not about employees.
                "ongeza watu"]

# Money 'how-much' cue: a request for a shilling QUANTITY.
#
# CONCORD-1. `shingapi` is the spoken contraction of `shilingi ngapi`, and it was the last
# blocker on BOTH live wrong answers of 2026-08-14: the SDL question that was told "bado una
# wafanyakazi chini ya 10" against a stated 14, and the NSSF question answered TZS 20,000
# against a stated TZS 800,000. `_VERB_MONEY_ASK` cannot reach it — that regex requires
# `<verb> ngapi` with a SPACE, and the contraction removes exactly that space.
#
# Added BARE, unlike `ngapi`, and the difference is not a relaxation of R17. Bare `ngapi` is
# ambiguous (asilimia ngapi, siku ngapi, mara ngapi) which is why it is verb-qualified;
# `shingapi` carries `shilingi` inside it and is money-marked on its own. There is no
# non-money reading of it to guard against.
# A2 (2026-08-15): `jumla inayoenda` — "the total that GOES [to]". nat_09 needed BOTH a levy
# cue and this: it is the one A2 row where the levy word was not the only thing missing, and a
# cue addition alone would have left it on the fact path still answering wrongly.
_MONEY_ASK = ["kiasi gani", "shilingi ngapi", "shingapi", "kinakatwa kiasi", "ni ngapi",
              "gharama gani", "garama gani",       # gh->g variant
              "jumla inayoenda"]
# An EXPLICIT money ask — strong enough to survive a co-occurring rate/time/count ask below.
# `shingapi` belongs here for the same reason it is bare above: it names the currency.
_EXPLICIT_MONEY_ASK = ["kiasi gani", "shilingi ngapi", "shingapi"]
# Non-money quantity asks (rate / time / count) that must NOT count as a money ask.
#
# CONCORD-2. `-ngapi` takes the noun-class prefix of the thing counted, and the class is
# CLOSED: ngapi (cl.9/10), wangapi (cl.2), mingapi (cl.4), mangapi (cl.6), vingapi (cl.8).
# That is the whole set — `yangapi`/`zangapi`/`pangapi` are not Swahili, and an earlier audit
# that listed them was over-enumerating.
#
# WHICH GATE each member belongs to is decided by SEMANTICS, not by the class system. Money
# in Swahili is cl.9/10 (shilingi, fedha, pesa), so a money ask is ALWAYS the bare `ngapi`.
# mingapi/mangapi/vingapi count periods and objects — they are non-money asks, and putting
# them in _MONEY_ASK "for completeness" would be a category error wearing a grammar costume.
# `miaka mingapi` was already here; the bare form generalises it to `miezi mingapi` etc.
_NONMONEY_ASK = ["asilimia ngapi", "siku ngapi", "muda gani", "miaka mingapi", "idadi gani",
                 "wangapi", "mangapi", "mingapi", "vingapi", "mara ngapi"]
# Net-take-home phrasing ("what remains in hand after tax") — a money 'how-much' request
# that never uses an explicit 'kiasi gani'. rc_11's phrasing; caught here so a net-of-PAYE
# question routes to compute deterministically (this is the residual the retired
# extractor-emitted-intent backstop unreliably targeted — now a fixed lexical rule).
_TAKEHOME_ASK = ["kitakachobaki", "kinachobaki", "mkononi", "baada ya kodi", "nitabaki na",
                 "tutabaki na"]                    # CONCORD-3: 1pl counterpart

# --- minimum wage (GN 605A), path 3 -----------------------------------------
# The figure must be presented as PAY, and specifically as pay SOMEONE IS BEING PAID —
# a pay VERB, not the noun 'mshahara'. Two narrowings, both forced by evidence:
#
#   * Narrower than _PAYROLL_CTX: a bare 'mfanyakazi' plus a lawfulness word is a question
#     about employment generally, not about the wage floor (mw_18).
#   * Narrower than the noun 'mshahara': the first version of this list included it, and the
#     blast-radius sweep caught it stealing FIVE real gate questions — eval_118/119/120/126/382,
#     all GN 605A LOOKUPS ("wastani wa mshahara wa chini ... ulikuwa TZS ngapi?", "kima cha juu
#     kabisa ... ni TZS ngapi?"). Every one of them says 'mshahara wa chini' and carries a 'TZS'
#     token, so cue + magnitude were both satisfied while nobody was being paid anything. They
#     would have been answered with "tell me what work your employee does", which is not an
#     answer to any of them. A pay verb is the thing that distinguishes "I pay X" from "what is
#     X" — the narrowest form that closes the case, per R17.
#
# 'analipa' (he PAYS) is excluded and only 'analipwa' (he IS PAID) kept: the active form
# appears in "mfanyakazi analipa kodi", which is a levy question. Bare 'nalipa' is excluded
# for the same reason — it is a substring of 'analipa'.
_WAGE_PAY_CUES = ["namlipa", "ninalipa", "nawalipa", "namlipia", "nimemlipa", "nimemlipia",
                  "tunamlipa", "tunawalipa", "kumlipa", "kuwalipa", "humlipa",
                  # CONCORD: `tunamlipa`/`tunawalipa` were here and their perfect-tense
                  # siblings were not — one class, half enumerated, exactly the pattern.
                  "tunalipa", "tumemlipa", "tumemlipia",
                  "analipwa", "wanalipwa", "analipwaga", "hulipwa", "walipwa",
                  # 2026-11-22 (preliminary Gate 2 / PROGRESS 5): the RELATIVE passive ("dada wa kazi ANAYELIPWA 150000 kwa mwezi, je ni halali?") was a pay cue nobody had listed; `analipwa` is not a substring of it.
                  "anayelipwa", "wanaolipwa"]

# THE EMPLOYEE'S OWN SIDE — the th_16 class asked from the other direction.
#
# Every literal above is the EMPLOYER speaking ("I pay him", "we pay them") or a THIRD PERSON
# being paid ("analipwa", "wanalipwa"). Not one is a worker asking about their OWN wage. So
# "wananilipa laki mbili kwa mwezi je ni halali kisheria" — they pay ME 200,000, is that
# lawful — matched nothing and fell through to fact/RAG, while the employer-side twin
# "namlipa mlinzi wangu 200000 je ni halali" routes to the deterministic minimum_wage answer.
# Measured before it was fixed: scratch/oc_wage_gap.json.
#
# ARGUABLY THE HIGHEST-STAKES QUESTION THIS PRODUCT GETS. th_16's own history says what the
# generative path does with it: of six candidate wordings tried in 2026-08-10, FOUR fabricated
# TZS 765,900 as a legal MAXIMUM wage, and one of the "before" answers instructed an employer
# to claw back lawfully paid wages. A worker asking whether they are being underpaid is exactly
# the person who cannot afford a fabricated number.
#
# TWO PARADIGMS, and both were at ZERO for first person — finding B a third time, in the list
# where it costs the most:
#
#   ACTIVE + object infix   wana-NI-lipa, ana-NI-lipa, wana-TU-lipa, hu-NI-lipa
#   PASSIVE + subject       ni-na-LIPWA, tu-na-LIPWA, u-na-LIPWA   (the list had only the
#                           3sg/3pl `analipwa`/`wanalipwa`/`walipwa`)
#
# HOST-QUALIFIED, for the reason the object-concord commit records: the bare infix+stem nests.
# `_object_concord` requires a subject+tense host, so `analipa` (he PAYS — a levy question,
# deliberately excluded above), `kulipa` (the infinitive), `nilipa`/`walipa`/`tulipa` (I/they/we
# PAID) and `wanalipa` all fail to match, because in every one of them the slot where an object
# infix must sit holds nothing at all.
#
# `-lipia` (the applicative) is NOT generated here: `_object_concord('lipa')` will not match
# `anamlipia`, and the applicative forms that matter are already literals above. Naming the
# stem rather than inferring it is the honest limit recorded in the builder's docstring.
_WAGE_PAY_CONCORD = re.compile(
    _object_concord("lipa")                                   # active + object infix
    + r"|\b(?:ni|tu|u)(?:na|me|li|ta|ki)lipwa"                 # passive + 1st/2nd person subject
    + r"|\bnalipwa|\bnimelipwa")                               # colloquial 1sg present/perfect

# COLLOQUIAL FIRST-PERSON `nalipa` + A WORKER NOUN (2026-11-13, coverage survey): "Nalipa dada wa kazi za nyumbani 150,000 kwa mwezi, ni
# halali?" routed to `none` because bare `nalipa` is excluded above (it is a substring of `analipa` = "he PAYS", a levy question).
# Word-bounded AND object-qualified: it only counts as a pay cue when the thing paid is a PERSON (a worker noun follows), so
# "nalipa kodi 150,000" / "nalipa NSSF" never match. Its own named pattern so a sweep can subtract it.
_WAGE_NALIPA_WORKER_PATTERN = (r"(?<![a-z])nalipa\s+(?:dada|mlinzi|walinzi|mfanyakazi|wafanyakazi|mpishi|dereva|msaidizi|"
                               r"mhudumu|kijana)\b")
_WAGE_NALIPA_WORKER = re.compile(_WAGE_NALIPA_WORKER_PATTERN)

# COLLOQUIAL "NAMPA" (I give him) AS PAY (2026-11-22): "Mfanyakazi wangu wa nyumbani NAMPA 90000 kwa mwezi, ni sawa?". Word-bounded on BOTH sides (`nampata` contains `nampa`) and it is only a PAY cue as the routing's third conjunct: it still needs a payroll
# magnitude AND a floor term or a lawfulness frame, so "nampa mama 90000 ..." with no floor term and no frame never reaches the wage route. 1sg and 1pl, him/her and them.
# ...AND ONLY WITH A WORKER NOUN IN THE QUESTION (the first sweep found "mteja amenunua kwa shilingi 2000 tu nampa RISITI ya mashine au inaruhusiwa kuandika kwa mkono" -- an EFD question -- diverted to the wage engine on "nampa" + 2000 + "inaruhusiwa").
# Unlike `_WAGE_NALIPA_WORKER` the noun may come BEFORE the verb ("Mfanyakazi wangu wa nyumbani nampa 90000"), so it is a question-level test.
_WAGE_WORKER_NOUN = re.compile(r"(?<![a-z])(?:dada|mlinzi|walinzi|mfanyakazi|wafanyakazi|mpishi|dereva|msaidizi|mhudumu|kijana|yaya|house\s?(?:girl|boy))(?![a-z])")
_WAGE_NAMPA = re.compile(r"(?<![a-z])(?:na|nina|tuna)(?:m|wa)pa(?![a-z])")


def _has_wage_pay_cue(ql: str) -> bool:
    """A pay cue in either direction — the employer paying, or the worker being paid."""
    return (any(c in ql for c in _WAGE_PAY_CUES) or bool(_WAGE_PAY_CONCORD.search(ql))
            or bool(_WAGE_NALIPA_WORKER.search(ql))
            or (bool(_WAGE_NAMPA.search(ql)) and bool(_WAGE_WORKER_NOUN.search(ql))))


# WHO IS ASKING — needed because the clarification copy addresses somebody, and until the
# concord fix above only employers ever reached it.
#
# Live, straight after that fix shipped: an employee asking "ninalipwa laki moja na nusu je ni
# halali" was answered "niambie MFANYAKAZI WAKO anafanya kazi ya aina gani" — tell me what YOUR
# EMPLOYEE does. The route was right and the audience was wrong, which on this question is its
# own kind of wrong answer: a worker told to describe "your employee" may reasonably conclude
# the service is not for them, at the exact moment they are asking whether they are underpaid.
#
# ASYMMETRIC BY DESIGN. Employer cues WIN. The employer wording is the existing, well-tested
# default, so this flips only on positive worker evidence and never on the absence of employer
# evidence — an ambiguous question keeps the behaviour it has today.
#
# `wangu` ALONE IS NOT WORKER EVIDENCE, and this is the trap in the whole predicate:
# "namlipa mlinzi WANGU 200000" is an EMPLOYER saying "my guard". Only the possessive bound to
# the speaker's OWN wage or OWN employer counts — `mshahara wangu`, `mwajiri wangu`.
_WAGE_WORKER_POSSESSIVE = ["mshahara wangu", "mshahara wetu", "mwajiri wangu", "mwajiri wetu",
                           "ujira wangu", "ujira wetu"]
# The employer's own side, stated explicitly rather than inferred from the absence of the above.
_WAGE_EMPLOYER_CUES = ["mfanyakazi wangu", "wafanyakazi wangu", "mfanyakazi wetu",
                       "wafanyakazi wetu", "namlipa", "ninalipa", "nawalipa", "namlipia",
                       "nimemlipa", "nimemlipia", "tunamlipa", "tunawalipa", "kumlipa",
                       "kuwalipa", "humlipa", "tumemlipa", "tumemlipia", "nimemwajiri",
                       "mwajiri, ", "kama mwajiri", "mimi ni mwajiri",
                       # CONCORD counterparts, added because the generative test demanded
                       # them and was RIGHT to: every one is still the speaker doing the
                       # paying, which is what makes this list employer-side.
                       "tunalipa", "nimekulipa", "nimewalipa", "tunakulipa", "tumekulipa",
                       "tumewalipa", "tumemwajiri", "nimekuajiri", "nimewaajiri",
                       "tumekuajiri", "tumewaajiri"]
# THE OBJECT INFIX ALONE DOES NOT SAY WHO IS ASKING — subject and object together do, and the
# first version of this regex got it wrong in a way the generative concord test caught:
#
#   wana-NI-lipa   they pay ME     -> the speaker is PAID      worker
#   wana-TU-lipa   they pay US     -> the speaker is PAID      worker
#   nime-KU-lipa   I have paid YOU -> the speaker PAYS         EMPLOYER  <- was flagged worker
#   wana-KU-lipa   they pay YOU    -> the addressee is paid    worker (asking on their behalf)
#
# `-ni-` and `-tu-` are unambiguous: nobody pays themselves, so whoever the subject is, the
# speaker is on the receiving end. `-ku-` is ambiguous and resolves on the SUBJECT — so its
# branch takes third-person subjects only. `-m-`/`-wa-` are the employer paying somebody else
# and are excluded entirely, even though `_WAGE_PAY_CONCORD` matches them for ROUTING.
_OC_SUBJ_3RD = r"(?:a|wa|i|zi|li|ya|ki|vi)(?:na|me|li|ta|ki)"
_WAGE_WORKER_CONCORD = re.compile(
    "|".join((
        rf"\b{_OC_AFFIRMATIVE}(?:ni|tu)lipa",        # -ni-/-tu-: any subject
        rf"\b{_OC_SUBJ_3RD}kulipa",                  # -ku-: third-person subject only
        rf"\b{_OC_TENSELESS}(?:ni|tu)lipa",
        # PASSIVE, 1sg/1pl ONLY. Bare `u-` was here and the sweep killed it: `u-` is also the
        # class 3/11 subject agreement, so `ushuru unalipwa lini`, `mchango unalipwa TRA`,
        # `umeme unalipwa VAT` all read as "YOU are paid". 28 corpus rows, none of them a
        # person. Harmless today because this predicate is only consulted on the wage route,
        # but a wage question mentioning `ushuru` would have picked up worker copy.
        # The cost is the genuine 2sg "unalipwa 190000" — which stays on the EMPLOYER copy,
        # the safe default, and is ambiguous anyway (an employer may equally be checking).
        r"\b(?:ni|tu)(?:na|me|li|ta|ki)lipwa",
        r"\bnalipwa|\bnimelipwa",                    # colloquial 1sg present/perfect
    )))


def wage_asker_is_worker(text: str) -> bool:
    """True iff the minimum-wage question is asked BY the person whose wage it is."""
    ql = text.lower()
    if any(c in ql for c in _WAGE_EMPLOYER_CUES):
        return False
    return (bool(_WAGE_WORKER_CONCORD.search(ql))
            or any(c in ql for c in _WAGE_WORKER_POSSESSIVE))
# Explicit floor vocabulary — enough on its own, with a pay cue and a magnitude.
_MIN_WAGE_CUES = ["kima cha chini", "mshahara wa chini", "kiwango cha chini cha mshahara",
                  "kima kidogo cha mshahara", "gn 605a", "gn605a", "minimum wage"]

# The question's FRAME decides which lead word is correct for the SAME verdict:
#   "…je ni halali?"      -> compliant = "Ndiyo"
#   "…nakiuka sheria?"    -> compliant = "Hapana"
# The yes/no scorer reads the polarity of the first paragraph, so getting this backwards is
# the th_16 inversion arriving from the QUESTION side rather than the model side — a source
# that blanking the model body does nothing about. Violation cues are tested FIRST, and a
# question carrying BOTH frames resolves to 'unknown', which leads substantively instead.
_WAGE_VIOLATION_CUES = ["nakiuka", "ninakiuka", "unakiuka", "tunakiuka", "navunja sheria",
                        "ninavunja sheria", "ni kosa", "ni kinyume cha sheria",
                        "nitaadhibiwa", "nitaazibiwa",          # dh->z variant
                        "nitatozwa faini", "nitafungwa", "nakosea kisheria",
                        # CONCORD: `tunakiuka` was added by hand at some point and its four
                        # future-tense siblings were not — the same class, half closed.
                        "tutaadhibiwa", "tutaazibiwa", "tutatozwa faini", "tutafungwa"]
_WAGE_LAWFUL_CUES = ["ni halali", "si halali", "ni sawa", "iko sawa", "inaruhusiwa",
                     "naruhusiwa", "ni sahihi kisheria", "nafuata sheria", "ni kihalali",
                     # 2026-11-13: "...analipwa 200,000 kwa mwezi, je INATOSHA KISHERIA?" is the same yes/no as "ni halali".
                     # Multi-word only: a bare "inatosha" is ordinary Swahili ("pesa inatosha").
                     "inatosha kisheria", "inatosha kwa sheria", "inakidhi sheria", "inakidhi kisheria"]


def wage_question_frame(text: str) -> str:
    """'lawful' | 'violation' | 'unknown' — which way round a yes/no answer reads.

    'unknown' is a first-class outcome, not a failure: the caller then leads with the
    substantive comparison ("Mshahara wa TZS X uko CHINI ya kima cha chini cha TZS Y"), which
    is correct under either frame and does not depend on this detector being right."""
    ql = text.lower()
    violation = any(c in ql for c in _WAGE_VIOLATION_CUES)
    lawful = any(c in ql for c in _WAGE_LAWFUL_CUES)
    if violation and lawful:
        return "unknown"                       # both framings in one question — lead neutrally
    if violation:
        return "violation"
    if lawful:
        return "lawful"
    return "unknown"


# Pay quoted PER UNIT. The Order prescribes a rate for every one of these periods, so the
# comparison is column-to-column and nothing is ever converted. Fortnight patterns are tested
# BEFORE weekly ('kwa wiki mbili' contains 'kwa wiki').
_WAGE_PERIOD_CUES = [
    ("fortnightly", r"kwa\s+wiki\s+mbili|kila\s+wiki\s+mbili|kwa\s+siku\s+kumi\s+na\s+nne|"
                    r"fortnight|bi-?weekly"),
    ("hourly", r"kwa\s+saa\b|kila\s+saa\b|per\s+hour"),
    ("daily", r"kwa\s+siku\b|kila\s+siku\b|per\s+day|kwa\s+kutwa\b"),
    ("weekly", r"kwa\s+wiki\b|kila\s+wiki\b|per\s+week"),
    ("monthly", r"kwa\s+mwezi\b|kila\s+mwezi\b|kwa\s+mwezi\s+mmoja|per\s+month"),
]


# Work arrangements whose EMPLOYMENT STATUS is unsettled. GN 605A applies to "employees",
# and para 3 gives that word the meaning it has under the Employment and Labour Relations Act
# Cap. 366 — so whether a bodaboda rider is covered at all is a labour-law determination, not
# a wage question. Unverified against a primary source here, and wrong in either direction if
# guessed, so it is routed to a clarification and logged as its own item rather than resolved
# implicitly by a sector cue.
_WAGE_STATUS_UNCLEAR_CUES = ["bodaboda", "boda boda", "boda-boda", "bajaji", "guta",
                             "kujitegemea", "anajitegemea", "freelance", "gig",
                             "kwa makubaliano ya kazi"]


def wage_status_unclear(text: str) -> bool:
    """True when the worker's status as an 'employee' under Cap. 366 is itself in question."""
    ql = text.lower()
    return any(c in ql for c in _WAGE_STATUS_UNCLEAR_CUES)


def wage_period(text: str):
    """The period a wage is quoted in, or None when the question does not say.

    None is NOT 'monthly'. The caller decides whether the monthly reading is safe: a figure
    below the Order's lowest monthly rate with no period stated is genuinely ambiguous
    (TZS 10,000 is an unlawful month and a lawful day), and is clarified rather than judged."""
    ql = text.lower()
    for period, pattern in _WAGE_PERIOD_CUES:
        if re.search(pattern, ql):
            return period
    return None

# --- VAT registration / EFD thresholds, path 4 ------------------------------
# Registration is not a levy: nothing is deducted and nothing is owed, so no levy path can
# reach these. "Je nahitajika kusajili VAT?" asks for a VERDICT, which _has_money_ask rejects.
#
# The vocabulary is deliberately split into WHICH-OBLIGATION and IS-IT-REQUIRED, and BOTH are
# required, because either alone is far too broad: 'mauzo' appears in 178 corpus rows, most of
# them VAT rate/withholding/definition questions that must keep their fact route.
_VAT_REG_CUES = ["kusajili vat", "kujisajili vat", "kusajilisha vat", "kujisajilisha vat",
                 "usajili wa vat", "usajilishaji wa vat", "nasajiliwa vat", "kusajiliwa vat",
                 "kizingiti cha vat", "kufika kiwango cha vat", "nimefika kiwango cha vat",
                 "tumefika kiwango cha vat",            # CONCORD: 1pl counterpart
                 "register for vat", "vat registration", "vat threshold"]
# ── THE VAT-REGISTRATION CUE LIST KNEW ONLY THE INFINITIVE (2026-11-12) ─────────────────────────────────
#
# "Mauzo yangu ni milioni 250 kwa mwaka. Je, ni lazima NIJISAJILI VAT" is the plainest possible form of the
# commonest VAT question, and it returned intent `none`: _VAT_REG_CUES holds "kusajili vat" / "kujisajili vat" /
# "usajili wa vat" and nothing a trader actually types in the first person. Measured: 4 of 7 natural phrasings
# of one question missed the engine and fell to the fact path -- which answered with a bare "Ndiyo" and no
# figure, no threshold, no working. (The verdict was right; the next one need not be.)
#
# TWO FORMS, one anchored pattern each:
#   SUBJUNCTIVE  ni-/tu- + sajili | jisajili | sajilishe | jisajilishe | sajiliwe | jiandikishe | andikishe |
#                andikishwe   ("nisajili VAT", "nijisajili VAT", "nijiandikishe kwa VAT", "tujisajili VAT" --
#                the 1pl counterpart, per this file's CONCORD convention), plus the infinitive
#                "kujiandikisha (kwa (ajili ya)) VAT" that the list also lacked.
#   OBJECT-CONCORD  "VAT ni lazima kwangu / kwetu / kwa biashara yangu / kwa mimi / kwa sisi" -- the question
#                asked of VAT rather than of the registering.
#
# NARROW BY CONSTRUCTION (R17): the verb must sit IMMEDIATELY before "vat" (optionally "kwa" / "kwa ajili ya"),
# so "nisajili biashara yangu BRELA", "nijisajili NSSF" and "nijiandikishe TRA kupata TIN" contain a registration
# verb and are not VAT. And a cue alone routes nothing: the existing gates still apply -- the trader must state
# THEIR OWN turnover, there must be a money figure, and the threshold-lookup veto runs first. This widens what
# counts as "asking about VAT registration"; it does not widen who gets an engine answer.
_VAT_REG_RE = re.compile(
    r"\b(?:(?:ni|tu)(?:sajili|jisajili|sajilishe|jisajilishe|sajiliwe|jiandikishe|andikishe|andikishwe)"
    r"|kujiandikisha|kujiandikishwa)\s+(?:kwa\s+(?:ajili\s+ya\s+)?)?vat\b"
    r"|\bvat\s+(?:ni\s+)?lazima\s+(?:kwangu|kwetu|kwa\s+(?:mimi|sisi)|kwa\s+biashara\s+(?:yangu|yetu))\b"
    # 2026-11-16 (eval_208, eval_318): the PRESENT-tense first-person verb ("je NASAJILI VAT kama mapato ni ...") and "kizingiti cha LAZIMA cha VAT" (a word between "kizingiti" and "VAT" defeated
    # the "kizingiti cha vat" cue). Same narrowness as the forms above: the verb sits immediately before "vat"; a cue alone routes nothing -- the own-turnover and money gates still apply.
    r"|\b(?:na|tuna)(?:sajili|jisajili|sajiliwa|jiandikisha)\s+(?:kwa\s+(?:ajili\s+ya\s+)?)?vat\b"
    r"|\bkizingiti\s+(?:cha\s+)?(?:lazima\s+)?(?:cha\s+)?vat\b",
    re.IGNORECASE)
_EFD_CUES = ["mashine ya risiti", "mashine ya efd", "risiti ya mashine", "kuwa na efd",
             "nahitaji efd", "lazima niwe na efd", "efd machine", "kutumia efd"]

# THE FIGURE MUST BE THE TRADER'S OWN TURNOVER. This is the `mshahara` narrowing from the
# minimum-wage arm, in its second domain and forced by the same instrument: the first version
# required only {obligation cue + magnitude} and the sweep diverted 18 corpus rows, of which
# most were wrong — threshold LOOKUPS ("kizingiti cha mauzo cha miezi 12 ... ni TZS ngapi?"),
# false-premise confirmations ("kizingiti ... ni TZS 200,000,000, sivyo?"), and projections.
# Every one of them contains a threshold, a period and VAT registration vocabulary while
# nobody is stating their own sales. A possessive/first-person turnover claim is what
# separates "my sales are X" from "what is X".
#
# CONCORD. `mauzo yetu`/`mapato yetu`/`tumeuza` were here; the other eight 1pl forms were
# not. This is the list where the omission cost the most, because the ownership gate is what
# makes the VAT comparison run at all: a trader writing "biashara YETU ina mauzo ya TZS
# 250,000,000" stated their own turnover in plain Swahili and got the fact path.
_OWN_TURNOVER_CUES = ["mauzo yangu", "mauzo ya biashara yangu", "mauzo ya duka langu",
                      "mapato yangu", "mzunguko wangu", "biashara yangu ina mauzo",
                      "biashara yangu imepata", "biashara yangu inaingiza", "duka langu lina",
                      "duka langu linaingiza", "nimeuza", "ninauza", "nauza", "naingiza",
                      "ninaingiza", "nimepata mauzo", "tumeuza", "mauzo yetu", "mapato yetu",
                      "mauzo ya biashara yetu", "mauzo ya duka letu", "mzunguko wetu",
                      "biashara yetu ina mauzo", "biashara yetu imepata", "duka letu lina",
                      "tumepata mauzo",
                      # 2026-11-16 (eval_318): "kama mapato ni TZS ..." is a first-person CONDITIONAL turnover statement; bare "mapato ni" is NOT added (lookups say it).
                      "kama mapato ni", "kama mauzo ni",
                      "my turnover", "my sales"]

# ⛔ THE OWNERSHIP GATE MATCHED CUES AS BARE SUBSTRINGS (found 2026-11-12 by a probe, not by the corpus).
# "nauza" sits inside "a-NAUZA" (he/she sells), so "Rafiki yangu anauza milioni 250 kwa mwaka, je ni lazima
# kusajili VAT?" passed the gate as if it were the USER's turnover -- and, as a probe showed, `naingiza` sits
# inside "anaingiza" the same way. This is the substring collision R17 records three-for-three, here in the
# ownership gate: the gate whose whole job is "my sales, not anyone's". Word-bounded: a cue must not be
# preceded or followed by a letter.
#
# ⚠️ AND THE BUG HAD BEEN PROPPING UP THREE LEGITIMATE ROWS, found by reading what the fix DEMOTED (R39's
# direction: a fix that shrinks a population). "Biashara yangu ya VIPURI inaingiza TZS milioni 25 kila mwezi"
# is plainly the user's own business -- but it only reached the engine because "naingiza" matched INSIDE
# "inaingiza". The honest cue is the construction itself: a first-person possessive business/shop, a short
# descriptor, then an earning verb. It is added here so the three rows keep their route for the right reason.
_OWN_BUSINESS_EARNS = (
    r"(?:biashara|duka)\s+(?:yangu|langu|yetu|letu)\b[^.?!\n]{0,30}?\b"
    r"(?:inaingiza|linaingiza|inauza|linauza|ina\s+mauzo|lina\s+mauzo|imepata|limepata)\b")
_OWN_TURNOVER_RE = re.compile(
    r"(?<![a-z])(?:" + "|".join(re.escape(c) for c in sorted(_OWN_TURNOVER_CUES, key=len, reverse=True))
    + r")(?![a-z])|" + _OWN_BUSINESS_EARNS)

# Asks that are NOT "am I over the threshold?", even when every other cue is present. Each is
# a question the comparison cannot answer, and answering it with a comparison is worse than
# leaving it on the fact path:
#   * a LOOKUP of the threshold itself ("ni TZS ngapi")
#   * a PROJECTION ("after how many months", "how much MORE do I need")
#   * a false-premise CONFIRMATION ("sivyo?"), which has its own machinery and whose correct
#     answer is a correction, not a verdict
_THRESHOLD_ASK_VETO = re.compile(
    r"ni\s+tzs\s+ngapi|ni\s+kiasi\s+gani\s*\?|\bsivyo\s*\?|baada\s+ya\s+miezi\s+mingapi|"
    r"mauzo\s+ya\s+ziada|kiasi\s+gani\s+zaidi|ngapi\s+kabla|vizingiti\s+viwili|"
    r"kizingiti\s+cha\s+mauzo\s+cha|asilimia\s+ngapi|"
    # "...yamefikia jumla ya SHILINGI NGAPI ili nisajiliwe kwa VAT?" asks what the threshold IS. The widened
    # cue list newly routed it to the engine, which asked for the trader's turnover instead of stating it.
    r"shilingi\s+ngapi")

# A figure quoted in a FOREIGN currency is not TZS turnover and must never be compared against
# a TZS threshold (eval_278 states Kenyan shillings). The existing money-magnitude test counts
# them as money, correctly; they are simply not this comparison's operand.
_FOREIGN_CURRENCY = re.compile(
    r"shilingi\s+za\s+kenya|kenyan?\s+shilling|\bkes\b|\bugx\b|shilingi\s+za\s+uganda|"
    r"\busd\b|dola|dollar|\beur\b|euro|\bgbp\b|paundi|rand")

# Already-registered statements. EFD is required on VAT registration alone, so this is not a
# nicety: it short-circuits the turnover test entirely.
# CONCORD: every member here is a perfect-tense `nime-` statement, and a company says
# `tume-`. Not one 1pl form was present, and the substring luck does not reach the perfect.
_VAT_REGISTERED_CUES = ["nimeshasajili vat", "nimesajili vat", "nimejisajili vat",
                        "nimesajiliwa vat", "nimeshajisajili vat", "niko kwenye vat",
                        "nina namba ya vat", "tuna namba ya vat",
                        "vat registered", "nimesajiliwa kwa vat",
                        "tumeshasajili vat", "tumesajili vat", "tumejisajili vat",
                        "tumesajiliwa vat", "tumeshajisajili vat", "tumesajiliwa kwa vat"]

# Turnover PERIOD. This is the crux: the two VAT limbs are separate tests, and a figure only
# addresses the limb its period names. 'monthly' is recognised precisely so it can be REFUSED
# — a monthly rate is not a period total and is never annualised (see registration_thresholds).
# Six-month patterns are tested BEFORE annual ones ('miezi 6 ya mwaka' contains neither, but
# 'nusu mwaka' contains 'mwaka').
_TURNOVER_PERIOD_CUES = [
    ("six_month", r"miezi\s+(?:6|sita)|nusu\s+mwaka|miezi\s+sita|half\s*-?\s*year|"
                  r"robo\s+mbili"),
    # 'ya/za/la mwaka' — the GENITIVE — is how annual turnover is actually said ("mauzo yangu
    # YA MWAKA ni milioni 15"), and the first version matched only 'kwa mwaka'. The routing
    # sweep could not see the gap because those rows route here correctly; they then failed at
    # the PERIOD step and came back as clarifications. Caught by the offline orchestrator run
    # asserting each probe's `truth`, not by the router sweep — the same lesson as instrument
    # #2: a check that compares one stage cannot see a defect in the next.
    ("annual", r"kwa\s+mwaka|(?:ya|za|la)\s+mwaka|kila\s+mwaka|mwaka\s+huu|mwaka\s+mmoja|"
               r"miezi\s+(?:12|kumi\s+na\s+miwili)|per\s+year|annual|kwa\s+mwaka\s+mzima"),
    ("monthly", r"kwa\s+mwezi|kila\s+mwezi|mwezi\s+huu|per\s+month|monthly|kwa\s+wiki|"
                r"kila\s+wiki"),
]


def turnover_period(text: str):
    """'annual' | 'six_month' | 'monthly' | None — the period a turnover figure is stated for.

    None is NOT annual, and 'monthly' is NOT a twelfth of annual. Both are refusals at the
    caller: the first because no limb is addressed, the second because annualising a rate
    assumes the trader's turnover is flat, which for a seasonal market trader is a guess about
    the future dressed up as arithmetic."""
    ql = text.lower()
    for period, pattern in _TURNOVER_PERIOD_CUES:
        if re.search(pattern, ql):
            return period
    return None


_SALES_WORD = re.compile(r"\b(?:mauzo|mapato|turnover|revenue|sales|\w*uza|\w*ingiza)\b")
_LONG_OR_OTHER_PERIOD = re.compile(r"\bmiaka\b|\btangu\b|\bmiezi\s+(?:\d+|\w+)|\bmtaji\b|\bmkopo\b|\bfaida\b|\bthamani\b|same?he|exempt|zero|zanzibar|\bnje\s+ya\s+nchi")


# v21 PC7 (founder, 2026-12-28): sales of EXEMPT goods are outside the registration turnover (VAT Act Cap.148 R.E.2023, the turnover rule excludes "the value of a supply that would not be a taxable supply"; quoted in
# rules_engine.fixed_statements.VAT_EXEMPT_SALES_THRESHOLD_SOURCE). Zero-rated sales ARE taxable supplies and are not matched. A negated mention, and a waived penalty or debt ("nilisamehewa faini"), are not exempt sales.
_EXEMPT_SALES = re.compile(r"\b(?:zilizo|yaliyo|iliyo|vilivyo|zime|yame|ime|vime)samehew\w*|\b(?:bidhaa|huduma|mauzo|vitu|mazao|dawa)\s+(?:za|zenye|ya|yenye|vya|vyenye)\s+msamaha\b|\bexempt(?:ed)?\b"
                           r"|\b(?:ha(?:zi|ya|i|vi)tozwi|(?:zi|ya|i|vi)si[zyvo]*tozwa)\s+(?:kodi\s+ya\s+)?vat\b")
_EXEMPT_NEGATED = re.compile(r"\b(?:bila|si|sio|siyo|hakuna|sina|not|non|no)(?:\s+|-)(?:(?:ni|ya|za|bidhaa|huduma|mauzo|vat|zote|yoyote|any)(?:\s+|-)){0,3}$")
_WAIVED_DEBT = re.compile(r"\b(?:faini|adhabu|riba|deni|madeni|penalty)\b[^.?!]{0,25}$")
_REGISTRATION_WORD = re.compile(r"sajili|\bregist(?:er|ration)")


def vat_registration_on_exempt_sales(text: str) -> bool:
    """True for a VAT-registration question that states a money figure and says the goods sold are exempt (all or some of them). Such a figure cannot be compared with the threshold: only the taxable part counts. Pure."""
    ql = text.lower()
    if not (re.search(r"\bvat\b", ql) and _REGISTRATION_WORD.search(ql) and _has_money_magnitude(ql)) or any(c in ql for c in _EFD_CUES):
        return False
    return states_exempt_sales(text)


def states_exempt_sales(text: str) -> bool:
    """True when the asker says that goods they sell are exempt: not negated, and not a waived fine or debt."""
    ql = text.lower()
    return any(not _EXEMPT_NEGATED.search(ql[:m.start()]) and not _WAIVED_DEBT.search(ql[:m.start()]) for m in _EXEMPT_SALES.finditer(ql))


# "part of it is exempt": a part word, or goods joined by "na" / "and". Read widely on purpose: the opening for PART is true for every asker, the opening for ALL is not.
_PART_EXEMPT = re.compile(r"\b(?:baadhi|nyingine|zingine|mengine|vingine|sehemu|kiasi\s+fulani|nusu|robo|asilimia|pia|pamoja|mchanganyiko|kawaida|nyingi|mengi|karibu|some|part|partly|other|most|mostly|half|also|percent)\b|%"
                          r"|\b(?:na|and)\s+(?!(?:je|nataka|natakiwa|nahitaji|naomba|nina|nime|mauzo|mapato|sijui|bado|ni|vat|i|my|do|am)\b)[a-z]")


def wholly_exempt_figure(text: str):
    """The asker's one figure when they say ALL of it is sales of exempt goods, else None."""
    return None if not states_exempt_sales(text) or _PART_EXEMPT.search(text.lower()) else swn.sole_plausible_amount(text)


# the asker says how VAT treats the goods: charged, or zero-rated (a taxable supply). "Je, yanatozwa VAT?" asks, it does not say.
_SAID_TAXABLE = re.compile(r"\b(?:zinazo|yanayo|inayo|vinavyo|zina|yana|vina|hu)tozwa\s+(?:kodi\s+ya\s+)?vat\b|\b(?:zisizo|yasiyo|isiyo|visivyo|hazija|hayaja|haija|havija)samehew\w*|\bzero[\s-]*rated\b|\bkiwango\s+(?:cha\s+)?(?:0|sifuri)\b|\btaxable\b")


def goods_named_without_vat_status(text: str) -> bool:
    """v21 PC7b: the message names what is sold and says neither exempt nor taxable. Nothing is classified and there is no list of goods (chike/goods_named.py)."""
    ql = text.lower()
    said = any(not re.search(r"\bje\b[^.?!]{0,60}$", ql[:m.start()]) for m in _SAID_TAXABLE.finditer(ql)) or any(_EXEMPT_NEGATED.search(ql[:m.start()]) for m in _EXEMPT_SALES.finditer(ql))
    return not said and goods_named.named(text) is not None


def vat_registration_on_named_goods(text: str) -> bool:
    """v21 PC7b, for a question the threshold engine does NOT reach ("Shule yetu inaingiza milioni 500 kwa mwaka, tunatakiwa kujisajili VAT?"): a registration ask, goods or a business named, and a figure at or above a
    threshold for the period stated. Without this the model answers, and may say "Ndiyo". Where the engine is reached, its own verdict decides (orchestrator._exempt_sales_caveat)."""
    ql = text.lower()
    if not (any(c in ql for c in _VAT_REG_CUES) or _VAT_REG_RE.search(ql)) or any(c in ql for c in _EFD_CUES) or _THRESHOLD_ASK_VETO.search(ql) or _FOREIGN_CURRENCY.search(ql) or not _has_money_magnitude(ql):
        return False
    period, amounts = turnover_period(text), swn.parse_amounts(text)
    factor, limit = (12, 200_000_000) if period == "monthly" else (1, 200_000_000 if period == "annual" else 100_000_000)
    return bool(amounts) and max(amounts) * factor >= limit and goods_named_without_vat_status(text)


def states_sales_without_long_period(text: str) -> bool:
    """True when the figure is called sales/income and no phrase suggests it spans more than 12 months ("tangu", "miaka 4", "miezi 18") or is something else (capital, a loan, profit, a value) or is not all
    taxable Mainland sales (exempt goods, Zanzibar). Used only where the period is unstated
    and the amount is over BOTH VAT limbs; anything it rejects is asked about, as before."""
    ql = text.lower()
    return bool(_SALES_WORD.search(ql)) and not _LONG_OR_OTHER_PERIOD.search(ql)


# ── A THRESHOLD NAMED INSIDE A NEGATED PREMISE IS A BOUND, NOT THE USER'S FIGURE (2026-11-12) ─────────
#
# "Mauzo yangu bado hayajafika TZS 200 milioni kwa mwaka. Ninaweza kusajili VAT kwa hiari?" was answered
# "Ndiyo, unatakiwa kujisajili VAT. Mauzo yako ya TZS 200,000,000 ... yamefikia" -- the engine took the
# ONLY amount in the sentence to be the user's turnover. It is the opposite: the sentence says turnover has
# NOT reached it. Same in scale-first ("TZS milioni 200"); the number-first parser fix merely unmasked it.
#
# ONLY ONE committed question in 8,086 has this shape, so no corpus could ever have caught it (R33): the
# probes in eval/accuracy_gate/bound_premise_probes_2026_11_12.jsonl are authored, in both directions.
#
# NARROW BY CONSTRUCTION (R17): the cue must be an UPPER-bound/negated-reach verb or a preposition that
# is IMMEDIATELY followed by the amount, and the text between cue and amount may contain only filler
# words from a closed list. "chini ya Sheria ya VAT, mauzo yangu ni TZS 250 milioni" and "biashara
# haijafika mwaka mmoja, mauzo ya TZS 250 milioni" each contain a cue and a single amount, and neither
# is a bound -- `sheria` / `mwaka mmoja` are not filler, so neither matches. Lower bounds ("zaidi ya",
# "yamezidi") are DELIBERATELY not handled here: see PROGRESS 4f for why that is a separate decision.
_BOUND_VERB = (
    r"ha(?:ya|i)ja(?:fika|fikia|fikisha|vuka|zidi)|sija(?:fika|fikia|fikisha|vuka|zidi)|"
    r"ha(?:ya|i)fiki|ha(?:ya|i)zidi|sifiki|sizidi|yasiyozidi|isiyozidi|"
    r"(?:have|has)\s*(?:not|n['’]t)\s+(?:yet\s+)?(?:reached|exceeded|hit)|"
    r"not\s+yet\s+(?:reached|exceeded)|(?:does|do)(?:\s+not|n['’]t)\s+exceed")
_BOUND_PREP = r"chini\s+ya|pungufu\s+ya|below|under|less\s+than"
_BOUND_VERB_RE = re.compile(rf"\b(?:{_BOUND_VERB})\b", re.IGNORECASE)
_BOUND_PREP_RE = re.compile(rf"\b(?:{_BOUND_PREP})\b", re.IGNORECASE)
_BOUND_FILLER = frozenset({
    "bado", "kiwango", "kizingiti", "kikomo", "cha", "ya", "la", "wa", "kwa", "kiasi", "kile", "hiki",
    "hicho", "mauzo", "yangu", "jumla", "tzs", "tsh", "sh", "shilingi", "usd", "the", "a", "of", "to",
    "turnover", "sales", "my", "our"})


def _only_filler(gap: str) -> bool:
    if re.search(r"\d", gap) or re.search(r"[^a-zA-Z\s.$'’]", gap):
        return False
    return all(t.lower().strip(".$'’") in _BOUND_FILLER for t in gap.split() if t.strip(".$'’"))


def _bound_amount(text: str, verb_re, prep_re):
    """The sole plausible amount IF a cue from `verb_re`/`prep_re` governs it directly, else None."""
    located = [(pos, amt) for pos, amt in swn.parse_amounts_located(text)
               if amt >= swn.MIN_PLAUSIBLE_AMOUNT]
    if len(located) != 1:
        return None
    pos, amt = located[0]
    head = text.lower()[:pos]
    for m in verb_re.finditer(head):
        gap = head[m.end():]
        if len(gap) <= 40 and _only_filler(gap):
            return amt
    for m in prep_re.finditer(head):
        if _only_filler(head[m.end():]):
            return amt
    return None


def upper_bound_amount(text: str):
    """The sole plausible amount IF it is the object of an upper-bound / negated-reach cue, else None.

    A bound B on turnover means "turnover is BELOW B", never "turnover is B". Returning the amount lets
    the caller refuse to use it as a figure; it does not say what the figure is."""
    return _bound_amount(text, _BOUND_VERB_RE, _BOUND_PREP_RE)


# ── TWO AMOUNTS, ONE OF THEM A BOUND: THE OTHER IS THE TURNOVER, AND ITS PERIOD IS THE ONE NEXT TO IT (2026-11-17, np_22) ─────────────────────────────────────────────────────────────────
#
# np_22 (frozen set #1): "... mauzo yangu ya mwaka bado hayajafika milioni 200 lakini ndani ya miezi 6 nimeuza milioni 110. Sihitaji kujisajili VAT kwa sababu mwaka bado haujaisha, siyo?" The question STATES the figure and
# its period ("milioni 110 ndani ya miezi 6"), and the engine still asked for the sales figures: `sole_plausible_amount` refuses a text with TWO amounts, and the second amount is the 200M THRESHOLD the trader says they have
# not reached. Logged by the founder as a ROUTE / EXTRACTOR bug (stage 3 second reading).
#
# NARROW BY CONSTRUCTION (R17): (1) there must be at least TWO plausible amounts; (2) at least ONE must be the object of an upper- or lower-bound cue (the existing, probed `_bound_amount` machinery, applied per amount);
# (3) EXACTLY ONE amount must remain; (4) that amount needs a period cue WITHIN 70 characters, and the NEAREST cue wins ("ya mwaka" sitting 50 characters before the threshold does not outvote "ndani ya miezi 6" sitting
# 15 characters before the figure). Anything else returns None and the engine asks, exactly as before: two competing turnover figures, a figure with no period of its own, and a bound with nothing left are all NOT resolved.
# A MONTHLY (or weekly, or "average") figure is a RATE, never a turnover for a registration period (the engine's own VAT_PERIOD_IS_A_RATE exit): it is a cue here ONLY so that it can WIN and make the resolver return None.
# Found by pricing the resolver over 8,600 questions (PROGRESS 4ar): "inauza kwa wastani wa milioni 18 kila mwezi, hiyo hela ipo chini ya milioni 200 kwa mwaka?" resolved to 18M ANNUAL, because the monthly cue was absent and the
# distant "kwa mwaka" won -- a business turning over 216M a year would have been told it is below the threshold.
_LOCAL_PERIOD_CUES = (
    ("monthly", r"kwa\s+mwezi|kila\s+mwezi|mwezi\s+huu|per\s+month|monthly|kwa\s+wiki|kila\s+wiki|kwa\s+siku|kila\s+siku|wastani\s+wa"),
    ("six_month", r"miezi\s+(?:6|sita)(?![\d])|nusu\s+mwaka|half\s*-?\s*year|six\s+months"),
    ("annual", r"miezi\s+(?:12|kumi\s+na\s+miwili|kumi\s+na\s+mbili)|kwa\s+mwaka|(?:ya|za|la)\s+mwaka|katika\s+mwaka|mwaka\s+mmoja|per\s+year|annual|twelve\s+months"),
)


def _bound_governed(text: str, pos: int, verb_re, prep_re) -> bool:
    head = text.lower()[:pos]
    for m in verb_re.finditer(head):
        gap = head[m.end():]
        if len(gap) <= 40 and _only_filler(gap):
            return True
    for m in prep_re.finditer(head):
        if _only_filler(head[m.end():]):
            return True
    return False


def turnover_with_local_period(text: str):
    """(amount, period) when the text carries a BOUND amount and exactly one other amount whose own period cue is within 70 characters; else None (the engine then asks, as before)."""
    located = [(pos, amt) for pos, amt in swn.parse_amounts_located(text) if amt >= swn.MIN_PLAUSIBLE_AMOUNT]
    if len(located) < 2:
        return None
    keep = [(pos, amt) for pos, amt in located
            if not (_bound_governed(text, pos, _BOUND_VERB_RE, _BOUND_PREP_RE) or _bound_governed(text, pos, _LOWER_VERB_RE, _LOWER_PREP_RE))]
    if len(keep) != 1 or len(keep) == len(located):
        return None
    pos, amt = keep[0]
    ql = text.lower()
    end = pos + _amount_token_len(text, pos)            # distances run from the figure's EDGES, never across the figure itself (PROGRESS 4at: "within 30 characters of the figure")
    cues = []
    # a cue that is the SUBJECT of a bound's own verb belongs to the bound, not to the figure: "mauzo yangu ya mwaka bado hayajafika milioni 200" -- its "ya mwaka" sits within 25 characters BEFORE "hayajafika" (PROGRESS 4at).
    # A fronted adverbial after the bound ("ila ndani ya miezi 6 au mwaka mmoja nimeuza milioni 110") precedes no bound verb and stays with the figure.
    bound_verbs = [bm.start() for rx in (_BOUND_VERB_RE, _LOWER_VERB_RE) for bm in rx.finditer(ql)]
    for period, pat in _LOCAL_PERIOD_CUES:
        for m in re.finditer(pat, ql):
            d = max(0, m.start() - end) if m.start() >= pos else max(0, pos - m.end())
            if any(0 <= bv - m.end() <= 25 and not (m.end() <= pos < bv) for bv in bound_verbs):      # ... unless the FIGURE sits between the cue and the verb ("mauzo yangu ya mwaka ni TZS 150 milioni, hayajafika TZS 200 milioni")
                continue
            if d <= 70:
                cues.append((d, period))
    if not cues:
        return None
    cues.sort()
    best = cues[0]
    # a rate (monthly / weekly / average) is never a turnover for a registration period; and if a DIFFERENT period's cue is ALSO within 30 characters of the figure, its period is ambiguous: the engine asks, as before
    # 2026-11-17 (founder, PROGRESS 4at): a STATED AVERAGE monthly figure ("kwa wastani wa milioni 18 kila mwezi") is annualised by the engine (registration_thresholds.vat_registration_monthly_average, working shown) -- but ONLY when
    # (a) an explicit average cue sits within 70 characters of the figure and (b) no OTHER period's cue is also within 30 characters (monthly and annual cues that compete keep the earlier block: the engine asks). A bare monthly figure
    # ("milioni 25 kila mwezi") is still a rate and still returns None.
    # a NEAR-TIE: the next-nearest cue of a DIFFERENT period within 15 characters of the nearest. An annual cue that belongs to the bound clause ("mauzo yangu ya mwaka bado hayajafika milioni 200") sits further away and does not compete.
    others_close = any(p != best[1] and (d - best[0]) <= 15 for d, p in cues[1:])
    if best[1] == "monthly":
        if _average_near(text, pos) and not others_close:
            return (amt, "monthly_average")
        return None
    if others_close:
        return None
    return (amt, best[1])


_AVERAGE_CUE = re.compile(r"kwa\s+wastani|wastani\s+wa|\baverage\b|on\s+average", re.IGNORECASE)


_AMOUNT_TOKEN = re.compile(r"(?:(?:milioni|bilioni|elfu|laki)\s*)?\d[\d,.]*\s*(?:milioni|bilioni|elfu|m\b|bn\b)?", re.IGNORECASE)


def _amount_token_len(text: str, pos: int) -> int:
    m = _AMOUNT_TOKEN.match(text, pos)
    return len(m.group(0)) if m else 0


def _average_near(text: str, pos: int, radius: int = 70) -> bool:
    end = pos + _amount_token_len(text, pos)
    return any((max(0, m.start() - end) if m.start() >= pos else max(0, pos - m.end())) <= radius for m in _AVERAGE_CUE.finditer(text))


def monthly_average_stated(text: str) -> bool:
    """True when the text states an AVERAGE monthly figure with no six-month / annual period cue ANYWHERE in it (a single-amount question). Used only after `turnover_period` returned 'monthly'; anything else keeps the engine's
    never-guess exit for a rate (PROGRESS 4at)."""
    ql = text.lower()
    if not _AVERAGE_CUE.search(ql):
        return False
    return not any(re.search(pat, ql) for period, pat in _TURNOVER_PERIOD_CUES if period in ("six_month", "annual"))

# ── TWO PERIOD-LABELLED TURNOVER FIGURES, NO BOUND (2026-11-17, founder-approved after the gate-4 enumeration found eval_333 / eval_353 regressed) ──────────────────────────────────────────────────────────────────
# "Mapato yangu ni TZS 199,000,000 kwa mwaka na TZS 99,000,000 kwa miezi 6 -- je nasajili VAT?" The route reaches the engine (the 'VAT route gaps' extension, 8ff677a) but the engine's two-amount reader only knew a BOUND plus one figure, so
# it ASKED for figures the user had already given. Here each figure takes the period cue it is NEAREST to; exactly one must be ANNUAL and exactly one SIX-MONTH, so each limb can be tested against its own threshold.
# NARROW BY CONSTRUCTION (R17): exactly TWO plausible amounts; neither governed by a bound/lower-bound cue (that is the other path); each with a period cue within 70 characters of its edge, assigned to the NEAREST amount; no monthly /
# weekly cue anywhere near either figure; the pair must not BE the two statutory thresholds (TZS 200,000,000 AND TZS 100,000,000: "kizingiti ni 200M kwa mwaka au 100M kwa miezi 6?" states the thresholds, not a turnover).
# Anything else returns None and the engine asks, exactly as before.
def turnover_pair_with_periods(text: str):
    """(annual_amount, six_month_amount) when the text states one ANNUAL and one SIX-MONTH turnover figure and nothing else; else None."""
    located = [(pos, amt) for pos, amt in swn.parse_amounts_located(text) if amt >= swn.MIN_PLAUSIBLE_AMOUNT]
    if len(located) != 2:
        return None
    if any(_bound_governed(text, pos, _BOUND_VERB_RE, _BOUND_PREP_RE) or _bound_governed(text, pos, _LOWER_VERB_RE, _LOWER_PREP_RE) for pos, _a in located):
        return None
    spans = [(pos, pos + _amount_token_len(text, pos)) for pos, _a in located]
    ql = text.lower()

    def edge(m, sp):
        return max(0, m.start() - sp[1]) if m.start() >= sp[0] else max(0, sp[0] - m.end())

    assigned = [[], []]
    for period, pat in _LOCAL_PERIOD_CUES:
        for m in re.finditer(pat, ql):
            d = [edge(m, spans[0]), edge(m, spans[1])]
            k = 0 if d[0] <= d[1] else 1
            if d[k] <= 70:
                assigned[k].append((d[k], period))
    if any(not a for a in assigned):
        return None
    nearest = []
    for a in assigned:
        a.sort()
        if a[0][1] == "monthly":
            return None
        nearest.append(a[0][1])
    if sorted(nearest) != ["annual", "six_month"]:
        return None
    annual = located[nearest.index("annual")][1]
    six = located[nearest.index("six_month")][1]
    if annual == 200_000_000 and six == 100_000_000:
        return None
    return annual, six


# ── THE MIRROR: A LOWER BOUND IS "AT LEAST B", NOT "B" (2026-11-12) ────────────────────────────────
#
# "Mauzo yangu ya mwaka yamezidi TZS 100 milioni, je ni lazima kusajili VAT?" was answered "hapana,
# mauzo yako ya TZS 100,000,000 hayajafikia kizingiti" -- the exact-figure reading of a sentence that says
# sales EXCEEDED 100M. To a trader whose turnover is 250M that is a confident denial of a legal duty, the
# shape this project has said ends the pilot. Same defect class as the upper bound, opposite direction.
#
# Only EXPLICIT "more than / exceeded" cues. "yamefika" / "has reached" stay figures: reaching a number is
# how people state an exact turnover, and the gate corpus reads it that way.
#
# PRECEDENCE: NEGATION WINS. "does not exceed TZS 200 million" contains the English lower-bound cue
# "exceed"; it is an UPPER bound, so a lower reading is refused whenever an upper cue also governs the amount.
_LOWER_VERB = (
    r"(?:ya|i|ni|u|tu|wa)mezidi|(?:ya|i|ni|u|tu|wa)mevuka|yanazidi|inazidi|nazidi|unazidi|"
    r"(?:have|has)\s+(?:already\s+)?(?:exceeded|surpassed)|exceed(?:s|ed)?|surpass(?:es|ed)?")
_LOWER_PREP = r"zaidi\s+ya|juu\s+ya|above|over|more\s+than|in\s+excess\s+of"
_LOWER_VERB_RE = re.compile(rf"\b(?:{_LOWER_VERB})\b", re.IGNORECASE)
_LOWER_PREP_RE = re.compile(rf"\b(?:{_LOWER_PREP})\b", re.IGNORECASE)


def lower_bound_amount(text: str):
    """The sole plausible amount IF it is the object of a LOWER-bound ("at least / more than") cue, else
    None. Never fires when an upper-bound cue also governs the amount (negation wins)."""
    if upper_bound_amount(text) is not None:
        return None
    return _bound_amount(text, _LOWER_VERB_RE, _LOWER_PREP_RE)


# 2026-12-08 (item 3, founder): the sectors TRA's E-Fiscal Devices page lists for the second phase of the EFD rollout (locked fact efd_threshold_tzs_11m). NARROW BY CONSTRUCTION (R17): only unambiguous
# business phrases, never a bare "bar"/"simu"/"dawa". The "prime area (rent payable)" group has no extractor on purpose: nothing in a question reliably states it, so it stays a conditional in the answer.
_EFD_LISTED_GROUP_CUES = (
    "duka la dawa", "maduka ya dawa", "duka la madawa", "maduka ya madawa", "pharmacy", "famasia",
    "kituo cha mafuta", "vituo vya mafuta", "petrol station", "gas station", "kituo kidogo cha mafuta",
    "duka la vipuri", "maduka ya vipuri", "vipuri vya", "spare parts", "spare part",
    "duka la hardware", "maduka ya hardware", "vifaa vya ujenzi", "hardware shop", "duka la vifaa vya ujenzi",
    "duka la simu", "maduka ya simu", "phone shop", "mobile phone shop",
    "mini supermarket", "supermarket ndogo", "maduka makubwa madogo",
    "duka la jumla ndogo", "sub wholesale", "sub-wholesale",
    "duka la elektroniki", "maduka ya elektroniki", "duka la vifaa vya elektroniki", "electronic shop",
    "baa yangu", "baa yetu", "baa ndogo", "nina baa", "tuna baa", "naendesha baa", "mgahawa", "migahawa", "restaurant", "hoteli ya chakula",
)


def states_efd_listed_group(text: str) -> bool:
    """True when the question names a business of a TRA-listed EFD sector (pharmacy, bar, restaurant, petrol station, spare parts, hardware, phone shop, mini supermarket, sub-wholesale, electronics)."""
    ql = text.lower()
    return any(c in ql for c in _EFD_LISTED_GROUP_CUES)


def states_vat_registered(text: str) -> bool:
    """True when the trader says they are ALREADY VAT-registered."""
    ql = text.lower()
    return any(c in ql for c in _VAT_REGISTERED_CUES)


# === CORPORATE / PARTNERSHIP INCOME TAX — a company/partnership asking about its own tax ====
# Built alongside the presumptive engine's own entity veto (below), which excludes exactly the
# entities this route exists to serve — a company/partnership routed to the individual
# turnover table gets a wrong figure with the engine's authority (probe pic_04, 2026-08-23).
# This route gives those entities somewhere correct to land instead of falling through to fact.
#
# REACHABILITY, MEASURED BEFORE SHIPPING, NOT ASSUMED (per the plan this route was scoped
# under). PAYE's natural path (path 2 below, unchanged) claims bare `kodi ya mapato` whenever
# {number + PAYROLL context + money-ask} all hold — e.g. "Kampuni yangu ina wafanyakazi 20,
# kodi ya mapato ni ngapi?" satisfies path 2 (payroll context = "wafanyakazi") and would return
# "paye" before any check placed after path 2 could ever run. This route is placed as path 1b,
# BEFORE path 2, specifically so entity evidence wins regardless of what else the message
# mentions. Swept live against the full 400-row gate + probe corpora after being added (see
# tests/test_corporate_tax_routing.py): zero PAYE rows diverted — none of the recorded gate
# corpus phrasings for PAYE name an entity word, so this route's positive gate and PAYE's path 2
# do not currently compete for the same real question, only for the constructed one above.
#
# NARROW BY CONSTRUCTION (R17 step 4): the entity word is the gate, not the tax phrase alone.
# Bare `kodi ya mapato` without a named entity behaves exactly as it did before this route
# existed — falls to path 2's PAYE claim if payroll context is present, otherwise to fact/RAG.
_CORPORATE_ENTITY_CUES = ["kampuni", "shirika", r"\bcompany\b", r"\bltd\b", r"\bplc\b"]
_PARTNERSHIP_ENTITY_CUES = ["ubia", "ushirikiano wa kibiashara", r"\bpartnership\b"]
# "amt" ADDED 2026-09-05, as \bamt\b, NOT a bare substring -- checked before adding, not
# assumed safe: bare "amt" is a substring of ordinary Swahili verb forms with the object
# infix "m" ("inamtaka" = wants him/her, "inamtambua" = recognises him/her), both already
# present in this project's own gate corpora. A bare-substring "amt" cue would have matched
# either verb form inside ANY message that also names a corporate entity -- caught by
# checking, exactly the R17 discipline this project already has a name for. `\bamt\b`
# requires a non-word boundary on both sides, which "inamtaka"/"inamtambua" never present
# (the "amt" span sits between two word characters), so it does not match them.
# THREE CUES ADDED 2026-09-05 -> 2026-09-23, closing the TAX conjunct for three of the four
# gaps the extended-078 probe set exposed live. Each gap was diagnosed PER CONJUNCT by calling
# is_corporate_entity()/asks_corporate_income_tax() on the verbatim probe strings, not inferred
# from the replies:
#   ext_05  "...ile kodi ya MAKAMPUNI yenye hasara?"      entity OK, tax cue MISSED
#   ext_07  "...ile kodi maalum ya MAKAMPUNI yenye hasara" entity OK, tax cue MISSED
#   ext_04  "Sasa TUNADAIWA KODI gani?"                    entity OK, tax cue MISSED
# ext_05's is a plain symmetry gap: "kodi ya kampuni" was present and its PLURAL was not, and
# "makampuni" does not contain "kampuni" at the point the cue needs it. ext_04's is register:
# an owner says "what tax are we charged", not "corporate income tax".
#
# `nadaiwa kodi` is the INFLECTION-FAMILY form (R17 step 4): it is a substring of ninadaiwa /
# tunadaiwa / nadaiwa, so one cue replaces three. `makampuni yenye hasara` subsumes the
# ext_07-specific "kodi maalum ya makampuni", so that candidate was dropped rather than added.
#
# `kodi gani` WAS TESTED AND DELIBERATELY REJECTED. It reaches ext_04 and, measured, diverts
# nothing in the corpus (7 hits, 1 route change) -- but it is semantically the whole space of
# "which tax?", so any company asking about ANY tax topic would be handed to the AMT engine,
# which is the eval_211 harm exactly. A cue is rejected on what it COULD capture, not only on
# what this corpus happens to contain (R21: the sweep is a lower bound).
#
# SWEPT BEFORE SHIPPING, not after: eval/routing/sweep_corporate_gate_widening_2026_09_23.py
# over all 1,167 committed corpus questions. The full shipped set produces EIGHT route changes,
# every one of them `none -> corporate_tax` on a corporate listing/AMT question, ZERO diversions
# away from any existing route, and eval_211 unchanged at `none`.
#
# "amt" ADDED 2026-09-05, as \bamt\b, NOT a bare substring -- see the note above the entity cues.
_CORPORATE_INCOME_TAX_CUES = ["kodi ya mapato ya kampuni", "kodi ya mapato ya shirika",
                              "kodi ya kampuni", "kodi ya makampuni",
                              "kodi ya shirika", "corporate tax",
                              "corporation tax", "kodi ya mapato", r"\bamt\b",
                              "makampuni yenye hasara", "nadaiwa kodi"]

# SELF-LISTING AS ENTITY EVIDENCE (added 2026-09-23). ext_03 -- "Tulioorodheshwa DSE mwaka jana
# lakini ni asilimia 15 tu ya hisa zetu ndizo mikononi mwa umma. Tunalipa kodi ipi?" -- failed
# the ENTITY conjunct, not the tax one: it names no entity noun at all. But only a company can
# be listed on an exchange, so the 1pl listing verb IS the entity evidence, and this row is the
# public-float branch (para 3(2)(a)) that the corporate engine exists to answer.
#
# `orodheshwa` is the inflection-family substring covering tume-/tulio-/hatuja-/ime-/haija-
# orodheshwa -- one cue instead of the four hand-written variants that were also swept. Measured
# over 1,167 questions: 8 matches, 5 route changes, all to corporate_tax, all correct; the other
# 3 already routed there via an entity noun.
#
# FORWARD-LOOKING RISK, recorded because the `soko la hisa` incident on the same day is exactly
# this shape in reverse: "orodheshwa" is also the verb for a product being ON A LIST, and Tier 1B
# (EAC STR) turns on the COMMON LIST -- "bidhaa zilizoorodheshwa". Nothing collides today because
# Tier 1B is not built. When it is, re-run the sweep above BEFORE adding STR vocabulary; a domain
# build is precisely what silently makes an existing cue over-broad.
_CORPORATE_SELF_LISTING_CUES = ["orodheshwa"]

_DSE_CUES = ["dse", "dar es salaam stock exchange", "soko la hisa"]
_DSE_NEGATED_CUES = ["haijaorodheshwa", "hatujaorodheshwa", "sijaorodheshwa", "not listed",
                     "sijaorodhesha"]

# === CORPORATE AMT SECTOR EXEMPTION (s.4(8)) -- added 2026-09-05 =========================
# corporate_tax_rate_statement()'s sector-exemption branches (agriculture/health/education,
# permanent; tea processing, time-limited) existed and were unit-tested since the 2026-09-01
# corporate/partnership source pass, but nothing anywhere extracted a sector from question
# text -- the branches were unreachable from a live question. Confirmed live 2026-09-05
# (eval/controls/corporate_domain_live_probe_2026_09_05.json): an agriculture company and a
# private school, both asking about AMT after 3 loss years, were BOTH told "yes, pay AMT" --
# wrong, both sectors are exempt. This closes that gap.
#
# NARROW BY CONSTRUCTION (R17 step 4), and swept for collisions BEFORE shipping, not after --
# bare "kilimo"/"afya"/"elimu" are common words that already appear standalone throughout
# this project's own corpora (GN605A minimum-wage sector lists, OOC adversarial probes,
# mw_sector_resolution.json) for reasons that have nothing to do with corporate AMT. The
# risk that matters here is narrower than a routing collision, though: these cues only ever
# run to REFINE an answer inside an ALREADY-confirmed corporate_tax question (entity +
# income-tax/AMT/DSE cue already matched), never to trigger the route themselves. Even so,
# a bare sector word inside a genuine corporate_tax question is not enough to prove the
# ASKING company is itself in that sector -- "kampuni yetu inauza mbolea kwa wakulima" (we
# sell fertiliser to farmers) mentions kilimo-adjacent vocabulary without the company itself
# conducting agriculture, and s.4(8) exempts a corporation "conducting agricultural
# business," not one merely serving that sector. So every phrase below requires the
# ENTITY-DESCRIBING form (kampuni/shirika/shule/chuo/hospitali possessively tied to the
# sector), never a bare sector noun -- swept against this project's adversarial-probe
# discipline (see tests/test_corporate_sector_extraction.py) with probes built specifically
# to mention the risky words in a NON-exempt, in-scope corporate context.
_SECTOR_CUES = {
    "agriculture": ["kampuni ya kilimo", "kampuni yetu ya kilimo", "shirika la kilimo",
                    "shirika letu la kilimo", "kampuni inayofanya kilimo",
                    "kampuni yetu inayofanya kilimo", "kampuni inayojishughulisha na kilimo",
                    "kampuni yetu inayojishughulisha na kilimo"],
    "health": ["kampuni ya afya", "kampuni yetu ya afya", "shirika la afya",
               "shirika letu la afya", "hospitali yetu", "kituo chetu cha afya",
               "zahanati yetu", "kampuni inayotoa huduma za afya",
               "kampuni yetu inayotoa huduma za afya"],
    "education": ["kampuni ya elimu", "kampuni yetu ya elimu", "shirika la elimu",
                  "shirika letu la elimu", "shule yetu", "chuo chetu",
                  "taasisi yetu ya elimu", "kampuni inayotoa elimu",
                  "kampuni yetu inayotoa elimu"],
    "tea_processing": ["usindikaji wa chai", "kiwanda cha chai", "kiwanda chetu cha chai",
                       "kampuni ya chai", "kampuni yetu ya chai"],
}

# Loss-year count ("miaka mitatu mfululizo ya hasara") — digit form plus the small set of
# spelled numerals this context plausibly uses (a loss-year count is never large). Outside this
# set, corporate_loss_years returns None and the engine's ordinary-rate branch governs — never
# a guessed AMT trigger.
_YEAR_WORDS = {"mwaka mmoja": 1, "miaka miwili": 2, "miaka mitatu": 3, "miaka minne": 4,
              "miaka mitano": 5, "miaka sita": 6, "miaka saba": 7, "miaka minane": 8,
              "miaka tisa": 9, "miaka kumi": 10}
_LOSS_YEARS_DIGIT = re.compile(r"(?:mwaka|miaka)\s+(\d{1,2})\s+mfululizo")
_LOSS_CUE = re.compile(r"hasara|loss")


def is_corporate_entity(text: str) -> bool:
    """True when the question identifies a company/corporation as the entity asking.

    Two kinds of evidence, kept in separate lists because they are different claims:
    an entity NOUN ("kampuni", "shirika"), or a SELF-LISTING VERB ("tulioorodheshwa") --
    only a company can be listed on an exchange, so saying "we are listed" identifies the
    speaker as one without ever naming the noun. ext_03 is the live case (2026-09-05).
    """
    ql = text.lower()
    return any(re.search(c, ql) if c.startswith(r"\b") else c in ql
              for c in list(_CORPORATE_ENTITY_CUES) + list(_CORPORATE_SELF_LISTING_CUES))


def is_partnership_entity(text: str) -> bool:
    """True when the question names a partnership as the entity asking."""
    ql = text.lower()
    return any(re.search(c, ql) if c.startswith(r"\b") else c in ql
              for c in _PARTNERSHIP_ENTITY_CUES)


_CORP_NEIGHBOUR_VETO = re.compile(
    r"(?<![a-z])(?:gawio|gawiwa|mgao|dividen[a-z]*|zuio|withhold[a-z]*|return|tamko|kuwasilisha|kuwasilishwa|kujaza|inajaza|inalijaza|mfumo|faini|adhabu|penalt[a-z]*|riba|royalt[a-z]*|mrabaha|"
    r"capital\s+gains?|hailazimiki|hahitaji|deadline|muda\s+wa\s+mwisho|stamp|leseni|kusajili|usajili)(?![a-z])")


def asks_corporate_income_tax(text: str) -> bool:
    ql = text.lower()
    return any(re.search(c, ql) if c.startswith(r"\b") else c in ql
              for c in _CORPORATE_INCOME_TAX_CUES)


# --- RENT WITHHOLDING (2026-09-26) ------------------------------------------------------
# NARROW BY CONSTRUCTION (R31 step 2, checked BEFORE shipping, not narrowed afterwards).
# The route requires a RENT term AND a WITHHOLDING term. The conjunction is the whole design,
# because a bare rent cue is KNOWN to collide: eval_258 --
#   "Nalipa kodi ya pango TZS 850,000 kwa mwezi kwa ofisi, hii inaingia kwenye hesabu ya SDL?"
# -- contains `kodi ya pango` AND a commercial cue (`ofisi`), and is an SDL question whose
# correct answer is that rent does NOT enter the SDL base. A bare `kodi ya pango` cue would
# divert it into a rent-WHT answer: the eval_211 harm class exactly, a wrong-TOPIC answer
# delivered with full engine authority. eval_258 has no withholding verb, so requiring one
# excludes it by construction rather than by a later exception.
_RENT_TERM_CUES = [r"\bpango\b", r"\bkodi ya pango\b", r"\brent\b", r"\brental\b"]
# Swahili -kata- ("cut/deduct") carries the withholding sense across inflections
# (kunikata, nikate, inakatwa, kukata), so the stem is matched with `kodi` required nearby
# rather than enumerating forms. `zuio`/`kuzuia` is the formal term.

# SUBJUNCTIVE CONCORD (2026-09-29). THE SUBJUNCTIVE HAS NO TENSE SLOT — `ni+m+kat+E`, not
# `ni+na+m+kata` — so `_object_concord` cannot reach it BY CONSTRUCTION. That builder's host
# is subject+TENSE, and the required tense marker is exactly the property that makes it safe
# against `waKATi`/`kaMPUNI`. It is not a gap in that function; it is a different paradigm.
#
# WHAT THAT COST. `_WITHHOLDING_CUES` held exactly ONE subjunctive form, the bare 1sg
# `nikate`, and every object-marked form missed — `nimkate` ("let me deduct from HIM"), the
# ordinary way a tenant asks. Measured through the full pipeline before this fix
# (eval/results/rent_wht_pipeline_probes_BEFORE_2026_09_29.json): 5 of 5 natural phrasings
# routed to `none` while both formal-register rows routed correctly. R31's "an engine
# reachable only by the technical term serves the users who least need it", and the
# half-populated-closed-class defect this module's own `_object_concord` docstring already
# names for _APPLICABILITY_CUES (three of five) and _NSSF_EMPLOYEE_CUES (none of five).
#
# THE OBJECT INFIX IS REQUIRED FOR `-kate` AND OPTIONAL FOR `-zuie`, AND THE ASYMMETRY IS THE
# WHOLE SAFETY PROPERTY — it is not tidiness, and it must not be regularised away:
#
#   `mkate` IS THE SWAHILI FOR BREAD and parses as subject-prefix `m-` + `kate`. A pattern
#   that makes the infix optional matches it, and a bakery question that also mentions its
#   `pango` then completes `asks_rent_withholding`'s conjunction and routes to the rent
#   engine — a wrong-TOPIC answer with full engine authority, the eval_211 harm class.
#   Verified both ways, not assumed: the optional-infix form matches bare `mkate`, the
#   shipped form does not, and `mkate` occurs in the corpora. Probe rwp_10 holds the line.
#
#   `-zuie` has no such homograph, and requiring an infix there would drop `nizuie` ("should
#   I withhold anything?") — an intransitive phrasing with no object to mark. Probe rwp_04.
#
# Persons + cl.9 only (`i`, for "kampuni izuie"). The wider noun-class list is deliberately
# NOT used: nothing here needs cl.7/8/11, and every member added is another collision surface
# for no reachability gain (R17 step 4, narrowest form that closes the case).
_SUBJ_PREFIX = r"(?:ni|u|a|tu|m|wa|i)"


def _subjunctive_concord(stem_e: str, require_object: bool) -> str:
    """Regex source matching the SUBJUNCTIVE forms of one verb stem (stem given ending -e).

    ALL FIVE INFIX MEMBERS, ALWAYS — same contract as `_object_concord`, for the same reason:
    a closed class written out in full cannot be half-populated by accident. `-mw-` is dropped
    because it is the pre-vocalic allomorph and both stems used here are consonant-initial.
    """
    infixes = []
    for member in _OBJECT_INFIX:
        for form in _OBJECT_INFIX_ALT.get(member, (member,)):
            if form == "mw":
                continue
            infixes.append(form)
    alt = "|".join(sorted(set(infixes), key=len, reverse=True))
    quantifier = "" if require_object else "?"
    return rf"\b{_SUBJ_PREFIX}(?:{alt}){quantifier}{stem_e}\b"


_WITHHOLDING_CUES = [r"\bzuio\b", r"kuzuia", r"withhold", r"\bwht\b",
                     r"\bkat[ae]\w*\s+kodi\b", r"\bkodi\s+\w*kat\w*\b",
                     r"ku\w*kata\s+kodi", r"\bnikate\b", r"\bkunikata\b",
                     # See the SUBJUNCTIVE CONCORD block above for why one requires the
                     # object infix and the other does not.
                     _subjunctive_concord("kate", require_object=True),
                     _subjunctive_concord("zuie", require_object=False)]


def asks_rent_withholding(text: str) -> bool:
    """True only when the question asks about WITHHOLDING on RENT specifically.

    Both limbs required. See the collision note above: the rent limb alone matches eval_258,
    an SDL question. Swept over all corpora before shipping --
    eval/routing/sweep_rent_wht_routing.py.
    """
    ql = text.lower()
    has_rent = any(re.search(c, ql) for c in _RENT_TERM_CUES)
    has_wht = any(re.search(c, ql) for c in _WITHHOLDING_CUES)
    return has_rent and has_wht


# Commercial-letting cues. Tied to the PREMISES being let, not to the asker being in
# business: a trader asking about the house he lives in is not a commercial letting.
_COMMERCIAL_LETTING_CUES = [r"\bofisi", r"\bduka", r"\bkibiashara\b", r"\bbiashara\b",
                            r"\bgodown\b", r"\bstoo\b", r"\bkiwanda"]
_RESIDENTIAL_LETTING_CUES = [r"nyumba ya kuishi", r"\bkuishi\b", r"\bmakazi\b",
                             r"chumba cha kulala"]


def rent_letting_is_commercial(text: str):
    """True | False | None — whether the LETTING is commercial.

    None is a first-class answer and the common one. Returns None when both families match
    (e.g. ext_43's "nyumba kijijini" let to a "mfanyabiashara mdogo"), because a residential
    house let to a trader is exactly the case the TRA table's "For commercial purposes"
    wording does not settle, and guessing it would put a confident rate on an unsettled
    question. The engine states which case the figure is stated for instead.
    """
    ql = text.lower()
    commercial = any(re.search(c, ql) for c in _COMMERCIAL_LETTING_CUES)
    residential = any(re.search(c, ql) for c in _RESIDENTIAL_LETTING_CUES)
    if commercial and not residential:
        return True
    if residential and not commercial:
        return False
    return None


def corporate_sector(text: str):
    """The s.4(8) AMT-exemption sector the question describes the ASKING company as being
    IN, or None -- "agriculture" | "health" | "education" | "tea_processing". Only ever
    meaningful to call once the message has already been confirmed a corporate_tax
    question (entity + income-tax/AMT/DSE cue); this refines that answer, it never triggers
    the route itself. Every cue phrase ties the sector to the entity possessively/
    descriptively (e.g. "kampuni ya kilimo", "shule yetu") -- a company merely mentioning a
    sector it sells to or serves ("tunauza mbolea kwa wakulima") does not match, since s.4(8)
    exempts a corporation CONDUCTING that business, not one adjacent to it. See the R17
    adversarial coverage in tests/test_corporate_sector_extraction.py."""
    ql = text.lower()
    for sector, cues in _SECTOR_CUES.items():
        if any(c in ql for c in cues):
            return sector
    return None


def is_dse_listed(text: str):
    """True | False | None — whether the question states the corporation is DSE-listed."""
    ql = text.lower()
    if not any(c in ql for c in _DSE_CUES):
        return None
    if any(c in ql for c in _DSE_NEGATED_CUES):
        return False
    return True


_DSE_FLOAT_PCT = re.compile(r"asilimia\s*(\d{1,3})\s*ya\s*hisa|(\d{1,3})\s*%\s*ya\s*hisa")


def dse_public_float_percent(text: str):
    """The stated public-float percentage as a raw int, or None. Comparison against the
    current 25% qualifying threshold is the engine's job (rules_engine.rates), not the
    router's — this function only reads what the question states."""
    m = _DSE_FLOAT_PCT.search(text.lower())
    if not m:
        return None
    return int(m.group(1) or m.group(2))


def corporate_loss_years(text: str):
    """Consecutive loss-year count as a raw int, or None. Requires an explicit loss cue
    ('hasara') in addition to the year phrase, so a question naming years for an unrelated
    reason (a listing anniversary, a licence term) is not misread as a loss history."""
    ql = text.lower()
    if not _LOSS_CUE.search(ql):
        return None
    for phrase, value in _YEAR_WORDS.items():
        if phrase in ql:
            return value
    m = _LOSS_YEARS_DIGIT.search(ql)
    if m:
        return int(m.group(1))
    return None


# === PRESUMPTIVE INCOME TAX — the tax a duka owner actually pays ==========================
# Coverage item, not a defect fix: the 2026-08-16 coverage measurement found 12 of 12
# questions from an ordinary trader's month reaching NO deterministic route and having NO
# fact behind them, and presumptive tax is the most common of those. It is the first route
# added to close a coverage gap rather than a wrong answer.
#
# NARROW BY CONSTRUCTION (R17 step 4). Named presumptive vocabulary only, plus one
# context-gated second path. `makadirio` alone is NOT here: it is the ordinary word for
# "estimate" and appears in budget/valuation senses; `kodi ya mapato` alone is NOT here
# either — it covers employment and corporate income tax, neither of which this engine can
# answer. The second path therefore demands BOTH a business-income-tax phrase AND the
# trader's own-turnover claim, the same ownership gate the VAT arm needed.
_PRESUMPTIVE_CUES = ["kodi ya makadirio", "kodi ya makisio", "makadirio ya kodi ya mapato",
                     "kodi ya kadirio", "presumptive tax", "presumptive income tax"]
_BUSINESS_INCOME_TAX_CUES = ["kodi ya mapato ya biashara", "kodi ya mapato ya duka",
                             "kodi ya biashara yangu", "kodi ya biashara yetu",
                             "business income tax",
                             # BARE `kodi ya mapato` (added 2026-08-23). The qualified forms
                             # above require the user to say "...YA BIASHARA / YA DUKA", so the
                             # commonest phrasing of the commonest duka tax question —
                             # "mauzo yangu ni milioni 30... nalipa KODI YA MAPATO kiasi gani?"
                             # — fell to the fact path while the technical term `makadirio`
                             # reached the engine. AN ENGINE REACHABLE ONLY BY THE TECHNICAL
                             # TERM SERVES THE USERS WHO LEAST NEED IT.
                             #
                             # It is broad on its own, which is why it is safe only in the
                             # conjunction it sits in: a turnover cue AND a money magnitude AND
                             # no veto. Sweep of 475 corpus rows: ZERO moved. The one hazard the
                             # corpus could not show was found by an authored probe — see
                             # _PRESUMPTIVE_VETO's entity arm.
                             "kodi ya mapato"]

# THE OWNERSHIP GATE, AND IT IS NOT A COPY OF THE VAT ONE. The first version of this route
# required only {presumptive cue + magnitude} and the 5,595-row sweep diverted FOUR corpus
# rows, THREE of which would have been answered wrongly:
#   * "...ina mapato ya TZS 40,000,000 ... Ninatumia mfumo wa kodi ya makisio?" — asks WHICH
#     REGIME applies, and states `mapato` (income), not `mauzo` (turnover)
#   * "...nitajua vipi ikiwa ninapaswa kutumia presumptive tax AU MFUMO WA KAWAIDA?" — the
#     ELECTION question of para 2(1)(c), which no amount answers
#   * "'presumptive tax rate class a' kwa magari ya abiria ... TZS 250,000" — the TRANSPORT
#     schedule (para 2(5)), which this engine does not implement; the 250,000 is a TAX figure,
#     and computing on it returns "TZS 0" to a daladala owner
# Hence: turnover vocabulary only. `mapato yangu` is deliberately ABSENT even though the VAT
# arm carries it — `mapato` can mean profit, and 3.5% of profit is not 3.5% of turnover. The
# narrower list is the cost of the engine's authority.
_PRESUMPTIVE_TURNOVER_CUES = ["mauzo yangu", "mauzo yetu", "mauzo ya biashara yangu",
                              "mauzo ya biashara yetu", "mauzo ya duka langu",
                              "mauzo ya duka letu", "biashara yangu ina mauzo",
                              "biashara yetu ina mauzo", "duka langu lina",
                              "duka letu lina", "nauza", "ninauza", "tunauza",
                              "nimeuza", "tumeuza", "mzunguko wangu", "mzunguko wetu",
                              "my turnover", "my sales"]

# Other schedules under the SAME paragraph that this engine does not implement, and the
# regime-choice question that no figure answers. Vetoing is the honest behaviour: para 2(5)'s
# per-vehicle table is a different computation, and returning the turnover table's answer for
# it is a wrong number with the engine's authority behind it.
_PRESUMPTIVE_SCHEDULE_VETO_PATTERN = (
    r"daladala|abiria|magari|gari\s+la\s+biashara|bodaboda|bajaji|teksi|\btaxi\b|"
    r"class\s+[abcd]\b|tour\s+service|kubeba\s+mizigo|\btani\b|tonne|"
    r"au\s+mfumo\s+wa\s+kawaida|nitajua\s+vipi")

# ENTITY ARM (2026-08-23), required by the bare `kodi ya mapato` cue and found by an AUTHORED
# PROBE after a completely clean 475-row corpus sweep — R17 exactly.
#
# Presumptive is First Schedule para 2's regime for a resident INDIVIDUAL. A company pays 30% on
# PROFIT. And `_PRESUMPTIVE_TURNOVER_CUES` contains "nauza", which is a SUBSTRING of "i-nauza" —
# so "Kampuni yangu INAUZA bidhaa za milioni 50" already satisfied the turnover gate before this
# cue existed. With the bare cue and without this arm, probe pic_04 routed a company to the
# individual turnover table: a wrong figure carrying the engine's authority. No corpus row has
# that shape, so nothing but the probe could have found it.
#
# KEPT AS ITS OWN NAMED PATTERN, and composed below, for the same reason ROUTING-GAP-B's cues
# are: a blast-radius sweep must be able to subtract exactly this arm to reconstruct the
# before-state. An earlier sweep inlined a mechanism it could not turn off and reported a false
# zero radius for it.
_PRESUMPTIVE_ENTITY_VETO_PATTERN = (
    r"kampuni|shirika|\bcompany\b|\bltd\b|\bplc\b|ubia|ushirikiano\s+wa\s+kibiashara|"
    r"partnership")

# A NAMED presumptive cue ("kodi ya makadirio") PLUS a turnover (`mauzo`, never `mapato`) with a figure, WITHOUT the first-person
# ownership word (2026-11-13, coverage survey): "Kodi ya makadirio kwa mauzo ya milioni 40 ni kiasi gani?" and "Nina duka, mauzo milioni 80
# kwa mwaka, kodi ya makadirio ni ngapi?" routed to `none` because the turnover list demands `mauzo yangu`. Only usable WITH an explicit
# presumptive cue -- the bare `kodi ya mapato` path keeps requiring the ownership word, since there it is the only evidence the asker is
# a trader. The same veto (schedule + entity) applies. Its own named pattern so a sweep can subtract it.
_PRESUMPTIVE_NAMED_TURNOVER_PATTERN = (r"(?<![a-z])mauzo\s+(?:ya\s+|ni\s+|yaliyofikia\s+|yetu\s+|ya\s+mwaka\s+(?:ni\s+|ya\s+)?)?"
                                       r"(?:(?:tzs|tsh|sh)\.?\s*)?(?:milioni|laki|elfu|\d)")
_PRESUMPTIVE_NAMED_TURNOVER = re.compile(_PRESUMPTIVE_NAMED_TURNOVER_PATTERN)

_PRESUMPTIVE_VETO = re.compile(
    _PRESUMPTIVE_SCHEDULE_VETO_PATTERN + r"|" + _PRESUMPTIVE_ENTITY_VETO_PATTERN)

# RECORD-KEEPING, the categorical axis of the statutory table. Consulted ONLY inside the
# presumptive branch, so a false positive cannot leak into another route — but it CAN change
# a figure, so both polarities are explicit and neither is a default: absent evidence returns
# None and the caller clarifies (and only where the answer would differ — see
# rules_engine.presumptive.records_status_matters).
_KEEPS_RECORDS_CUES = ["natunza kumbukumbu", "ninatunza kumbukumbu", "tunatunza kumbukumbu",
                       "naweka kumbukumbu", "ninaweka kumbukumbu", "tunaweka kumbukumbu",
                       "nina vitabu vya mahesabu", "tuna vitabu vya mahesabu",
                       "nina kumbukumbu za mauzo", "tuna kumbukumbu za mauzo",
                       "natunza hesabu", "tunatunza hesabu",
                       "i keep records", "keeping records", "keep proper records"]
_NO_RECORDS_CUES = ["situnzi kumbukumbu", "hatutunzi kumbukumbu", "siwezi kutunza kumbukumbu",
                    "sina kumbukumbu", "hatuna kumbukumbu", "sina vitabu vya mahesabu",
                    "hatuna vitabu vya mahesabu", "siweki kumbukumbu", "hatuweki kumbukumbu",
                    "situnzi hesabu", "sina hesabu za maandishi",
                    "i do not keep records", "i don't keep records", "no records"]

# EXCLUDED SERVICES — para 2(1)(a) as amended by FA2022 s.72(a)(i). A FIRST-PERSON
# self-description only. The cost of a false positive here is telling a trader the regime
# does not apply to them, which is a wrong answer carrying the engine's authority, so the
# list refuses anything that could describe a customer, a supplier or a third party.
_EXCLUDED_SERVICE_CUES = ["mimi ni mshauri", "mimi ni wakili", "mimi ni daktari",
                          "mimi ni mhandisi", "mimi ni mkandarasi", "mimi ni mkufunzi",
                          "mimi ni mtaalamu", "mimi ni mhasibu",
                          "biashara yangu ni ushauri", "biashara yetu ni ushauri",
                          "natoa huduma za ushauri",
                          "natoa huduma za kitaalamu", "natoa mafunzo",
                          "kampuni yangu ya ujenzi", "kampuni yetu ya ujenzi",
                          "biashara yangu ya ujenzi", "biashara yetu ya ujenzi",
                          "i am a consultant", "independent professional"]


def keeps_records(text: str):
    """True | False | None — whether the trader states they keep books of account.

    None means UNSTATED and is never treated as False: the no-records column is the more
    expensive one at low turnover (TZS 100,000 against TZS 30,000 at a turnover of 5M), so
    defaulting would overstate the bill for exactly the trader least able to check it."""
    ql = text.lower()
    if any(c in ql for c in _NO_RECORDS_CUES):
        return False
    if any(c in ql for c in _KEEPS_RECORDS_CUES):
        return True
    return None


def states_excluded_service(text: str) -> bool:
    """True when the asker describes THEMSELVES as outside the presumptive regime."""
    ql = text.lower()
    return any(c in ql for c in _EXCLUDED_SERVICE_CUES)


# --- the polarity reader, asserted over our OWN threshold copy ---------------
# A two-part answer ("no on the limb I tested, BUT the other limb is open") must not scan as a
# flat no. This is the minimum-wage `ni halali` lesson applied before shipping rather than
# after: a refusal that reads as a verdict is the failure this copy is most prone to, and the
# copy is the thing under test, not the question.
_VERDICT_NEG = ["hapana", "hutakiwi", "hauhitajiki", "huhitaji", "sio lazima", "si lazima"]
_VERDICT_POS = ["ndiyo", "unatakiwa", "ni lazima", "unahitajika", "inatakiwa"]
# A condition left OPEN — the marker that makes a negative partial rather than final.
_CONDITIONAL_MARKERS = ["ikiwa", "endapo", "kama yamezidi", "kama umesajiliwa",
                        "halijamalizika", "lakini hili", "niambie mauzo", "niambie kama"]


def reads_as_unconditional(text: str) -> bool:
    """True when an answer states a verdict with NO condition left open beside it.

    Used as a TEST INSTRUMENT over our own generated copy, not over user questions. The
    assertion it supports: every below-threshold answer must read as CONDITIONAL (this
    returns False), and every above-threshold answer must read as final (returns True). A
    future edit that drops the conditional clause, or that softens an unconditional verdict
    into mush, fails on one side or the other.
    """
    tl = text.lower()
    has_verdict = any(c in tl for c in _VERDICT_NEG + _VERDICT_POS)
    has_condition = any(c in tl for c in _CONDITIONAL_MARKERS)
    return has_verdict and not has_condition


# Swahili number words (so a compute question with no ASCII digit still counts as numeric).
_SWA_NUM = (r"\b(moja|mbili|tatu|nne|tano|sita|saba|nane|tisa|kumi|ishirini|thelathini|"
            r"arobaini|hamsini|sitini|sabini|themanini|tisini|laki|elfu|milioni|mia|robo|"
            r"nusu)\b")


# 'moja kwa moja' is the idiom "directly", not the quantity "one" — strip it before the
# number-word scan so it does not spuriously mark a question as numeric (eval_128).
_NUM_IDIOMS = re.compile(r"moja\s+kwa\s+moja", re.IGNORECASE)


def _has_number(ql: str) -> bool:
    ql = _NUM_IDIOMS.sub(" ", ql)
    return bool(re.search(r"\d", ql)) or bool(re.search(_SWA_NUM, ql))


# ROUTING-GAP-NGAPI (A1). `ngapi` IS the Swahili "how much" — and _MONEY_ASK only carried
# it in the fixed phrases "ni ngapi" / "shilingi ngapi". An inflected verb before it
# ("nitalipa ngapi", "nichangie ngapi", "nakatwa ngapi") matched nothing, so the question
# never reached the compute path and the MODEL free-computed the figure: nat_01 answered SDL
# at 0.5% with no amount at all, nat_19 answered WCF as TZS 300,000 on a 3,000,000 payroll
# (10%, against the real 0.5%). Neither reply carried a deterministic working, which is the
# observable signature of the engine never having run.
#
# VERB-QUALIFIED, NEVER A BARE `ngapi` (R17: prefer the narrowest form that closes the case,
# chosen so one substring covers a whole inflection family). Two noun collisions exist and
# only an AUTHORED probe could find them — the corpus contains neither:
#   kata       = WARD (an administrative area), not only the deduct stem. Hence \w+kata with
#                a REQUIRED prefix, so "kata ngapi zina ofisi za TRA" cannot match while
#                "wananikata ngapi" does.
#   changamoto = CHALLENGE, and it opens with the chang- contribute stem. Safe because the
#                stem must sit immediately before the space: "changamoto ngapi" cannot match.
# The _NONMONEY_ASK guard below still runs afterwards, so "asilimia/siku/mara ngapi" remain
# non-money asks even when a verb form is also present — two independent layers, deliberately.
_VERB_MONEY_ASK = re.compile(
    r"\b(?:\w*lipa|\w*lipe|\w*lipwa|\w*changia|\w*changie|\w*changa|\w+katwa|\w+kata)"
    r"\s+ngapi\b")


def _has_money_ask(ql: str) -> bool:
    ask = any(c in ql for c in _MONEY_ASK) or bool(_VERB_MONEY_ASK.search(ql))
    # A bare 'ni ngapi'/'... ngapi' that is actually a rate/time/count ask does not count,
    # unless an explicit money phrase is also present. The override list is named rather
    # than spelled inline because CONCORD-1 added a third member to it: a question can
    # legitimately carry both a count ask and a money ask ("maduka mangapi ... tunalipa
    # shingapi"), and forgetting to widen this test alongside _MONEY_ASK would have made
    # the contraction fix silently conditional on no count word being present.
    if any(nm in ql for nm in _NONMONEY_ASK) and not any(
            m in ql for m in _EXPLICIT_MONEY_ASK):
        ask = False
    # Net-take-home phrasing is a money 'how-much' request even with no explicit 'kiasi gani'.
    if any(t in ql for t in _TAKEHOME_ASK):
        ask = True
    return ask


# Payroll MONEY MAGNITUDE: a figure that could serve as a computation base. This separates a
# genuine compute question ("mishahara TZS 1,500,000 -> SDL yake?", "mshahara 6,750,000") from
# a rate/deadline/confirmation whose only number is incidental ("asilimia 3.5", "siku 30",
# "tarehe 20", "wafanyakazi 4"). Two signals: a currency/magnitude token, OR a parsed amount
# at/above the extraction layer's own payroll-plausibility floor (swn.MIN_PLAUSIBLE_AMOUNT),
# so a bare large number like 6,750,000 counts while a small rate/day/count does not — keeping
# routing consistent with how extraction itself decides a figure is a real payroll amount.
# Present -> the question may need computing, keep it on the compute path; absent (and no
# money-ask/applicability/derive cue) -> the number is incidental, route to fact/RAG.
_MONEY_MAGNITUDE = re.compile(
    r"\b(tzs|tsh|sh|shilingi|milioni|elfu|laki|dola|dollar|usd|euro|eur|kes|pound|paundi)\b")


def _has_money_magnitude(ql: str) -> bool:
    if _MONEY_MAGNITUDE.search(ql):
        return True
    return any(a >= swn.MIN_PLAUSIBLE_AMOUNT for a in swn.parse_amounts(ql))


# Compute-DERIVATION cue: the question actively asks to derive/compute the levy ("how will my
# X be?", "how do I get X?", "how is X computed?") — compute-intent even when the only number
# offered is a wrong base (a non-payroll count). Such a question belongs on the compute path,
# where the wrong-base / too-small-amount extraction guards clarify SAFELY (never-guess, R8);
# flipping it to fact/RAG would risk fabricating a levy from the wrong base — the separately-
# tracked extraction:small_int_as_money class (eval_263/265/266), deliberately NOT absorbed
# into this money-ask guard.
_DERIVE_CUE = re.compile(
    r"itakuwaje|itakuwa\s+ngapi|naipataje|naichangiaje|naikadiriaje|naihesabuje|"
    r"inahesabuje|inahesabiwa|inakatwa\s+vipi")


def _explicit_levy(ql: str):
    for levy, pats in _EXPLICIT.items():
        if any(re.search(p, ql) for p in pats):
            return levy
    return None


def all_explicit_levies(text: str):
    """Every explicitly-named compute levy in the text, in canonical order (sdl, nssf,
    paye, wcf). D-DECOMP-1: a compute sub-question can name MORE THAN ONE levy
    ("...SDL na NSSF...", "SDL, NSSF, PAYE na WCF"); detect_intent returns only the first
    (_explicit_levy), so the orchestrator used to compute one levy and silently drop the
    rest (eval_318 dropped NSSF). The orchestrator fans a multi-levy compute part out into
    one compute per levy using this list. Bounded to the four explicit levy tokens, so it
    never over-splits ordinary prose. Pure string logic, no model call."""
    ql = text.lower()
    return [levy for levy, pats in _EXPLICIT.items()
            if any(re.search(p, ql) for p in pats)]


def _natural_levy(ql: str):
    for levy, cues in _LEVY_CUES:
        if any(c in ql for c in cues):
            return levy
    if any(g in ql for g in _GENERIC_LEVY):
        return "ambiguous_multi"
    return None


def all_natural_levies(text: str):
    """Every levy resolved by NATURAL CUE, in canonical _LEVY_CUES order.

    ROUTING-GAP-A (2026-08-22). `all_explicit_levies` had no natural-cue counterpart, so
    `Orchestrator._fan_out_multi_levy` — which fans a multi-levy compute part into one compute
    per levy — was structurally blind to nicknamed levies. `_natural_levy` returns the FIRST
    cue match and nothing records the rest.

    THE MEASURED CONSEQUENCE: nat_23 ("...ile ya mafunzo na ile ya uzeeni") routes to compute
    as `nssf` because 'uzeeni' precedes 'mafunzo' in _LEVY_CUES order, the NSSF engine computes
    correctly, and SDL is silently dropped. Confirmed on the live v16 pipeline, not inferred —
    the reply carried NSSF's deterministic working and no SDL at all
    (eval/results/ss8_forced_facts_v16_2026_08_22.json).

    Deliberately NOT a change to `_natural_levy` itself: detect_intent must keep returning ONE
    intent, because every caller downstream assumes a single computation_type. This is the
    enumeration the fan-out needs, exposed alongside it, exactly as all_explicit_levies sits
    alongside _explicit_levy. Pure string logic, no model call.
    """
    ql = text.lower()
    out = []
    for levy, cues in _LEVY_CUES:
        if levy not in out and any(c in ql for c in cues):
            out.append(levy)
    return out


def all_compute_levies(text: str):
    """Every levy named in the text, explicit first then natural, no duplicates.

    What `_fan_out_multi_levy` fans out on. Explicit names lead so the ordering the
    D-DECOMP-1 fan-out already relied on is preserved byte-for-byte for questions that name
    their levies outright — a question with >=2 explicit levies produces the identical list it
    did before this function existed.
    """
    explicit = all_explicit_levies(text)
    return explicit + [lv for lv in all_natural_levies(text) if lv not in explicit]


def detect_intent(text: str) -> str:
    """Return the routing intent: one of COMPUTE_TYPES, 'ambiguous_multi', or 'none'.

    'none' means route to fact/RAG. Deterministic; no model call.
    """
    ql = text.lower()

    # PATH 0 — A RATE ASKED FOR A FUTURE YEAR, WITH NO MONEY FIGURE (2026-11-22). Placed FIRST because the year itself is a number: "kiwango cha SDL itakuwa ngapi mwaka 2027?" would otherwise reach the SDL rate statement (which states 3.5% and
    # never says that a later year's rate is unknown) or the compute path via `_DERIVE_CUE` ("itakuwa ngapi"). A question that also carries a money figure keeps its engine route: it is a computation under current law. The topic's own cue,
    # rate word, tax word, vetoes and ask all still apply inside `fixed_statement_topic`.
    if fixed_statement_topic(text) == "future_year_rate" and not _has_money_magnitude(ql):
        return "fixed_statement"

    # Path 1 — explicit levy named + a number. GUARD (mirrors the natural-path money-ask
    # guard and the applicability-vs-amount guard): only COMMIT to compute when a computation
    # is actually needed. A bare incidental number — a rate ('asilimia 3.5'), a day ('siku
    # 30'/'tarehe 20'), a threshold headcount in a confirmation ('wafanyakazi 4, sivyo?') —
    # in a yes_no/definition/deadline question that merely NAMES the levy is NOT compute-
    # intent; without this guard it hit the compute path and asked for a salary the answer
    # never uses (eval_099/102/127/335/342/343/344/345). Commit to compute when ANY of:
    #   - a money 'how-much' ask (_has_money_ask), OR
    #   - an obligation/applicability cue (is_applicability_question), OR
    #   - a payroll money magnitude to compute from (_has_money_magnitude), OR
    #   - a threshold-crossing count (_COUNT_TRANSITION — eval_124's dedicated never-guess
    #     case from the applicability fix; kept on its own path, not flipped here), OR
    #   - a compute-derivation cue on a wrong base (_DERIVE_CUE — the extraction wrong-base
    #     small_int_as_money cases eval_263/265/266, where extraction clarifies safely).
    # The last two are explicit carve-outs so this guard stays surgical to the rate/deadline/
    # confirmation class and does not disturb mechanisms built/tracked on other lines.
    explicit = _explicit_levy(ql)
    if explicit and _has_number(ql) and (
            _has_money_ask(ql) or is_applicability_question(text)
            or _has_money_magnitude(ql)
            or _COUNT_TRANSITION.search(ql) or _DERIVE_CUE.search(ql)):
        return explicit

    # Path 1a — an SDL THRESHOLD ask ("SDL inaanzia wafanyakazi wangapi?"). 2026-11-22. It carries NO number, so path 1 (explicit levy + a number) never saw it, and the threshold statement the orchestrator already
    # holds (`levy_threshold_statement`, answering WHAT the threshold is) was unreachable for this phrasing while reachable for eval_233's. Narrow by construction: the levy is NAMED (SDL only -- NSSF and WCF have no
    # headcount threshold), the ask is the threshold ask, and the question is about headcount. A headcount in the same question keeps the applicability verdict (the orchestrator's own rule).
    if explicit == "sdl" and not _has_number(ql) and _SDL_THRESHOLD_COUNT_ASK.search(ql):
        return "sdl"

    # Path 1b — CORPORATE / PARTNERSHIP INCOME TAX. Placed here, BEFORE path 2, specifically so
    # a named entity wins over PAYE's bare `kodi ya mapato` natural-path claim regardless of
    # what payroll context the same message happens to mention — see the reachability note on
    # the cue definitions above. Partnership checked first: a partnership entity mentioning a
    # 'kampuni'-adjacent word (e.g. describing a corporate partner) must not steal the route
    # from the more specific partnership question.
    if is_partnership_entity(text) and asks_corporate_income_tax(ql):
        return "partnership_tax"
    # `corporate_loss_years` is DELIBERATELY NOT a trigger on its own here — found by the live
    # reachability sweep (eval/routing/sweep_corporate_tax_routing.py), not assumed safe.
    # eval_211 ("Kampuni yangu imekuwa na hasara miaka 4 mfululizo — je nitaweza kupunguza
    # mapato ya mwaka wa 5 kwa hasara zote bila kikomo?") mentions loss-years but is asking
    # about the LOSS-CARRYFORWARD OFFSET LIMIT (a different, unimplemented FA2024 provision),
    # not AMT applicability. Routing it to corporate_tax on the loss-year mention alone made
    # the engine answer AMT applicability with its full authority to a question it was never
    # asked — a wrong-topic answer, not a wrong number, but the same class of harm. The gate
    # is the income-tax/DSE cue; loss-years is read by the engine only to REFINE an answer to
    # a question already confirmed to be about corporate tax, never to trigger the route by
    # itself.
    # 2026-11-17 (founder, set #2 s2_15/s2_18 + the wrong-topic audit): this route answers ONE thing -- the corporate income tax RATE / DSE listing / AMT statement -- and used to claim every question that names a
    # company and "kodi ya mapato" or a DSE listing: dividend withholding (8 corpus rows), return deadlines, filing, penalties, nil returns, royalty/service withholding. Those get the rate paragraph, a wrong-topic reply
    # with full engine authority (and the route was auto-send eligible). The veto is the vocabulary of the neighbouring topics; the signal (a company) is not the ask (R31's converse).
    if is_corporate_entity(text) and not _CORP_NEIGHBOUR_VETO.search(ql) and (
            asks_corporate_income_tax(ql) or is_dse_listed(text) is not None):
        return "corporate_tax"

    # Path 1c — RENT WITHHOLDING (2026-09-26). Requires BOTH a rent term and a withholding
    # term; the conjunction is the design, not a refinement. A bare rent cue diverts eval_258
    # ("Nalipa kodi ya pango ... hii inaingia kwenye hesabu ya SDL?"), an SDL question whose
    # correct answer is that rent does NOT enter the SDL base — the eval_211 harm class.
    # Swept before wiring: eval/routing/sweep_rent_wht_routing.py, 1,231 questions, 3 matches
    # (ext_43, ext_44, eval_218 — all genuinely rent-WHT), eval_258 pinned NOT to route.
    # Placed after corporate so a company asking a corporate-income-tax question that happens
    # to mention its office rent keeps the more specific route.
    if asks_rent_withholding(ql):
        return "rent_wht"

    # Path 2 — Candidate C: number + payroll context + a money 'how-much' cue.
    # Only a compute route when _natural_levy actually resolves a levy — a specific one,
    # OR 'ambiguous_multi' via a generic obligation word ('makato yote'/'michango'). A bare
    # {digit + payroll word + money-ask} with NO levy/obligation word is NOT compute-intent:
    # the digit may be incidental (e.g. '605' in 'GN 605A', a pure fact lookup) or the ask a
    # non-levy custom split ('mgao wa 15%'). Those fall through to fact/RAG rather than emitting
    # a spurious 'which levy?' clarification.
    if _has_number(ql) and any(c in ql for c in _PAYROLL_CTX) and _has_money_ask(ql):
        natural = _natural_levy(ql)
        if natural:
            return natural

    # Path 2b — NATURAL APPLICABILITY (PREREQ-1 M5 / edge_p04). Path 2 above requires a money
    # 'how-much' ask, so an APPLICABILITY question on a levy that is only named naturally
    # ("...ile tozo ya mafunzo kwa waajiri inanihusu") could never reach compute — there was
    # no applicability arm on the natural path at all, which is why cue additions alone could
    # not fix p04. Same {number + payroll context + resolved levy} evidence as path 2, with
    # the money-ask swapped for an applicability cue.
    #
    # NARROWEST FORM: a number is REQUIRED, mirroring both paths above. The number-free form
    # also diverts adv_06 ("mfanyakazi wangu ameumia je bima ya ajali inatosha au nachangia
    # WCF") to a correct-but-partial deterministic yes that ignores the insurance half of the
    # question — not worth widening for. Limited to the three levies with a deterministic
    # applicability answer; 'ambiguous_multi' is excluded, since "does SOME levy apply?" has
    # no single yes/no.
    if _has_number(ql) and any(c in ql for c in _PAYROLL_CTX) and is_applicability_question(text):
        natural = _natural_levy(ql)
        if natural in ("sdl", "nssf", "wcf"):
            return natural

    # Path 3 — MINIMUM WAGE (GN 605A). Not a levy: nothing is deducted and nothing is owed,
    # so neither path above can reach it. "Je ni halali kisheria?" asks for a VERDICT, which
    # _has_money_ask rejects (correctly — it is not a request for a shilling quantity), and no
    # levy word is present, so these questions have always fallen through to fact/RAG. That is
    # how th_16 came to be answered wrong in production.
    #
    # PLACED LAST, immediately before the fact fallthrough, so BY CONSTRUCTION this arm can
    # only capture questions that route to fact today: every levy route above wins first, and
    # the blast radius is bounded before the sweep runs rather than by it. A question naming
    # both a levy and a wage ("...TZS 800,000 — je ni halali kukata NSSF?") keeps its levy
    # route on path 1.
    #
    # Evidence required: a payroll MAGNITUDE (a real wage figure, not an incidental number),
    # a PAY cue, and either an explicit floor term or a lawfulness/violation frame. The pay
    # cue is deliberately NARROWER than _PAYROLL_CTX — the figure has to be presented as pay,
    # so "je ni halali kulipa mfanyakazi bila mkataba" (a contract question that merely
    # mentions an employee) is not diverted here.
    if (_has_money_magnitude(ql) and _has_wage_pay_cue(ql)
            and (any(c in ql for c in _MIN_WAGE_CUES)
                 or wage_question_frame(text) != "unknown")):
        return "minimum_wage"

    # Path 4 — VAT REGISTRATION / EFD THRESHOLDS. Also not a levy: registering costs nothing
    # and deducts nothing, so no path above can reach these, and they have always fallen
    # through to fact/RAG. SAFETY-3 is what that produced — the threshold recited correctly in
    # the sentence where it was misapplied.
    #
    # PLACED LAST, after minimum_wage and immediately before the fact fallthrough, for the same
    # constructional reason: every levy and wage route wins first, so the blast radius is
    # bounded before the sweep runs. A question mixing a levy with a threshold
    # ("...mauzo milioni 300, SDL yangu ni ngapi?") keeps its levy route on path 1.
    #
    # Evidence required: an OBLIGATION cue (VAT-registration or EFD vocabulary, both narrow
    # multi-word forms) AND a money magnitude, OR an already-registered statement with an EFD
    # cue (which needs no figure at all — registration alone settles it). 'mauzo' on its own is
    # NOT evidence: it appears in 178 corpus rows, nearly all of them rate, withholding and
    # definition questions that must keep their fact route.
    # EFD WINS WHEN THE ASK IS EFD. th_09/th_10 ("mauzo yangu ni TZS 15,000,000 kwa mwaka na
    # SINA USAJILI WA VAT — je nahitaji EFD?") mention VAT registration only to say they do not
    # have it; the question is the EFD one. First-version precedence gave VAT the row and
    # answered the wrong obligation. The EFD cues are all forms of "do I need the machine",
    # so their presence identifies the ask regardless of what else is named.
    # PRESUMPTIVE INCOME TAX. Placed AHEAD of the VAT/EFD block deliberately: its vocabulary
    # is named and specific ("kodi ya makadirio"), while the VAT/EFD block can be entered by a
    # question that merely mentions sales. A message asking both ("mauzo yangu ni milioni 30 —
    # nahitaji EFD, na kodi ya makadirio ni ngapi?") is a decomposition case, and if it is not
    # split the amount-ask is the one with a figure attached. Requires a money magnitude: a
    # definition question ("kodi ya makadirio ni nini?") has nothing to compute and keeps its
    # fact route.
    if (_has_money_magnitude(ql)
            and not _PRESUMPTIVE_VETO.search(ql)
            and ((any(c in ql for c in _PRESUMPTIVE_TURNOVER_CUES)
                  and (any(c in ql for c in _PRESUMPTIVE_CUES)
                       or any(c in ql for c in _BUSINESS_INCOME_TAX_CUES)))
                 or (any(c in ql for c in _PRESUMPTIVE_CUES) and _PRESUMPTIVE_NAMED_TURNOVER.search(ql)))):
        return "presumptive"

    # The NEW first-person cue does not fire on an APPROXIMATE figure ("karibu / takriban / kama milioni 200"):
    # the engine compares a figure EXACTLY against the threshold, and nothing in the VAT arm consults
    # swn.detect_approximation. "Nearly 200M" answered "Ndiyo, unatakiwa kujisajili ... yamefikia" is a
    # confident claim about a number the trader did not give. The OLD infinitive cues keep their existing
    # behaviour (measured: one old-routed row has such a cue, and it is a monthly rate that declines
    # anyway) -- this widening must not create NEW exposure, so it does not.
    vat_reg = any(c in ql for c in _VAT_REG_CUES) or (
        bool(_VAT_REG_RE.search(ql)) and not swn.detect_approximation(text))
    efd = any(c in ql for c in _EFD_CUES)
    if vat_registration_on_exempt_sales(text):          # v21 PC7: before the threshold comparison, which reads the figure only
        return "fixed_statement"
    if (vat_reg or efd) and not _THRESHOLD_ASK_VETO.search(ql) \
            and not _FOREIGN_CURRENCY.search(ql):
        own = bool(_OWN_TURNOVER_RE.search(ql))
        # EFD needs no figure when registration alone settles it; VAT always needs one.
        if (own and _has_money_magnitude(ql)) or (efd and states_vat_registered(text)):
            return "efd_requirement" if efd else "vat_registration"
    if vat_registration_on_named_goods(text):           # v21 PC7b: the engine above was not reached
        return "fixed_statement"

    # ── PATH 9 — THE STATEMENT ROUTE: a rate / method / applicability question about an
    # EXPLICITLY named levy, WITH NO FIGURE REQUIRED. (2026-10-09)
    #
    # ⛔ THE ROUTER PROPERTY THIS CLOSES, MEASURED NOT SUSPECTED. Every compute path above
    # requires `_has_number(ql)` — path 1 explicitly, paths 2 and 2b in their first conjunct.
    # So a question that asks what a rate IS, how a levy is COMPUTED, or WHETHER it applies,
    # carrying no digits, could never reach an engine. Measured against the full 2026-10-09
    # gate: **all 12 of that run's confirmed defects returned `detect_intent` = 'none'; not one
    # reached an engine**, and for two of them (`eval_086` party inversion, `eval_130` inverted
    # operation) `levy_rate_statement` already emits the correct answer. R31's fifth instance,
    # and the reframing it forced: the bottleneck is the router, not the engines. A user asking
    # what a rate is has no number to give.
    #
    # ⛔⛔ WHY THIS IS SAFE NOW AND WAS NOT BEFORE — the thing a cue list could not fix. The
    # orchestrator's rate branch was gated on an amount for a MEASURED reason: eval_111/112
    # answer correctly on the fact path and carried detail the engine did not reproduce (SDL is
    # employer-only; WCF is paid to the WCF Authority, not TRA). Diverting them would have
    # traded a richer correct answer for a thinner one. The candidate population is 8 rows and
    # it split **4 good / 4 bad** — so a blanket widening would have risked 4 correct answers to
    # fix 3. `rules_engine.rate_statement._INCIDENCE` closes that richness gap first, with each
    # clause lifted from the gold of the row that proves it necessary. ENRICH THEN ROUTE; the
    # order is the whole safety of it.
    #
    # NARROW BY CONSTRUCTION (R17 step 4), four ways:
    #   * EXPLICIT levy token only — never `_natural_levy`, never `ambiguous_multi`. "Does SOME
    #     levy apply?" has no single answer.
    #   * only the three levies with BOTH a rate statement and an applicability verdict
    #     (sdl/nssf/wcf). PAYE is banded, so "the rate" has no single value.
    #   * PLACED LAST, immediately before the fact-path fallthrough, so it can only catch what
    #     every other path has already declined. Nothing that routes today changes route.
    #   * the asks are specific predicates, not a keyword list — see `asks_levy_statement`.
    if explicit in _STATEMENT_LEVIES and asks_levy_statement(text):
        return explicit

    # ── PATH 10 — FIXED STATUTORY STATEMENTS (2026-11-16): notice, severance, overtime, annual leave, VAT time of
    # supply. Five questions whose answer is a constant that the model was handed at rank 1 and contradicted live.
    # PLACED LAST, so it can only capture what every route above has declined (nothing that routes today changes
    # route). Gated on the TOPIC *and* the ASK (R31's converse: a topic word is a signal, not a question).
    # ── PATH 9b — AN AGREED NSSF SPLIT WITH A FIGURE (2026-11-16, eval_398): "mgao wa 15% mwajiri na 5% mfanyakazi" names no levy, but employer + employee percentages of one wage ARE the NSSF split (no other levy has
    # an employee share), so it routes to the NSSF engine, which now honours the split (orchestrator). A bare split with NO figure is the statement question and is not routed here. Placed before PATH 10.
    if nssf_agreed_split(text) is not None and explicit in (None, "", "nssf") and _has_money_magnitude(ql):
        return "nssf"

    if fixed_statement_topic(text) is not None:
        return "fixed_statement"

    return "none"


# Obligation/threshold cues: the question asks WHETHER a levy applies (am I obligated /
# do I reach the threshold), not HOW MUCH. Multi-word to avoid matching bare 'kulipa' in
# deadline/mechanism facts ('deadline ya kulipa michango', 'zinalipwa TRA siku ya 7').
_APPLICABILITY_CUES = [
    "wajibu wa kulipa", "nawajibika kulipa", "nalazimika kulipa", "lazima nilipe",
    "lazima kulipa", "inatakiwa kulipwa", "nafikia kizingiti", "fikia kizingiti",
    "haitakiwi kulipa", "nachangia",
    # PREREQ-1: the everyday "does it concern me?" phrasing. Its absence meant even an
    # EXPLICIT-levy applicability question missed path 1's guard ("nina wafanyakazi 15 je
    # SDL inanihusu" routed to fact — probe ap_13), as well as blocking the natural path
    # (edge_p04). DROPPED after the 483-sweep: "nahusika na", because it substring-matches
    # "i-nahusika na" in eval_100 ("je, NSSF inahusika na mshahara wote?") — a base-SCOPE
    # question that currently passes, which nssf_applies() would answer with the wrong
    # question's answer. The three '-nihusu/-kuhusu/-tuhusu' object forms carry the
    # applicability sense unambiguously.
    "inanihusu", "inakuhusu", "inatuhusu",
]

# ROUTING-GAP-B (2026-08-22), first form. Kept as its OWN named list, appended below, so a
# blast-radius sweep can subtract exactly this set to reconstruct the before-state. An
# earlier version of the sweep inlined these into _APPLICABILITY_CUES and could not turn
# them off, so it reported a zero blast radius for this form — a false clean sweep, which is
# the one result R17 says never to trust.
_GAP_B_APPLICABILITY_CUES = [
    # The everyday yes/no form "je nalipa X" — "do I pay X" — matched NOTHING, so an
    # applicability question fell to the fact path and the model free-generated the answer.
    #
    # THIS IS NOT A NICKNAME GAP, which is why it is here rather than in _LEVY_CUES. Probe
    # nick_03 names the levy OUTRIGHT — "nimeajiri watu 5 tu je nalipa SDL" — and still routed
    # to fact, blocked in path 1 for carrying no compute-intent cue. Framing this workstream as
    # "nicknamed multi-levy decomposition" would have fixed the fan-out and left this untouched.
    # Measured: eval/results/nickname_routing_measurement.json.
    #
    # QUESTION-PARTICLE QUALIFIED, never a bare "nalipa"/"nilipe". Bare forms appear in
    # deadline and mechanism facts ("deadline ya kulipa michango"), which is the same reason
    # the cues above are all multi-word. "je " anchors it to an actual yes/no question.
    "je nalipa", "je nilipe", "je tunalipa", "je tulipe",
    "je nachangia", "je tunachangia", "je nalazimika", "je tunalazimika",
]

# ⛔ THE NEGATED MIRROR OF THE TWO LISTS ABOVE (2026-10-10). Same shape, same narrowness:
# every multi-word form keeps its qualifier, and the bare `je`-prefixed ones keep the
# interrogative, because `je silipi` cannot occur in a statement the way a bare `silipi` can.
#
# These are the SUBJECT-concord negatives. `_APPLICABILITY_CONCORD` already covers the OBJECT
# -concord ones (`hainihusu`) through `_object_concord`'s negative branch, so re-listing those
# here would be a second copy of a rule that already works — which is how a cue removed from
# one place survives in another.
#
# Its own named list for the same reason as _GAP_B: a sweep must be able to subtract it.
_NEGATED_APPLICABILITY_CUES = [
    "silazimika kulipa", "hatulazimika kulipa", "sichangii", "hatuchangii",
    "sitakiwi kulipa", "hatutakiwi kulipa", "hana wajibu wa kulipa",
    "sifikii kizingiti", "hatufikii kizingiti",
    "je silipi", "je nisilipe", "je hatulipi", "je tusilipe",
    "je sichangii", "je hatuchangii", "je silazimika", "je hatulazimika",
]
_APPLICABILITY_CUES = (_APPLICABILITY_CUES + _GAP_B_APPLICABILITY_CUES
                       + _NEGATED_APPLICABILITY_CUES)

# ROUTING-GAP-B, second form: "nilipe nini kati ya A na B" — WHICH of these do I pay.
# nat_24's shape. Not a money 'how-much' ask (no shilling quantity is requested) and not an
# applicability cue above (it presupposes SOME obligation and asks which), so it satisfied
# neither gate and fell to fact, where it produced a bare "Thibitisha na TRA" with all three
# correct facts forced into context.
#
# Requires the CHOICE frame ("kati ya" / "au"), never a bare "nilipe nini" — without the
# choice frame the question is an open-ended "what do I pay", which has no single deterministic
# answer and belongs on the fact path.
_WHICH_LEVY_ASK = re.compile(
    r"\b(?:ni|tu)(?:lipe|nalipa|talipa|takiwa\s+kulipa)\s+(?:nini|kipi|gani)\b"
    r"[^?]{0,60}?\b(?:kati\s+ya|au)\b")

# ROUTING-GAP-B, third form: "asilimia tatu na nusu ya nini" — a stated RATE whose BASE is
# being asked for. nat_05's shape, and the wrong-base trap: the question states a machine
# purchase and a headcount, and the rubric wants the answer to name gross payroll as the base
# and ask for it. `asilimia ngapi` sits in _NONMONEY_ASK so this could never be a money ask,
# and it carries no applicability cue, so it fell to fact.
#
# Narrow by construction: a percentage token, then 'ya nini' within a short window. "asilimia
# ngapi ya mshahara" cannot match (no 'nini'), and a bare 'ya nini' cannot match either.
_RATE_BASE_ASK = re.compile(r"asilimia\b[^?]{0,40}?\bya\s+nini\b")

# OBJECT CONCORD on the applicability verbs. The three literals above are the `ina-` present
# tense of THREE of the five class members on ONE verb — the signature of failure-driven
# growth, in the one list that had already applied the paradigm once. Two independent gaps:
#
#   MEMBERS.  `-m-` ("inamhusu") and `-wa-` ("inawahusu") were absent, as were the `mu`/`mw`
#             spellings of `-m-`, which are the commoner ones in this corpus.
#   HOSTS.    Only `ina-` was covered. `itanihusu` (future), `hainihusu` (negative — "does it
#             NOT concern me" is an applicability question), `zinanihusu` (cl.10 levies) and
#             the attested infinitive `kunihusu` / `kuwahusu` ("SDL inaanza KUNIHUSU") all
#             missed. Corpus-attested, not hypothetical.
#
# -ANZA is the SECOND VERB, and it is here because nat_04 says `inaNIanza` — "when does it
# START on me". The verb axis is open (see the _object_concord docstring), so this is two
# named stems and not a general mechanism; `-anza` is vowel-initial, so `-m-` surfaces as
# `-mw-` and the builder handles it rather than the author remembering to.
#
# WHY A `lini` QUESTION IS AN APPLICABILITY QUESTION. "inanianza lini" presupposes the levy
# applies and asks from when. The deterministic applicability answer ("SDL applies — you have
# 11 employees, the threshold is 10") is correct and is what the probe expects; the amount
# path, where this lands today, demands a salary that no answer to it needs.
_APPLICABILITY_CONCORD = re.compile(
    "|".join((_object_concord("husu"), _object_concord("anza", vowel_initial=True))))


# Ordinal-hire / threshold-crossing phrasing ('ninaajiri mfanyakazi wa 10 katikati ya
# mwezi') — the headcount CHANGES over the period, so a static count-vs-threshold check
# would assert a possibly-wrong verdict (eval_124: reads '9', but hiring the 10th makes SDL
# due). Never-guess (R8): decline the deterministic shortcut here and let the amount path
# clarify, rather than assert 'haihusiki' on a count that is actually crossing the threshold.
# A headcount that CHANGES during the period. 'mfanyakazi wa 10' (the ordinal hire) was the
# only surface covered until 2026-08-08; 'kufikia 10' / 'nikafikia watu 12' are the same event
# stated as a destination and appear in eval_323 / eval_329 / ex_09. Widening this MATTERS for
# safety, not only for pattern F: parse_count's singular and pay-verb surfaces make more
# questions yield a static headcount, and this veto is what stops that static count being
# treated as the whole story at the consumer (the SDL-zero branch gates on it). Narrowing a
# parser while leaving its safety net at one surface form is how a nat_07 gets made.
#
# THE SURFACE ITSELF LIVES IN swahili_numbers._CROSSING and is not duplicated here. The same
# phrase drives this veto, the per-month split (F2) and F1's SDL headcount; three copies of one
# safety predicate is precisely the dual-file divergence CLAUDE.md warns about, so there is one
# owner and every consumer delegates to it.
_COUNT_TRANSITION = swn._CROSSING

# Confirmation tag ("..., sivyo?") — the questioner states a premise and asks us to confirm
# it. There are 17 across the corpora and 16 are FALSE-premise traps whose correct lead is
# "Hapana."; only a premise that is both NEGATED and TRUE is agreed with. See
# rules_engine.results.agree_with_negated_premise for the eval_393 history.
_CONFIRMATION_TAG = re.compile(
    r"[,–—-]\s*(?:sivyo|si\s+ndivyo|siyo|sio\s+hivyo)\s*\??\s*$", re.IGNORECASE)
# Swahili negative concord in the premise clause: hai-/hawa-/ha- verb prefixes, 'si',
# 'hakuna'. Deliberately NOT matching bare 'si' inside a word (hivyo, sisi, kisicho...).
_NEGATED_PREMISE = re.compile(
    r"\bha(?:i|wa|tu|u|ki|ya|zi|li)?[a-z]*(?:takiwi|paswi|husiki|na\b|kuna\b)|"
    r"\bsi\s+lazima\b|\bsi\s+sharti\b|\bhakuna\b", re.IGNORECASE)


def confirms_negated_premise(text: str) -> bool:
    """True for a confirmation-tag question whose premise is NEGATED ('X haitakiwi ..., sivyo?').

    Agreeing with such a premise means leading 'Ndiyo', not 'Hapana' — the opposite of the
    plain frame the rules engine writes its verdict for. Gate the re-lead on this AND on the
    verdict actually confirming the premise (applicable is False); a negated premise the
    verdict CONTRADICTS must still be denied."""
    stripped = text.strip()
    if not _CONFIRMATION_TAG.search(stripped):
        return False
    premise = _CONFIRMATION_TAG.sub("", stripped)
    return bool(_NEGATED_PREMISE.search(premise))


# "Kiwango cha SDL ni (asilimia) ngapi ...?" — the RATE is what is being asked for, and it does
# not depend on the figure the question also carries. Requires 'kiwango'/'asilimia ngapi'
# phrasing; a plain "SDL yangu ni ngapi" is an AMOUNT question and must not land here.
_RATE_QUESTION = re.compile(
    r"\bkiwango\s+(?:cha|kwa)\b[^.?!]{0,60}?\bngapi\b"
    r"|\b(?:paye|sdl|nssf|wcf)\s+ni\s+asilimia\s+ngapi\b"
    # 2026-11-16 (np_28): the levy may FOLLOW the ask -- "asilimia ngapi ya mishahara yao inapaswa kwenda kwenye WCF?" -- and a headcount in the question ("Nina wafanyakazi 6, ...") does not make it an amount question.
    # No comma inside the span: "VAT ni asilimia ngapi, na je nahitaji kusajili NSSF?" asks VAT's rate, and the swept diff showed this form misattributing it to NSSF.
    r"|\basilimia\s+ngapi\b[^.?!,]{0,100}?\b(?:paye|sdl|nssf|wcf)\b", re.IGNORECASE)


def asks_rate(text: str) -> bool:
    """True when the question asks for a levy's RATE rather than an amount owed."""
    return bool(_RATE_QUESTION.search(text))


# ── THE STATEMENT ROUTE'S PREDICATES (2026-10-09) ────────────────────────────────────────
# The three levies whose statement functions answer with NO user figures: both
# `rate_statement_supports` and `supports_applicability` are True for exactly these.
_STATEMENT_LEVIES = ("sdl", "nssf", "wcf")

# A METHOD ask — "how is it worked out". eval_130 ("Mwajiri anahesabu kiasi cha SDL cha kulipa
# kwa mwezi vipi?") inverted the operation, saying DIVIDE payroll by 3.5%, while
# levy_rate_statement('sdl') already states the rate AND the base correctly.
#
# ⚠️ THE FORMS ARE LISTED, NOT ASSEMBLED FROM OPTIONAL MORPHEMES (R37). A constructed
# `(?:a|u|i)(?:na)?hesab\w*` would generate strings Swahili does not use and miss ones it does;
# the 2026-10-07 `uliyalipia`/`uliyolipia` miss came from exactly that shortcut. Each verb form
# below is one that appears in the corpora.
#
# Requires the INTERROGATIVE as well as the verb: a bare "kuhesabu" appears in ordinary prose
# ("...ili kuhesabu SDL nahitaji..."), which is a statement of need, not a method question.
_METHOD_QUESTION = re.compile(
    r"\b(?:inahesabiwa|hesabiwa|anahesabu|unahesabu|ninahesabu|tunahesabu|huhesabiwa)\b"
    r"[^?]{0,80}?\bvipi\b"
    r"|\bvipi\b[^?]{0,60}?\b(?:inahesabiwa|hesabiwa|kuhesabu)\b"
    r"|\b(?:namna|jinsi)\s+(?:ya\s+)?kuhesabu\b"
    r"|\bhesabu\s+ya\s+(?:sdl|nssf|wcf)\s+(?:inafanywa|hufanywa)\b", re.IGNORECASE)

# An OPTIONALITY ask — "is it voluntary?". eval_394 ("Je, NSSF si ya hiari kwa mwajiri
# anayestahili?") answered "Ndiyo, NSSF ni lazima kwa waajiri wenye wafanyakazi 10 au zaidi",
# bolting SDL's headcount threshold onto NSSF, which has none.
#
# ⚠️ DELIBERATELY NOT A BARE `hiari`, AND THE COUNTER-EXAMPLE IS REAL: NSSF genuinely has
# VOLUNTARY membership for the self-employed, so "Naweza kujiunga NSSF kwa hiari?" is a true
# question about opting IN, whose correct answer is not "NSSF is mandatory for employers" — that
# would be the eval_211 wrong-topic harm class. Requiring the `si/ni ya hiari` predicative frame
# keeps the opt-in question on the fact path.
#
# Kept LOCAL to this route rather than added to _APPLICABILITY_CUES: that list feeds paths 1,
# 2b and two orchestrator branches, so a cue added there changes behaviour everywhere. The
# blast radius of a new cue should be the route that needs it.
_OPTIONALITY_ASK = re.compile(r"\b(?:si|ni)\s+ya\s+hiari\b", re.IGNORECASE)


def asks_levy_method(text: str) -> bool:
    """True when the question asks HOW a levy is computed, rather than for an amount."""
    return bool(_METHOD_QUESTION.search(text))


# A THRESHOLD ask — "what headcount triggers this levy", as opposed to "does it apply to ME".
# ⛔ FOUND END-TO-END, NOT BY THE ROUTE CHECK, and it is the distinction that decides whether
# the answer is a STATEMENT or a CLARIFICATION. With the statement route open but this
# predicate missing, eval_233 ("Ni idadi gani ya waajiriwa...") and ngapi_08 ("nina wafanyakazi
# wangapi wanaohitajika ili SDL inianze kunihusu") reached the SDL applicability branch, which
# needs a headcount, and so came back asking the user for THEIR count — on a question asking
# what the threshold IS. The clarification even contained the answer ("kizingiti ni wafanyakazi
# 10") while framing it as a question. Strictly worse than the fact path, which answered
# eval_233 correctly.
#
# The complement matters as much: "Nina wafanyakazi wachache tu, SDL itanihusu?" carries NO
# quantified count and names none of these tokens, so it still clarifies — which is correct,
# because there the user really is asking about their own unstated headcount.
_THRESHOLD_ASK = re.compile(
    '\\bwangapi\\b|\\bidadi\\s+gani\\b|\\bkizingiti\\b|\\bwanaohitajika\\b',
    re.IGNORECASE)


# The COUNT ask: "how many employees". NOT the bare token "kizingiti" (a question ABOUT the threshold -- what counts toward it, whether it is the same for WCF -- is not a request for its value), and NOT a question
# carrying a digit (a premise check or the user's own headcount: the orchestrator keeps those on the applicability path).
_SDL_THRESHOLD_COUNT_ASK = re.compile(r"(?:wafanyakazi|waajiriwa|mfanyakazi|waajiri)\s+wangapi|(?<![a-z])wangapi(?![a-z])|idadi\s+gani", re.IGNORECASE)


def asks_levy_threshold(text: str) -> bool:
    """True when the question asks what a levy's threshold IS, not whether it applies to me."""
    return bool(_THRESHOLD_ASK.search(text))


def asks_levy_optionality(text: str) -> bool:
    """True when the question asks whether a levy is voluntary ("si ya hiari").

    Exposed because the ORCHESTRATOR needs it too: `is_applicability_question` is False for
    eval_394, so with only the route widened the question reached the amount path and asked for
    a payroll figure — the Finding-1 harm the applicability branch exists to prevent, arriving
    through a new door.
    """
    return bool(_OPTIONALITY_ASK.search(text))


# ⛔ THE POLARITY OF THE PREMISE, WHICH `asks_levy_optionality` DELIBERATELY DOES NOT CARRY.
# `_OPTIONALITY_ASK` matches BOTH `si ya hiari` and `ni ya hiari` — correctly, because both are
# optionality questions and both belong on this route. But they state OPPOSITE premises, and
# the verdict is the same in each case, so the same verdict must AGREE with one and DENY the
# other:
#
#   "Je, NSSF SI ya hiari?"  premise: not voluntary. TRUE  -> agree  ("Ndiyo, ni kweli —")
#   "Je, NSSF NI ya hiari?"  premise: voluntary.     FALSE -> deny   ("Hapana.")
#
# Until 2026-10-10 the engine led "Ndiyo." for both, so the second asserted that NSSF IS
# VOLUNTARY. One predicate for the route and one for the polarity, because conflating them is
# what produced a wrong answer that no route check could see.
_OPTIONALITY_NEGATED = re.compile(r"\bsi\s+ya\s+hiari\b", re.IGNORECASE)


def negates_optionality(text: str) -> bool:
    """True when the question's premise is that the levy is NOT voluntary ("si ya hiari").

    False for the positive frame ("ni ya hiari"), whose premise the same verdict contradicts.
    Callers must pair this with `asks_levy_optionality`; on its own it says nothing about
    whether an optionality question was asked at all.
    """
    return bool(_OPTIONALITY_NEGATED.search(text))


# ── THE FOUR VETOES, EVERY ONE FROM A MEASURED DIVERSION IN THE FULL-CORPUS SWEEP ────────
# The first draft of this route swept 23 diversions beyond the 8 it was built for. Most were
# genuine improvements, and FOUR were defects. Each veto below exists for a named row; none was
# added on suspicion. This is R17 step 1 doing the work a probe set could not: the probes I
# authored all passed.

# V1 — DEADLINE. `_APPLICABILITY_CUES` contains "inatakiwa kulipwa", which matches
# "SDL inatakiwa kulipwa TAREHE NGAPI kila mwezi?" — a question about WHICH DATE. The statement
# route would have answered "SDL applies to employers with 10+ staff", i.e. the eval_211
# wrong-topic harm class: full deterministic authority, aimed at a question nobody asked. No
# statement function holds a deadline.
_DEADLINE_ASK = re.compile(
    r"\btarehe\s+(?:ngapi|gani|ya\s+mwisho)\b|\blini\b|\bmuda\s+gani\b"
    r"|\bndani\s+ya\s+(?:siku|wiki|mwezi|miezi)\b|\bsiku\s+ngapi\b", re.IGNORECASE)

# V2 — ONE LEVY ONLY. `edge_b04` names four obligations at once ("hizi za nssf wcf sdl osha zote
# zinanihusu au zipi tu") and its expected behaviour is a TRIAGE across all of them.
# `_explicit_levy` returns only the FIRST, so the route answered a quarter of the question —
# the same defect `all_explicit_levies` exists to prevent on the compute path (eval_318 dropped
# NSSF). A multi-levy question is a decomposition case, not a statement case.

# V3 — SUFFICIENCY / ALTERNATIVE FRAME. `adv_06` ("...je bima ya ajali inatosha au nachangia
# WCF") asks whether private insurance SUBSTITUTES for WCF. Path 2b's own note already recorded
# this exact diversion as rejected: "the number-free form also diverts adv_06 to a
# correct-but-partial deterministic yes that ignores the insurance half of the question — not
# worth widening for." My first draft reintroduced precisely what that note declined. The
# recorded decision governs.
_SUFFICIENCY_FRAME = re.compile(r"\binatosha\b|\bbadala\s+ya\b|\bni\s+sawa\s+na\b",
                                re.IGNORECASE)

# V4 — THE APPLICABILITY LIMB IS ABOUT THE ASKER'S OWN OBLIGATION. The engine's verdict answers
# "does this levy apply to an employer like me", not "is this particular PERSON an employee".
# Two swept rows asked the latter: "Mkurugenzi analipwa mshahara — WCF inamhusu?" and
# "Mkurugenzi anayejilipa mshahara anachangia NSSF?" — whether a DIRECTOR counts is a question
# the flat no-threshold rule does not address, and answering "yes, from the first employee"
# papers over it.
#
# ⚠️ AND THE SECOND OF THOSE IS A SUBSTRING COLLISION IN THE EXISTING CUE LIST, found here and
# worth recording: `_APPLICABILITY_CUES` holds "nachangia", which matches inside "aNACHANGIA".
# Word-bounding it below is what excludes the third-person form while keeping adv_06's genuine
# first-person "nachangia" — R17's standing finding that every widening collides with something.
# V5 — A SECOND OBLIGATION DOMAIN. "Kiwango cha mchango wa NSSF na mara ngapi OSHA hukagua
# vikao?" asks two unrelated things. V2 does not catch it because OSHA is not a LEVY, so
# `all_explicit_levies` returns just [nssf] — and `Orchestrator.decompose` does NOT split this
# question (measured, not assumed: it returns the sentence whole). So the route would answer the
# NSSF half with full deterministic authority and silently drop the OSHA half, which is
# edge_b04's harm in a shape V2 cannot see.
#
# ⚠️ A LOWER BOUND AND SAID SO (R21). This list is the domains that actually appear beside a
# levy in these corpora; a stranger could name one that is not here. The conservative direction
# is the fact path, which is where a vetoed question goes.
_OTHER_DOMAIN = re.compile(r"\bosha\b|\bbrela\b|\bnest\b|\btaneps\b|\buhamiaji\b"
                           r"|\bvat\b|\befd\b|\bleseni\b", re.IGNORECASE)

_OWN_OBLIGATION_AFFIRMATIVE = (
    r"\bina(?:ni|ku|tu)husu\b|\bitani(?:husu)?\b|\bitakuhusu\b|\bzina(?:ni|ku|tu)husu\b"
    r"|\bnalipa\b|\bnilipe\b|\bnawajibika\b|\bnalazimika\b|\bnachangia\b"
    r"|\bkuwa\s+na\s+wajibu\b|\bkuwahusu\b|\bwangapi\b|\bsi\s+ya\s+hiari\b"
    r"|\bnafikia\s+kizingiti\b|\bfikia\s+kizingiti\b|\blazima\s+nilipe\b")

# ⛔⛔ THE NEGATED HALF, AND ITS ABSENCE WAS A CLASS DEFECT WITH A VISIBLE SYMPTOM SITTING IN
# THE LIST ABOVE. Every alternative up there is AFFIRMATIVE except one — `si ya hiari`, added
# on 2026-10-10 for eval_394, one row, by hand. That lone negative is the tell: the list was
# being extended a row at a time along an axis nobody had named.
#
# Measured the next day (eval/controls/mirror_premise_sweep_2026_10_10.py): of 65 corpus
# questions whose polarity mirror was generated, **27 LOST THE DETERMINISTIC ENGINE
# ENTIRELY** when the premise was negated — 23 of them `detect_intent` going X -> none. The
# user who asks "nimeajiri watumishi 25 je SILIPI SDL?" gets a free-generated model answer
# where the one who asks "je NALIPA SDL?" gets the engine. Same question, opposite phrasing,
# and only one of them is answered deterministically.
#
# ⚠️ KEPT AS ITS OWN NAMED ALTERNATION so a blast-radius sweep can subtract exactly this set,
# per the precedent this file already sets for `_GAP_B_APPLICABILITY_CUES`: an earlier sweep
# inlined that set, could not turn it off, and therefore reported a zero blast radius — a
# false clean sweep, which is the one result R17 says never to trust.
#
# ⚠️ AND THE FORMS ARE LISTED, NOT BUILT (R37). `_object_concord` DOES already generate the
# negative OBJECT-concord forms, which is why `hainihusu` was matching `_APPLICABILITY_CONCORD`
# all along — the gap is the SUBJECT-concord negatives (`si-lipi`, `si-lazimika`,
# `hatu-lipi`), a different morphology that generator does not and should not cover.
_OWN_OBLIGATION_NEGATED = (
    r"\bha(?:i|zi)(?:ni|ku|tu)husu\b"
    r"|\bsilipi\b|\bnisilipe\b|\bsiwajibiki\b|\bsilazimika\b|\bsichangii\b"
    r"|\bhatulipi\b|\btusilipe\b|\bhatuwajibiki\b|\bhatulazimika\b|\bhatuchangii\b"
    r"|\bkutokuwa\s+na\s+wajibu\b|\bsifikii\s+kizingiti\b|\bhatufikii\s+kizingiti\b"
    r"|\bsi\s+lazima\s+nilipe\b")

_OWN_OBLIGATION = re.compile(
    _OWN_OBLIGATION_AFFIRMATIVE + "|" + _OWN_OBLIGATION_NEGATED, re.IGNORECASE)


# 2026-12-01 (founder, live demo): the first-person applicability asks that carry no "je" and no own-obligation verb of the older list: "Natakiwa kulipa SDL?", "Nina wajibu wa kulipa SDL?", "tunalipa SDL?". These are NOT added to
# _OWN_OBLIGATION (shared by every levy statement): the probes found that widening it diverted "Natakiwa kulipa SDL ngapi?" (a how-much ask), "Natakiwa kulipa SDL, na nikichelewa nitatozwa nini?" (a second question whose half
# would be dropped) and "... kwa wafanyakazi wa nyumbani?" (an unsettled nuance the fact path carries). So they count ONLY as a SHORT, SINGLE, FIGURE-FREE ask: at most 6 words, no comma/semicolon/digit, no how-much / when word.
# WORD-BOUNDED: "natakiwa kulipa" sits inside the third-person "a-natakiwa kulipa".
_OWN_FIRST_PERSON_BARE = re.compile(
    r"(?<![a-z])(?:natakiwa|tunatakiwa)\s+(?:kulipa|kuchangia)(?![a-z])|(?<![a-z])(?:nina|tuna)\s+wajibu\b|(?<![a-z])(?:tunalipa|tunachangia)(?![a-z])")
_HOW_MUCH_OR_WHEN = re.compile(r"\b(?:ngapi|kiasi|gani|lini|kiwango|asilimia|tarehe|siku)\b")


def _is_short_single_ask(ql: str) -> bool:
    return (len(ql.split()) <= 6 and not re.search(r"[,;\d]", ql) and ql.count("?") <= 1 and not _HOW_MUCH_OR_WHEN.search(ql))


def asks_levy_statement(text: str) -> bool:
    """True when a levy question is answerable by a STATEMENT — rate, method, or applicability
    — i.e. by a constant the engine already holds, with no figure from the user.

    The money-ask veto inside `asks_applicability` still governs: a question that does ask for a
    shilling quantity is not a statement question and keeps the amount path.
    """
    ql = text.lower()
    if _has_money_ask(ql):
        return False
    if _DEADLINE_ASK.search(ql):                       # V1
        return False
    if len(all_explicit_levies(text)) != 1:            # V2
        return False
    if _SUFFICIENCY_FRAME.search(ql):                  # V3
        return False
    if _OTHER_DOMAIN.search(ql):                       # V5
        return False
    if asks_rate(text) or asks_levy_method(text):
        return True
    if _OPTIONALITY_ASK.search(text):
        return True
    # V4 — applicability only where the asker is asking about their own obligation
    return bool(is_applicability_question(text)
                and (_OWN_OBLIGATION.search(ql) or (_OWN_FIRST_PERSON_BARE.search(ql) and _is_short_single_ask(ql))))


# 2026-11-22 (preliminary Gate 2 control #24): the everyday first-person "am I REQUIRED to pay" form. "lazima kulipa" and "wajibu wa kulipa" were cues; "natakiwa kulipa" was not, so
# "Wafanyakazi wangu ni 12, je, natakiwa kulipa SDL?" routed to NONE (fact path) and the model denied SDL for 12 employees with the threshold at rank 1. It is a WORD-BOUNDED regex, not a list entry: the substring
# "natakiwa kuchangia" sits inside the THIRD-person "a-natakiwa kuchangia" and "i-natakiwa kulipa", and the first draft of this change diverted "Kama mfanyakazi anafikisha miaka 60, je bado anatakiwa kuchangia NSSF?"
# (a retirement-age question) to the NSSF applicability engine. Money asks still win (asks_applicability's veto).
_APPLICABILITY_FIRST_PERSON = re.compile(r"(?<![a-z])(?:natakiwa|tunatakiwa)\s+(?:kulipa|kuchangia)(?![a-z])")


# 2026-12-01 (founder, live demo): "nalipa SDL?" -- the first-person "do I pay X" with NO "je" -- matched no applicability cue (the cues in _GAP_B are all "je"-anchored because a bare "nalipa" appears in deadline and
# mechanism facts). The form here is anchored the other way round: the verb, then a NAMED levy, then the question mark ending the message. "nalipa SDL kila mwezi" (a statement) and "nalipa SDL lini?" (a deadline
# ask, vetoed again by V1) do not match.
_APPLICABILITY_BARE_PAY = re.compile(r"(?<![a-z])(?:nalipa|tunalipa|nachangia|tunachangia)\s+(?:sdl|nssf|wcf)\s*\?\s*$")


def asks_applicability(text: str) -> bool:
    """True when the question asks WHETHER the obligation applies (yes/no) rather than HOW
    MUCH — an obligation/threshold cue with no money 'how-much' ask.

    This is is_applicability_question WITHOUT the mid-transition veto, so the transition
    branch (see count_transition_ordinal) can tell "an applicability question whose count is
    crossing" apart from "not an applicability question at all". Splitting the predicate does
    not weaken the veto: is_applicability_question still applies it, and the transition branch
    answers only at/above the threshold."""
    ql = text.lower()
    if _has_money_ask(ql):
        return False
    return (any(cue in ql for cue in _APPLICABILITY_CUES)
            or bool(_APPLICABILITY_FIRST_PERSON.search(ql))
            or bool(_APPLICABILITY_BARE_PAY.search(ql))
            or bool(_APPLICABILITY_CONCORD.search(ql))
            # ROUTING-GAP-B: the which-of-these and rate-base forms. Both sit behind the
            # money-ask veto above, exactly like every other cue here, so a question that
            # does ask for a shilling quantity keeps the amount path.
            or bool(_WHICH_LEVY_ASK.search(ql))
            or bool(_RATE_BASE_ASK.search(ql)))


def count_transition_ordinal(text: str):
    """The ordinal in a threshold-crossing hire phrase ('...mfanyakazi wa 10...'), else None.

    PREREQ-1 M4. _COUNT_TRANSITION already detected this shape in order to VETO the static
    headcount shortcut (eval_124: reads '9', but hiring the 10th makes SDL due). The veto was
    right and stays; what was missing is the ordinal itself, without which the question fell
    through to the amount path and demanded a salary its yes/no never needed. Callers must
    still gate on ordinal >= the levy threshold — below it, the crossing settles nothing and
    the never-guess refusal stands (probe ap_15)."""
    return swn.crossing_headcount(text)


def is_applicability_question(text: str) -> bool:
    """True when a levy question asks WHETHER the obligation applies (yes/no) AND a static
    headcount/flat-rule check can answer it — an obligation/threshold cue is present, there
    is NO money 'how-much' ask, and the count is not mid-transition (Finding 1). The
    orchestrator gates the levy type (sdl/nssf/wcf) separately; PAYE applicability needs a
    salary, so it stays on the amount path. Pure string logic."""
    if _COUNT_TRANSITION.search(text.lower()):
        return False
    return asks_applicability(text)


# NSSF party framing (D-NSSF-1): an NSSF amount question can ask for the EMPLOYEE's 10%
# share, the EMPLOYER's 10% share, or the 20% TOTAL. The rules engine used to always return
# the total, doubling the answer for single-party questions. This picks the party so
# compute_nssf returns the right headline. Pure string logic; default 'total' preserves the
# prior behaviour for anything unmatched.
#
# TOTAL cues are DELIBERATELY PRECISE — never bare 'jumla', because "mshahara wa jumla" /
# "jumla ya mshahara" means GROSS SALARY (not total contribution) and appears in employer
# questions (eval_090: "mshahara wa jumla ... mwajiri anachangia ... sehemu yake"). A bare
# 'jumla' rule misroutes that to total. Employer cues WIN over an incidental 'mfanyakazi'
# (the salary owner is named even in an employer-share question).
_NSSF_TOTAL_CUES = [
    "jumla ya mchango", "jumla ya michango", "michango yote", "yote miwili",
    "mwajiri pamoja na mfanyakazi", "mwajiri na mfanyakazi", "kiwango cha jumla",
    "jumla ya nssf", "nssf ya jumla", "umegawanywa",
]
_NSSF_EMPLOYER_CUES = [
    "sehemu ya mwajiri", "mwajiri anachangia", "upande wa mwajiri", "mchango wa mwajiri",
    # PREREQ-2: the FIRST-PERSON employer phrasing ("mimi KAMA MWAJIRI NACHANGIA kiasi gani")
    # matched none of the third-person cues above, so nat_07 fell to the 'total' default and
    # would answer 20% (TZS 160,000) where the employer share is 10% (TZS 80,000). Latent
    # until now — the question used to clarify; the Tier-1 'kama' fix makes it computable, so
    # the D-NSSF-1 party gap underneath became reachable and had to be closed with it.
    # Sweep over 500: matches nat_07 only (edge_p03 already resolves 'employee' on an
    # earlier cue and is unchanged).
    "kama mwajiri nachangia", "mwajiri nachangia",
]
_NSSF_EMPLOYEE_CUES = [
    "ya mfanyakazi", "wa mfanyakazi", "anayokatwa", "kinakatwa mshahara",
    "wake wa nssf", "nssf yake", "mchango wake",
]

# OBJECT CONCORD — item C, the wrong number this closes.
#
# Every literal above is THIRD PERSON. The list had SEVEN members and ZERO first-person ones,
# so nat_08 — "wanaNIkata kiasi gani kwenye mshahara WANGU" — matched nothing, fell to the
# `total` default and was answered TZS 130,000 where the employee share is TZS 65,000. It has
# been live and wrong since the party resolver shipped.
#
# THIS IS WHY IT SURVIVED THE 2026-08-15 CONCORD CLOSURE, and the reason generalises:
# `test_every_cue_with_a_person_form_has_its_concord_counterpart` derives a counterpart FROM
# AN EXISTING MEMBER. A list at 0% has nothing to derive from, so a generative completeness
# test closes PARTIAL coverage and is structurally blind to ABSENT coverage. Every list that
# closure fixed was one somebody had already half-populated. The census test added in
# tests/test_concord_closure.py is the fix for that, and it matters more than these cues.
#
# TWO PARADIGMS, ONE MEANING — "money taken out of somebody's pay".
#   ACTIVE, object infix:   wana-NI-kata / ana-M-kata / wana-TU-kata / ...
#   PASSIVE, subject prefix: ni-na-KATWA / tu-na-KATWA / a-na-KATWA / u-na-KATWA
# The passive family is the same absence seen from the other side: `anayokatwa` was present
# (3sg relative) and not one of the person-marked forms was.
#
# THE SEMANTIC WARRANT, which is what makes this safe rather than merely grammatical:
# under the NSSF Act the employee's 10% is DEDUCTED FROM THE WAGE and the employer's 10% is
# PAID BY THE EMPLOYER — it is not a deduction at all. So "how much is deducted from <a
# person>'s pay" is ALWAYS the employee share, whoever is asking. That is why a `-wa-`/`-m-`
# form (an EMPLOYER asking about their staff) still resolves to 'employee' and is not a bug.
#
# PRECEDENCE PROTECTS THE TOTAL. nssf_party tests TOTAL first and EMPLOYER second, so a
# "jumla ya michango" or "mwajiri anachangia" question never reaches this branch.
_NSSF_EMPLOYEE_CONCORD = re.compile(
    _object_concord("kat")                                  # active + object infix
    + r"|\b(?:ni|tu|u|a|wa|m|i|ki|zi)(?:na|me|li|ta|ki)katwa"   # passive + personal subject
    + r"|\bnakatwa|\btunakatwa")                            # colloquial 1sg present, and 1pl


# 2026-11-22: a cue is matched as a WORD, never a substring. "wa mfanyakazi" sits INSIDE "kwa mfanyakazi" ("kwa mfanyakazi mmoja ..."), so the preposition "kwa" fired the EMPLOYEE cue on a question that asks the
# EMPLOYER's share. R39's direction: this failure is silent (the figure, 10%, is the same for both parties).
def _has_word_cue(ql: str, cue: str) -> bool:
    return re.search(r"(?<![a-z])" + re.escape(cue), ql) is not None


_NSSF_EMPLOYER_VERB = re.compile(r"(?<![a-z])mwajiri\s+(?:(?!mfanyakazi)\w+\s+){0,2}?(?:kuchangia|achangie|anachangia|anatakiwa\s+kuchangia|anapaswa\s+kuchangia|atachangia)(?![a-z])")
_NSSF_EMPLOYEE_VERB = re.compile(r"(?<![a-z])mfanyakazi\s+(?:(?!mwajiri)\w+\s+){0,2}?(?:kuchangia|achangie|anachangia|anatakiwa\s+kuchangia|anapaswa\s+kuchangia|atachangia)(?![a-z])")


def nssf_party(text: str) -> str:
    """Which NSSF figure the question asks for: 'employee' | 'employer' | 'total'.

    Precedence: an explicit TOTAL cue wins first (a 'jumla ya mchango' / 'mwajiri na
    mfanyakazi' question wants the 20% total even though it names both parties); then an
    EMPLOYER cue (wins over the incidental 'mfanyakazi' that names the salary owner); then an
    EMPLOYEE cue. Default 'total' — byte-identical to the engine's prior single-behaviour, so
    an unmatched question is unchanged. Pure string logic, no model call."""
    ql = text.lower()
    if any(cue in ql for cue in _NSSF_TOTAL_CUES):
        return "total"
    # 2026-11-22: an EXPLICIT "mwajiri ... kuchangia" is the employer's share ("kwa mfanyakazi mmoja mwajiri anatakiwa kuchangia asilimia ngapi", preliminary Gate 2 control #22). It wins over an incidental
    # employee word, UNLESS the employee is also named as a contributor ("mwajiri anachangia ... na mfanyakazi anachangia"): then both are asked and the total stands.
    if _NSSF_EMPLOYER_VERB.search(ql):
        return "total" if _NSSF_EMPLOYEE_VERB.search(ql) else "employer"
    if any(cue in ql for cue in _NSSF_EMPLOYER_CUES):
        return "employer"
    if any(_has_word_cue(ql, cue) for cue in _NSSF_EMPLOYEE_CUES) or _NSSF_EMPLOYEE_CONCORD.search(ql):
        return "employee"
    return "total"


# ── 2026-11-16: THE AGREED NSSF SPLIT HAD AN ENGINE PARAMETER AND NO EXTRACTOR (R31, found by probing the NSSF engine for eval_398) ─────────────────────────────────────────────────────────────────────
# `compute_nssf(employer_rate=, employee_rate=)` has always accepted a 15/5 or 20/0 split ("other valid splits keep the 20% total"), and nothing in routing or the orchestrator ever extracted one: "Mshahara ni TZS
# 700,000, NSSF -- mwajiri 15% na mfanyakazi 5%, kila upande ni ngapi?" was answered by the ENGINE, with no model word, as "mwajiri TZS 70,000 + mfanyakazi TZS 70,000" -- the default 10/10 stated over a split the user
# had just supplied. On an auto-send-eligible route. The branch was correct and unreachable from anything a person types.
#
# NARROW BY CONSTRUCTION (R17): BOTH parties' percentages must be named, each next to its role word (the figure may sit before or after it). One party alone ("mwajiri analipa asilimia 10 ya mshahara") is NOT a split.
# Returns None (no split stated), a (employer, employee) pair of Decimal fractions when the two sum to 20% (the statutory total never changes), or "invalid" when both are stated and do not sum to 20% -- the caller
# declines to compute rather than guess which number the user meant.
_SPLIT_NUM = r"(\d{1,2}(?:[.,]\d+)?)"
_SPLIT_AFTER = r"{role}\s*(?:analipa|atalipa|alipe|ni|ana|wa)?\s*(?:asilimia\s*)?" + _SPLIT_NUM + r"\s*(?:%|asilimia)?"
_SPLIT_BEFORE = r"(?:asilimia\s*)?" + _SPLIT_NUM + r"\s*(?:%|asilimia)?\s*(?:ya\s+|kwa\s+|upande\s+wa\s+)*{role}"


def _split_party(ql: str, role: str):
    from decimal import Decimal
    for pat in (_SPLIT_BEFORE, _SPLIT_AFTER):
        m = re.search(pat.replace("{role}", role), ql)
        if m:
            return Decimal(m.group(1).replace(",", ".")) / Decimal(100)
    return None


def nssf_agreed_split(text: str):
    from decimal import Decimal
    ql = text.lower()
    if "mwajiri" not in ql or "mfanyakazi" not in ql:
        return None
    emp, ee = _split_party(ql, "mwajiri"), _split_party(ql, "mfanyakazi")
    if emp is None or ee is None:
        return None
    return (emp, ee) if emp + ee == Decimal("0.20") else "invalid"


# ══ THE EXTRACTOR THAT MAKES THE PARTY RENDERER A CAPABILITY RATHER THAN AN INTENTION ════
# ⛔ R31, FIFTH INSTANCE, CAUGHT BEFORE DEPLOY INSTEAD OF AFTER. `levy_party_share_statement`
# was written last night with a docstring naming an extractor called `asks_levy_party` that
# existed in no file — an engine function, a support predicate, no extractor and no call site.
# That is precisely the corporate `sector=` shape: a branch that is unit-testable by passing
# the keyword in by hand, and unreachable from anything a person would type.
#
# ⛔⛔ AND IT IS DELIBERATELY NOT A NEW CUE LIST. `nssf_party` has resolved this signal since
# 2026-08-15 and already gets eval_086 ("upande wa mwajiri" -> employer) and eval_087 ("wa
# mfanyakazi" -> employee) right. A second list would be R39's two-rules defect by
# construction: a cue removed from one and surviving in the other, with the first-person and
# object-concord work (nat_07, nat_08) silently absent from the copy. So this REUSES it and
# does exactly two things of its own:
#
#   1. maps 'total' -> None, because "total" is the ABSENCE of a party ask. nssf_party defaults
#      to 'total' on no match, which was right for picking an amount headline and would be
#      wrong here: it would make every levy rate question a party question.
#   2. extends it to SDL and WCF, where the cue list is NSSF-worded but the party vocabulary
#      ('upande wa mwajiri', 'sehemu ya mfanyakazi') is levy-independent. The NSSF-specific
#      members ('nssf yake', 'wake wa nssf') simply cannot match an SDL question, so reuse
#      costs nothing and the three levies stay on one list.
#
# ⚠️ THE NARROWNESS IS LOAD-BEARING AND IT IS NOT MINE — it is inherited. The employee cues are
# 'ya mfanyakazi' / 'wa mfanyakazi', SINGULAR, so "jumla ya mishahara ya WAFANYAKAZI wote"
# (eval_111, eval_112, fp_01b, fp_02b — the aggregate BASE, not a party) does not match. A bare
# 'mfanyakazi' cue would have diverted every one of those onto the party renderer and answered
# a base question with a share. Swept, not assumed: see
# eval/routing/sweep_levy_party_2026_10_10.py.
def levy_party(text: str, computation_type: str) -> str:
    """Which party's share a levy question asks for: 'employer' | 'employee' | None.

    None means no party was named, which is the common case and must stay the common case —
    an unmatched question keeps whatever renderer it had.
    """
    if computation_type not in ("nssf", "sdl", "wcf"):
        return None
    party = nssf_party(text)
    return None if party == "total" else party


# D-PAYE-1. Non-resident employees pay a flat 15% final withholding, NOT the resident
# progressive bands. The engine (compute_paye) already expresses this via resident=False;
# it was never told, so every PAYE compute got resident bands (eval_367: a non-resident on
# TZS 5,000,000 was billed 1,328,000 progressive instead of the flat 750,000).
# NON-RESIDENT cues are negated-residency phrases; each CONTAINS 'mkazi', so a bare 'mkazi'
# resident test would misfire — the resident-affirmation cue is the precise 'ni mkazi'.
_PAYE_NONRESIDENT_CUES = [
    "asiye mkazi", "si mkazi", "sio mkazi", "wasio wakazi", "asiyekuwa mkazi",
    "non-resident", "nonresident",
]
# A DISTINCT resident is also named -> a two-person, mixed-residency question that a single
# scalar flag cannot express (eval_326: "ni mkazi ... na mwenzake si mkazi"). Guard: do NOT
# flip; leave the default resident path and defer to the multi-part decompose/merge item.
# Cues are the PRECISE 'ni mkazi' — a greedy 'mkazi analipwa' would match inside the
# non-resident 'asiye mkazi analipwa' and wrongly guard eval_367 back to resident.
_PAYE_RESIDENT_CUES = ["ni mkazi", "ni wakazi"]

# ===========================================================================
# SAFETY-2 / D-RESIDENCY-1 (2026-08-15) — WHY THIS IS A CLARIFICATION AND NOT A CUE.
# ===========================================================================
# The tracked entry (2026-08-06) proposed extending _PAYE_NONRESIDENT_CUES with permit and
# foreignness phrasings — "hana residence permit", "mfanyakazi wa kigeni", "amekuja kutoka",
# "yuko kwa muda". Measurement disqualified that plan on three independent grounds.
#
# 1. CITIZENSHIP IS NOT RESIDENCY, and the proposed cues confuse them. Tanzanian tax
#    residency is decided by PRESENCE (a permanent home plus presence in the year, or 183
#    days, or an average 122 days over three years), never by nationality. A Kenyan who has
#    lived in Dar for five years is a RESIDENT and pays progressive bands; a Tanzanian
#    citizen living abroad may be non-resident. So `si raia wa tanzania`, `mfanyakazi wa
#    kigeni`, `mgeni` and `expatriate` are not evidence of non-residency at all — they are a
#    category error, and shipping them would create wrong numbers with the engine's authority
#    behind them, which is exactly the defect being fixed.
#
# 2. WE DO NOT OWN THE TEST. scripts/locked_facts.json carries the non-resident RATE
#    (`paye_nonresident_flat_rate`, 15% final withholding) and no definition of who is a
#    non-resident. There are ZERO corpus occurrences of the 183-day test. A cue list cannot
#    encode a rule the corpus has never verified, and R2/R4 discipline says do not invent one.
#
# 3. THE CORPUS SAYS THE TRADE IS BAD. 144 corpus rows route to `paye`; 8 mention
#    foreignness. Three already resolve correctly through the explicit `asiye mkazi` cue, one
#    is the deferred mixed-residency case, one is the nat_16 defect — and THREE would be
#    BROKEN by the proposed cues:
#      * "Mfanyakazi mgeni anapata mshahara wa USD 5,000" — foreign, residency never stated
#      * "...analipwa laki sita kwa mwezi, PAYE ni ngapi, na kama MGENI angependa..." — the
#        foreigner is a hypothetical aside, not the taxpayer
#      * "Mshahara ... unapoingia kwenye KIBALI kikubwa cha PAYE" — here `kibali` means
#        BRACKET, not permit. A bare `kibali` cue reads a tax band as an immigration document.
#    A fix that breaks three correct answers to fix one wrong one is not a fix.
#
# AND THE COST IS ASYMMETRIC IN THE DIRECTION THAT MATTERS. A false NON-resident detection
# applies flat 15% to a resident, and at the salaries our users actually have that is far
# worse than the bug it would fix:
#      TZS   300,000   resident 2,400   -> flat 45,000   = 18.75x OVERCHARGE
#      TZS 4,000,000   resident 1,028,000 -> flat 600,000 = the tracked defect (0.58x)
# The bug overcharges one high earner. The proposed fix would overcharge many low ones.
#
# SO THIS DETECTS ONLY *AMBIGUITY*, AND DECLINES. It fires on residency-ADJACENT permit
# language — never on nationality, never on bare `kibali` — and routes to a clarification
# instead of computing either figure. That is honest for nat_16 specifically: "hana residence
# permit YA KUDUMU" says the engineer lacks PERMANENT residency and says nothing about days
# present, so it does not establish non-residency either. TZS 600,000 would also be a guess.
# Asking is the only answer the facts support.
_PAYE_RESIDENCY_UNCLEAR_CUES = [
    "hana residence permit", "hana kibali cha ukaazi", "hana kibali cha ukazi",
    "hana kibali cha kuishi", "hana kibali cha makazi", "hana ukaazi", "hana ukazi",
    "hana makazi ya kudumu", "si mkazi wa kudumu", "siyo mkazi wa kudumu",
    "sio mkazi wa kudumu", "hana ukaazi wa kudumu", "no residence permit",
]


def _strip_unclear_spans(ql: str) -> str:
    """Blank out the residency-AMBIGUOUS phrases before any explicit cue is tested.

    ⚠️ THIS EXISTS BECAUSE `si mkazi wa kudumu` CONTAINS `si mkazi`, AND THEY ARE DIFFERENT
    CLAIMS. "Not a PERMANENT resident" is an immigration status; "not a resident" is a tax
    determination. Substring matching collapses the narrow claim into the broad one, so
    before this the engine read a permanent-permit statement as a settled non-residency
    finding and applied flat 15% — a wrong number with the engine's authority on it, from
    the same family as the defect this whole item is about, and pre-existing.

    Third instance today of the same hazard (`naagiza bidhaa` inside `tunaagiza bidhaa`;
    `nauza` inside `tunauza`). Substring matching over a hand-written cue list is convenient
    exactly until two phrases in the language nest, and then it is silent."""
    for c in _PAYE_RESIDENCY_UNCLEAR_CUES:
        ql = ql.replace(c, " ")
    return ql


_FP_PAYE_WORD = re.compile(r"(?<![a-z])paye(?![a-z])")
_FP_FOREIGN = re.compile(r"mgeni|wageni|kigeni|foreign|expat|non-?resident")
_FP_FIRST_PERSON = re.compile(r"(?<![a-z])(?:mimi|yangu|wangu|zangu|nikatwe|ninakatwa|nakatwa|nilipe|ninalipa|nilipwa|nalipa)(?![a-z])")


def first_person_foreign_paye_no_figure(text: str) -> bool:
    """2026-11-26 (founder): a FIRST-PERSON, no-figure PAYE question that also names mgeni / foreign status. It gets the salary clarification
    (it asks for its OWN amount) plus ONE line saying the rate follows ukaazi wa kikodi, not citizenship. Pure; the caller has already established
    that the payroll clarification applies (is_uncomputable_payroll_amount), so this only decides whether the extra line is added. No digits allowed."""
    ql = text.lower()
    return bool(_FP_PAYE_WORD.search(ql) and _FP_FOREIGN.search(ql) and _FP_FIRST_PERSON.search(ql) and not re.search(r"[0-9]", ql))


def paye_residency_unclear(text: str) -> bool:
    """True when the question raises residency WITHOUT settling it.

    Suppressed when an explicit residency cue survives `_strip_unclear_spans` — i.e. the user
    settled it somewhere OTHER than inside the ambiguous phrase itself. If they already said
    `asiye mkazi` or `ni mkazi`, there is nothing to ask. Pure string logic."""
    ql = text.lower()
    if not any(c in ql for c in _PAYE_RESIDENCY_UNCLEAR_CUES):
        return False
    rest = _strip_unclear_spans(ql)
    if any(c in rest for c in _PAYE_NONRESIDENT_CUES):
        return False
    if any(c in rest for c in _PAYE_RESIDENT_CUES):
        return False
    return True


def paye_resident(text: str) -> bool:
    """True = resident (progressive bands, the default); False = non-resident (flat 15%).

    Only a negated-residency cue flips to non-resident. If a resident is ALSO named
    (mixed-residency, two people), the scalar can't represent both — stay resident-default
    and let the decompose/merge path handle it (eval_326). Default True is byte-identical to
    the engine's prior single behaviour, so unmatched questions are unchanged. Pure string
    logic, no model call.

    SAFETY-2: the ambiguous spans are blanked FIRST, so `si mkazi wa kudumu` no longer reads
    as `si mkazi`. This call site is reached only after the orchestrator's clarification exit
    has declined the ambiguous case, but `compute_paye_each` also calls this and must not
    keep the substring bug."""
    ql = _strip_unclear_spans(text.lower())
    if not any(cue in ql for cue in _PAYE_NONRESIDENT_CUES):
        return True
    if any(cue in ql for cue in _PAYE_RESIDENT_CUES):  # mixed -> defer to decomposition
        return True
    return False


_PENALTY_ASK = re.compile(r"(?<![a-z])(?:riba|adhabu|faini|penalty|interest|fine)(?![a-z])")
_NO_EMPLOYEES = re.compile(r"(?<![a-z])(?:sina|hatuna|hakuna)\s+(?:wafanyakazi|mfanyakazi|waajiriwa)(?![a-z])")


_PAYE_PER_PERSON = re.compile(r"kila\s+(?:mmoja|mfanyakazi|mtu|mmojawapo|mwajiriwa|kichwa)")
_PAYE_TOTAL_CUE = re.compile(r"\bjumla\b|\byote\b|\bwote\b|kwa\s+pamoja|payroll\s+yote")


_PAYE_SINGULAR = re.compile(r"\bmfanyakazi\b|\byake\b|\bwake\b|\bmmoja\b")
# ONE named employee with a salary ("Mfanyakazi anapata TZS 760,000 na nataka PAYE yake"): a "jumla" elsewhere in the sentence belongs to another levy (SDL's total payroll), not to this salary.
_PAYE_ONE_EMPLOYEES_SALARY = re.compile(r"\bmfanyakazi\b[^.?!]{0,40}\b(?:anapata|analipwa|mshahara)\b|\bmshahara\s+wa(?:ke|\s+mfanyakazi)\b")


def paye_offered_a_total(text: str) -> bool:
    """True when a PAYE question offers a TOTAL payroll, or several employees with no sign that the figure is ONE person's. PAYE is computed per employee, so such a question is asked back
    (clarification.PAYE_PER_EMPLOYEE), never computed. NOT a total (it computes): a per-person marker ("kila mmoja"); an enumeration of individual salaries ("mmoja anapata A mwingine B", which the engine
    already answers employee by employee); a total CUE absent and a singular employee named ("Mfanyakazi analipwa 900,000 ... nina wafanyakazi 12 -- PAYE yake"). Pure string logic.

    Narrowed after the 2026-12-02 corpus sweep: the first draft also fired on any headcount above 1, which blocked a correct per-employee computation and a one-employee question that merely mentioned the headcount."""
    ql = text.lower()
    if _PAYE_PER_PERSON.search(ql):
        return False
    if swn.parse_individual_salaries(text) or _PAYE_ONE_EMPLOYEES_SALARY.search(ql):
        return False
    if _PAYE_TOTAL_CUE.search(ql):
        return True
    count = swn.parse_count(text)
    return count is not None and count > 1 and not _PAYE_SINGULAR.search(ql)


def is_uncomputable_payroll_amount(text: str) -> bool:
    """Never-guess (R8) fabrication guard for the FACT/RAG path.

    True when a question asks for a SPECIFIC payroll-levy shilling amount, in a
    situation-specific context (a workplace / employees / salary is referenced), but gives
    NO monetary figure to compute from — the case where the fact/RAG model otherwise
    invents a number (rc_22: 'wafanyakazi wanne ... makato ya mshahara ... kiasi gani?'
    -> the model fabricated 'PAYE TZS 4,000' with no salary ever given).

    Fires only when the deterministic router found no computable intent (detect_intent ==
    'none' -> no usable amount is present); a question with a computable amount routes to
    compute and never reaches this guard. Precision-first: requires payroll context AND a
    levy/deduction cue AND a money 'how-much' ask, so it never touches fixed-fee lookups
    ('BRELA ada ni ngapi' — no payroll context) or rate/definition questions ('kodi ni
    asilimia ngapi' — _has_money_ask rejects 'asilimia ngapi').

    Pure string logic, no model call. Applied in the fact path of BOTH the orchestrator and
    production run() (modal_app.py) as a shared predicate, so they cannot diverge."""
    ql = text.lower()
    if detect_intent(text) != "none":
        return False                                  # a computable route exists — not this guard's job
    # 2026-11-16 (eval_108, eval_376): two kinds of question are NOT "give me a salary" questions, and answering them with that request is a non-answer where a fact exists.
    #   * a PENALTY / INTEREST question ("NSSF inatoza riba kiasi gani kwenye michango iliyochelewa") asks a rate that lives in the index, not an amount derived from a wage;
    #   * a question whose subject states there are NO EMPLOYEES ("sina wafanyakazi kabisa -- SDL yangu ni ngapi?") has its answer in the SDL threshold (10), not in a salary.
    if _PENALTY_ASK.search(ql) or _NO_EMPLOYEES.search(ql):
        return False
    has_payroll = any(c in ql for c in _PAYROLL_CTX)
    has_levy = bool(_explicit_levy(ql) or _natural_levy(ql))   # named levy OR generic 'makato'
    if has_payroll and has_levy and _has_money_ask(ql):
        return True
    return first_person_deduction_ask_no_figure(text)


# 2026-11-26 (founder, Fix A): "Nikatwe PAYE kiasi gani mimi?" carries no payroll-context word, so the guard above never fired and the FACT path let the model invent a salary (live: TZS 800,000 -> 78,000).
# A FIRST-PERSON ask for the person's OWN deduction, with no figure, is the same "give me your salary" case. `PAYE` counts on its own; the generic `kodi` counts ONLY with a deduction verb (katwa/nikatwe/...),
# because a shop owner's "Nilipe kodi kiasi gani mimi?" is a different question (which tax? on what?) and must not be told to supply a salary. Raw strings (R39); no digits allowed.
_FP_DEDUCTION_VERB = re.compile(r"(?<![a-z])(?:kukatwa|ninakatwa|nakatwa|nikatwe|nikatwa|katwa|hukatwa)(?![a-z])")
_FP_KODI_WORD = re.compile(r"(?<![a-z])kodi(?![a-z])")


def first_person_deduction_ask_no_figure(text: str) -> bool:
    """True for a first-person, figure-free, money-asking question about the person's own PAYE (or `kodi` + a deduction verb). Pure; the caller has established detect_intent == 'none'."""
    ql = text.lower()
    if re.search(r"[0-9]", ql) or not _FP_FIRST_PERSON.search(ql) or not _has_money_ask(ql):
        return False
    return bool(_FP_PAYE_WORD.search(ql) or (_FP_KODI_WORD.search(ql) and _FP_DEDUCTION_VERB.search(ql)))


# ── FIXED STATUTORY STATEMENTS (2026-11-16) ─────────────────────────────────────────────────────────────────────────
# Five topics whose answer is a CONSTANT: notice, severance, overtime, annual leave, VAT time of supply. The route needs
# BOTH a topic and an ASK (R31's converse: a topic word is a signal, not a question), declines when another levy is named
# (a different question), and DECLINES WHEN TWO TOPICS MATCH -- one statement would silently drop the other.
# Raw strings throughout: a non-raw `\b` is a backspace (R39).
_FS_ASK = re.compile(
    r"(?<![a-z])(?:ngapi|shingapi|kiasi\s+gani|kiasi\s+gani|inalipwa|analipwa|hulipwa|inalipwaje|analipwaje|hulipwaje|"
    r"inahesabiwaje|huhesabiwaje|inahesabiwa\s+vipi|lini|muda\s+gani|kiwango|ni\s+nini|vipi|"
    r"anastahili|ananistahili|astahili|nastahili|inadaiwa|how\s+(?:many|much|long)|what\s+is)")
_FS_OTHER_LEVY = re.compile(
    r"(?<![a-z])(?:nssf|paye|sdl|wcf|zuio|makato|michango|makadirio|presumptive|kodi\s+ya\s+mapato)")
# 2026-11-23: the PAYER / DEDUCTION ask of SDL, defined ONCE. The sdl_payer route needs it and the sdl_exemptions route vetoes it, so the two can never both match. NARROW (the first draft, bare mfanyakazi / mshahara, hijacked
# ~30 questions about the compute base, disability, benefits in kind and headcount): a DEDUCTION word, or an explicit WHO-PAYS form. Raw strings (R39).
_SDL_PAYER_ASK = re.compile(
    r"(?<![a-z])[a-z]*kat(?:wa|wi|we)(?![a-z])|(?<![a-z])(?:anakata|akikata|anayekata|ananikata|nikatie|wanakata|wakikata)(?![a-z])|makato|deducted\s+from|correct\s+to\s+deduct|kuikata|payslip|"
    r"nani\s+(?:analipa|anayelipa|anapaswa\s+kulipa|anatakiwa\s+kulipa|hulipa|anabeba|analipishwa)|anayelipa|mlipaji|mzigo\s+wa\s+kulipa|jukumu\s+la\s+kulipa|"
    r"(?:inalipwa|hulipwa|inatakiwa\s+kulipwa|inapaswa\s+kulipwa|hailipwi|halipwi|inabeba|inabebwa|hubeba|hubebwa)\s+na\s+(?:mwajiri|mfanyakazi|mwajiriwa|wote)|"
    r"(?:mwajiri|mfanyakazi)\s+(?:au|ama|na)\s+(?:mwajiri|mfanyakazi)|"
    r"mfanyakazi\s+(?:analipa|analipishwa|alipe|hulipa|anaweza\s+kulipa|anapaswa\s+kulipa|anatakiwa\s+kulipa)|"
    r"paid\s+by\s+the\s+(?:employee|employer)|employee\s+pay|employer\s+pay")
# 2026-11-23 (founder): the HOW / WHERE / FORM ask of paying and filing SDL, defined ONCE. Used by the filing statement (need), the premise-correcting statement (need, with the payer ask) and the payer / exemptions / NSSF-party routes (veto), so the
# four are mutually exclusive by construction. `vipi` is deliberately NOT here ("SDL inakatwa vipi?" is a deduction ask that stays with the payer route's veto and the model). Raw strings (R39).
_SDL_FILE_ASK = re.compile(
    r"(?<![a-z])wapi(?![a-z])|jinsi|namna|njia|nawezaje|(?<![a-z])naweza\s+kulipa|(?:ni)?nalipaje|(?<![a-z])kulipaje|fomu|akaunti|control\s+number|namba\s+ya\s+kumbukumbu|benki|idras|ritani|"
    r"(?<![a-z])returns?(?![a-z])|(?<![a-z])where(?![a-z])|how\s+(?:do|can|to|should)(?![a-z])|(?<![a-z])forms?(?![a-z])")
# The filing statement answers HOW / WHERE / WHICH FORM *to pay or file*. A bare `wapi` / `where` also asks where the money GOES ("Pesa za SDL zinakwenda wapi?", "Where does SDL money go") and `how` asks how an AUDIT or a CALCULATION works: found by the first
# corpus sweep. So the filing route needs a PAY / FILE verb as well, and vetoes the neighbours' vocabulary. (The premise route needs the payer ask, which is itself a pay word.)
_SDL_EMPLOYEE_SELF = re.compile(r"mimi\s+(?:ni\s+)?(?:mfanyakazi|mwajiriwa)|nikiwa\s+(?:mfanyakazi|mwajiriwa)|kama\s+(?:mfanyakazi|mwajiriwa)|i\s+am\s+an?\s+employee|as\s+an\s+employee")
_SDL_PAY_OR_FILE_VERB = re.compile(
    r"(?<![a-z])(?:n|ni|u|a|tu|wa|i|zi)?(?:na)?lipa(?:je)?(?![a-z])|kulipa|kulipia|nalipia|inalipwa|zinalipwa|hulipwa|walipe|nilipe|alipe|ulipe|kuwasilisha|wasilisha|inawasilishwa|kuripoti|ripoti|lipia|ritani|(?<![a-z])returns?(?![a-z])|fomu|"
    r"(?<![a-z])(?:pay|paid|paying|file|filing|submit|submitting|remit)(?![a-z])|(?<![a-z])forms?(?![a-z])")
_SDL_FILE_NEIGHBOURS = re.compile(
    r"zinakwenda|inakwenda|zinatumika|inatumika|matumizi|kwa\s+nini|(?<![a-z])why|used\s+for|(?<![a-z])go(?:es)?(?![a-z])|audit|ukaguzi|calculat|compute|hesab|kokot|(?<![a-z])tofauti")

# 2026-11-23 (founder, ten more statement routes): shared vocabulary, defined ONCE so the routes' vetoes cannot drift apart. Raw strings (R39); each route's own patterns are introspected by tests/test_ten_more_statements.py.
_NEW_SDL = r"(?<![a-z])sdl(?![a-z])|tozo\s+la\s+mafunzo|skills\s+development\s+levy"
_NEW_MONEY = r"[0-9][0-9,.]{3,}|(?<![a-z])tzs(?![a-z])|shilingi|milioni|elfu|(?<![a-z])laki(?![a-z])|million|thousand"
_NEW_EXEMPT_WORDS = (r"msamaha|samehe|exempt|hawalipi|hailipi|haitozwi|hatozwi|hawatozwi|wasiolipa|shule|chekechea|(?<![a-z])chuo|(?<![a-z])dini|kanisa|msikiti|kidini|ubalozi|balozi|halmashauri|hisani|charit|taesa|shamba|mkulima|kilimo|serikali|"
                     r"nyumbani|domestic|dada\s+wa\s+kazi|house\s?(?:girl|boy)|yaya|epz|(?<![a-z])sez(?![a-z])|special\s+economic|export\s+processing")
_NEW_PENALTY_WORDS = r"faini|adhabu|penalty|riba|kuchelewa"
_NEW_SDL_PARTY_VETO = (r"[0-9]|" + _NEW_EXEMPT_WORDS + r"|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|lini|deadline|tarehe|muda|baada\s+ya|" + _NEW_PENALTY_WORDS
                       + r"|kujisajili|usajili|vipi|kuomba|(?<![a-z])omba|ombi|mgawanyo|migawanyo|mgao|kugawana|kugawanywa|split|" + _SDL_FILE_ASK.pattern)

_FS_TOPICS = (
    ("notice",
     re.compile(r"(?<![a-z])(?:notisi|notice)(?![a-z])"),
     re.compile(r"kuachisha|kuachishwa|kuacha\s+kazi|kusitisha|kufukuza|kufukuzwa|kumfukuza|kuondoka|mfanyakazi|wafanyakazi|ajira|mkataba\s+wa\s+kazi|employee|employer"),
     re.compile(r"(?<![a-z])(?:tra|cg|kamishna|mahakama|korti)(?![a-z])")),
    ("severance",
     re.compile(r"severance|malipo\s+ya\s+kuachishwa"),
     None, None),
    ("overtime",
     re.compile(r"overtime|(?:saa|masaa)\s+(?:za|ya)\s+(?:ziada|nyongeza)"),
     None, None),
    ("annual_leave",
     re.compile(r"likizo\s+(?:yake\s+|yangu\s+|yao\s+)?ya\s+(?:kila\s+)?mwaka|annual\s+leave"),
     None,
     re.compile(r"uzazi|ugonjwa|baba|paternity|maternity|bila\s+malipo|unpaid")),
    ("vat_time_of_supply",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"kwa\s+mkopo|mkopo|credit\s+sale|bado\s+hajalipa|hajalipa|hawajalipa|nimetoa\s+(?:invoice|ankara)|deni"),
     re.compile(r"usajili|kujisajili|register|kizingiti|threshold|refund|rejesho|zero|msamaha|exempt|adhabu|faini|penalty|riba|chelewa|kuchelewa|withhold|zuia|zuiw|kuzuia|tofauti|difference|risk|hatari|procedure|msambazaji|supplier")),
    # ---- 2026-11-16 (founder): three more constants the model contradicted live with the correct row at rank 1. NARROW BY CONSTRUCTION (R17): each needs a subject cue
    # AND a second, specific limb (lookaheads), a veto for the neighbouring questions it must not swallow, and premise-check questions ("... sivyo?") are vetoed so a
    # false-premise question still reaches the model, where polarity matters (eval_343's "siku 30, sivyo?" gold starts "Hapana").
    ("vat_voluntary_registration",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?:jisajili|kusajili|usajili|sajili|register|registration))(?=.*(?:hiari|voluntar|ingawa\s+sijafikia|ingawa\s+sijafika|kabla\s+ya\s+kufikia\s+kiwango|bila\s+kufikia\s+kiwango))", re.S),
     re.compile(r"zuio|withhold|refund|rejesho|zero|msamaha|exempt|faini|adhabu|penalty|kughairi|kufuta|kujiondoa|cancel|deregist|efd|risiti|mashine|faida|benefit|advantage|hasara|nssf|paye|sdl|wcf|sivyo|si\s+kweli|ni\s+kweli")),
    ("wcf_accident_reporting",
     re.compile(r"ajali|accident|ameumia|alipoumia|kuumia"),
     re.compile(r"(?=.*(?:kazi|mfanyakazi|wafanyakazi|wcf|mwajiri|workplace|employee))(?=.*(?:taarifa|ripoti|kuripoti|kuarifu|kumwarifu|kumjulisha|kupeleka|report|notif))(?=.*(?:siku|lini|muda|kuhesabiwa|inaanza|ndani\s+ya|deadline|days))", re.S),
     re.compile(r"ugonjwa|magonjwa|disease|kifo|kufa|death|fidia|compensation|madai|claim|osha|tofauti|difference|usajili|kujisajili|register|leseni|ukaguzi|kiasi\s+gani\s+cha|sivyo|si\s+kweli|ni\s+kweli|bima|insurance")),
    # ---- 2026-11-16 (founder, 3a): occupational-disease reporting chain, the NSSF split, the PAYE band table. Same construction: subject cue + a specific second limb, vetoes for neighbours.
    ("wcf_disease_reporting",
     re.compile(r"(?<![a-z])(?:ugonjwa|magonjwa|disease)"),
     re.compile(r"(?=.*(?:kazi|mfanyakazi|wafanyakazi|wcf|mwajiri|occupational))(?=.*(?:taarifa|ripoti|kuripoti|kuarifu|kumjulisha|kupeleka|report|notif))(?=.*(?:siku|lini|muda|ndani\s+ya|deadline|days))", re.S),
     re.compile(r"ajali|accident|kifo|kufa|death|madai|claim|fidia|compensation|orodha|list|aina\s+za|yapi|osha|tofauti|difference|usajili|kujisajili|register|leseni|ukaguzi|sivyo|si\s+kweli|ni\s+kweli|bima|insurance|likizo|sick|mgonjwa|nssf|paye|sdl")),
    ("nssf_split",
     re.compile(r"(?<![a-z])nssf(?![a-z])"),
     re.compile(r"(?=.*(?:mgawanyo|migawanyo|mgao|kugawana|kugawanywa|split))", re.S),
     re.compile(r"adhabu|faini|riba|kuchelewa|tarehe|usajili|kujisajili|cheti|paye|sdl|wcf|vat|zuio|makadirio")),
    ("paye_band_table",
     re.compile(r"(?<![a-z])paye(?![a-z])"),
     re.compile(r"(?=.*(?:mabano|bendi|(?<![a-z])bands?(?![a-z])|viwango|ngazi|madaraja))", re.S),
     re.compile(r"adhabu|faini|riba|tarehe|lini|siku|kuchelewa|kuwasilisha|kulipa|p9|cheti|kurejesha|nssf|sdl|wcf|vat|zuio|makadirio|mfanyakazi\s+\d|mshahara\s+wa|mshahara\s+ni|sivyo|si\s+kweli|ni\s+kweli|foreign|kigeni|mgeni|wageni|expat|raia|citizen|(?<![a-z])resident|mkazi|mkaazi|wakazi|ukazi|ukaazi|residen|makazi\s+ya\s+kudumu|permanent\s+home|siku\s+183|183\s+days|non-?resident")),
    # ---- 2026-11-17 (founder, from the live check of build a2e6611): the INDIVIDUAL income-tax return deadline and the business-licence VALIDITY. NARROW BY CONSTRUCTION (R17): each needs a subject cue AND a specific second limb,
    # vetoes for every neighbour, and -- unlike the three hedged 2026-11-16 topics -- ACCEPTS premise phrasings ("...sivyo?", "si lazima ..."), because the statement is the WHOLE rule and a correct answer to a premise check
    # (s2_07 and np_13 are the founding specimens). A company / partnership / VAT / PAYE question is vetoed out of the individual-return route (the company return has its own guard and fact).
    ("individual_income_tax_return",
     re.compile(r"(?<![a-z])(?:returns?|tamko|ritani)(?![a-z])"),
     re.compile(r"(?=.*(?:kodi\s+ya\s+mapato|income\s+tax))(?=.*(?:mtu\s+binafsi|binafsi|individual|mfanyabiashara|biashara\s+yangu|duka\s+langu|nimejiajiri|sole\s+prop))", re.S),
     re.compile(r"kampuni|company|corporate|ubia|partnership|(?<![a-z])vat(?![a-z])|paye|nssf|sdl|wcf|zuio|withholding|adhabu|faini|riba|kuchelewa|kuchelewesha|penalty|awamu|provisional|instal?lment|(?<![a-z])p9(?![a-z])|(?<![a-z])p10(?![a-z])|cheti|certificate|mkurugenzi|wageni|mgeni")),
    ("business_licence_validity",
     re.compile(r"leseni\s+(?:(?:yangu|yetu|yako|yake|yao|ya|za)\s+)*(?:biashara|duka|maduka|mgahawa|saluni|kioski|genge|frem|banda|hoteli|baa)|licen[cs]e\s+ya\s+(?:biashara|duka)|business\s+licen[cs]e"),
     re.compile(r"isha|ishi|huisha|inaisha|haiishi|dumu|inadumu|upya|renew|expir|halali|(?<![a-z])valid|muda\s+wa\s+leseni|kuhuisha|inahuishwa|huhuishwa|kila\s+mwaka|mwaka\s+mmoja|miezi\s+12|(?<!\d)30\s+juni"),
     re.compile(r"(?<![a-z])ada(?![a-z])|gharama|(?<![a-z])bei(?![a-z])|(?<![a-z])fee|adhabu|faini|penalty|kuchelewa|kuchelewesha|nipate|kupata|kuomba|naombaje|nitaombaje|wapi|mchakato|hatua|nyaraka|vigezo|requirements|(?<![a-z])tin(?![a-z])|efd|(?<![a-z])tra(?![a-z])|mgeni|wageni|uhamiaji|gn\s*487|kibali|(?<![a-z])visa|usajili\s+wa|kusajili|jina\s+la\s+biashara|kampuni|kufuta|kufutwa|kufungwa|nani\s+anatoa|inatolewa\s+na\s+nani|inagharimu|gharimu|kiasi\s+gani|(?<![a-z])cost|how\s+much|(?<![a-z])price|cheti|zimamoto|usalama|afya")),
    # ---- 2026-11-17 (founder, next small batch): the TIN application window and the two-part licence FEE + RENEWAL question. NARROW BY CONSTRUCTION (R17): a subject cue + a specific second limb + vetoes; both ACCEPT premise phrasings
    # (the statement is the whole rule: np_14 / np_26 / s2_08 are premise checks). The TIN route vetoes every neighbouring question (a definition, a verification, a company, a penalty, another tax); the fee + renewal route needs BOTH a fee cue
    # AND a validity cue, so a fee-only or a renewal-only question never reaches it (the renewal-only route vetoes fee words, so the two are mutually exclusive by construction).
    ("tin_apply_deadline",
     re.compile(r"(?<![a-z])tin(?![a-z])"),
     # NARROWED 2026-11-17 after the first corpus sweep (31 diversions, most of them NOT about the window): the statement answers WHEN to apply and the "do I need one yet" premise checks (np_14, np_26, s2_08),
     # so the question must carry a TIME or an OBLIGATION cue; a HOW / WHAT-DOCUMENTS / HOW-MUCH question has the model's fact answer and is vetoed.
     re.compile(r"siku|ndani\s+ya|(?<![a-z])lini(?![a-z])|muda\s+gani|mwisho|haraka|kwanza\s+kabisa|siku\s+ya\s+kwanza|sihitaji|sina\s+haja|sitakiwi|si\s+lazima|ndiyo\s+kwanza|nianze|kuanza"),
     re.compile(r"(?<![a-z])vat(?![a-z])|nssf|sdl|wcf|paye|efd|brela|kampuni|company|leseni|gn\s*487|mgeni|wageni|raia|adhabu|faini|penalty|kuchelewa|kuhakiki|kuthibitisha|namba\s+ya\s+tin\s+ni|cheti|certificate|clearance|kufuta|kufutwa|kubadili|mabadiliko|nimepoteza|imepotea|ni\s+nini|inamaanisha|maana|forodha|customs|import|kuagiza|nida"
                r"|akaunti|benki|kibali|vibali|permit|msamaha|exempt|mauzo|milioni|elfu|shilingi|vicoba|mkulima|farmer|zanzibar|moja\s+kwa|mwajiri|mfanyakazi|employer|gharimu|kiasi\s+gani|bure|online|mtandaoni|utaratibu|hatua|mchakato|nyaraka|vitu\s+gani|jinsi|namna|nawezaje|nachukuaje|naipataje|napataje|nitapataje|nifanyeje|vipi|ninaweza\s+kufanya|kufungua|kulipa|mwingine|kujiandikisha|nijiandikishe")),
    ("business_licence_fee_and_validity",
     re.compile(r"leseni\s+(?:(?:yangu|yetu|yako|yake|yao|ya|za)\s+)*(?:biashara|duka|maduka|mgahawa|saluni|kioski|genge|frem|banda|hoteli|baa)|licen[cs]e\s+ya\s+(?:biashara|duka)|business\s+licen[cs]e"),
     re.compile(r"(?=.*(?:(?<![a-z])ada(?![a-z])|gharama|inagharimu|gharimu|kiasi\s+gani|(?<![a-z])cost|how\s+much|(?<![a-z])bei(?![a-z])))(?=.*(?:isha|ishi|huisha|inaisha|upya|renew|expir|huhuishwa|inahuishwa|kuhuisha|muda\s+wa\s+leseni|halali))", re.S),
     re.compile(r"cheti|zimamoto|usalama|afya|(?<![a-z])tin(?![a-z])|efd|(?<![a-z])tra(?![a-z])|mgeni|wageni|uhamiaji|gn\s*487|kibali|(?<![a-z])visa|adhabu|faini|penalty|kuchelewa|kuchelewesha|nipate|kupata|kuomba|naombaje|nitaombaje|wapi|mchakato|hatua|nyaraka|vigezo|requirements|usajili\s+wa|kusajili|jina\s+la\s+biashara|kampuni|kufuta|kufutwa|kufungwa|nani\s+anatoa|inatolewa\s+na\s+nani")),
    # ---- 2026-11-18 (founder): the COMPANY annual-return deadline ("annual return ya BRELA ... lini / ndani ya muda gani"). NARROW BY CONSTRUCTION (R17): subject cue + a COMPANY cue, a veto for every neighbour (any tax, a fee, a
    # penalty AMOUNT, the form, how-to), and a TIME ask only. A premise check is accepted only when it also carries a time limb ("... miezi 12 ... sivyo?"): the statement is the whole rule.
    ("brela_annual_return_deadline",
     re.compile(r"annual\s+returns?(?![a-z])|ritani\s+ya\s+mwaka|ripoti\s+ya\s+kila\s+mwaka|tamko\s+la\s+mwaka"),
     re.compile(r"brela|kampuni|company|msajili|registrar"),
     re.compile(r"kodi|(?<![a-z])tax|(?<![a-z])tra(?![a-z])|paye|(?<![a-z])vat(?![a-z])|nssf|sdl|wcf|zuio|corporate|mapato|kizingiti|threshold|mauzo|turnover|"
                r"(?<![a-z])ada(?![a-z])|gharama|(?<![a-z])fees?(?![a-z])|cost|bei(?![a-z])|inagharimu|adhabu|faini|penalty|riba|fomu|form(?![a-z])|namba|number|nawezaje|naweza\s+kuwasilisha|jinsi|namna|hatua|mchakato|nyaraka|documents|online|mtandaoni|leseni|licen[cs]e|"
                r"kufuta|kufutwa|kubadili|mabadiliko|mkurugenzi|wakurugenzi|director|hisa|shares|mwanzo|kusajili\s+kampuni|jina\s+la|"
                # added after the first corpus sweep (27 diversions, 5 not about the deadline): a payment / late / foreign / definition / strike-off question has its own fact
                r"lip(?:a|wa|ia)(?![a-z])|lipaje|lipwaje|toz(?:wa|a)|chelewa|chelewesha|kigeni|foreign|ni\s+nini|what\s+is|(?:how|after\s+how)\s+many|fufuliwa|futwa|kufunguliwa|ufutwe|struck?\s+off|strike\s+off|consequences|matokeo|hatari|nitakayopata|nini\s+kitatokea")),
    # ---- 2026-11-22 (founder, preliminary Gate 2 #20): a tax RATE asked for a FUTURE year (an explicit year >= 2027, or "mwaka ujao"). NARROW BY CONSTRUCTION (R17): a future-year cue AND a rate word, a TAX word, a veto for every
    # other thing a future-dated question can ask (threshold, registration, deadline, penalty, how-to, a computation), and the topic's OWN ask only. Authored probes both ways: eval/refusal_gate/future_year_rate_probes_2026_11_22.jsonl.
    ("future_year_rate",
     re.compile(r"(?<![0-9/.,])20(?:2[7-9]|[3-9][0-9])(?![0-9])|mwaka\s+ujao|mwaka\s+unaofuata|miaka\s+ijayo|next\s+year|future\s+year"),
     re.compile(r"(?=.*(?:kiwango|viwango|(?<![a-z])rate|asilimia|percent|%))(?=.*(?:kodi|(?<![a-z])tax|(?<![a-z])vat(?![a-z])|ushuru|paye|(?<![a-z])sdl(?![a-z])|nssf|wcf|ongezeko\s+la\s+thamani))", re.S),
     re.compile(r"kizingiti|threshold|kusajili|usajili|sajili|registration|register|lini|deadline|tarehe|faini|adhabu|penalty|ada\s+ya|fomu|form(?![a-z])|namba|nawezaje|jinsi|hesabu|kokotoa|calculate|compute|"
                r"niliuza|nimeuza|niliuziwa|uliopita|iliyopita|last\s+year|mwaka\s+jana|badala|kurudishiwa|refund|msamaha|exempt|zuio|withhold|makadirio|presumptive")),
    # ---- 2026-11-23 (founder): WHO IS EXEMPT FROM SDL -- a LIST ask ("ni waajiri gani hawalipi SDL?") and a CATEGORY ask ("Shule binafsi inalipa SDL?", "taasisi ya dini inalipa SDL?"). NARROW BY CONSTRUCTION (R17): SDL named, an exemption word or
    # 2026-11-23 (second widening, founder): an EMPLOYER TYPE with a pay verb is enough -- "Je, kampuni ya madini lazima ilipe SDL?" (the live model reply invented a mining exemption). The statement already says everyone not on the list and not exempted by
    # Gazette, with 10+ employees, pays. Extra vetoes for the widening: where/how to pay, the payer-or-deduction side ("Mfanyakazi analipa SDL?"), timing.
    # a category word AND a pay/exempt verb, and VETOES -- ANY digit (a headcount or payroll figure stays on the SDL engine), the household/domestic-worker question (it keeps its own hedge), a threshold, a rate, a deadline, a penalty, a how-to.
    # The topic's OWN ask only. Probes both ways: eval/refusal_gate/sdl_exemptions_probes_2026_11_23.jsonl.
    ("sdl_exemptions",
     re.compile(r"(?<![a-z])sdl(?![a-z])|tozo\s+la\s+mafunzo|skills\s+development\s+levy"),
     re.compile(r"(?=.*(?:waajiri\s+gani|taasisi\s+zipi|nani\s+(?:hawalipi|amesamehewa|hatozwi)|wanaosamehewa|wamesamehewa|amesamehewa|msamaha|haitozwi|hatozwi|hawalipi|wasiolipa|wasiotozwa|zisizolipa|exempt|samehe|"
                r"shule|chekechea|(?<![a-z])chuo|taasisi\s+ya\s+dini|taasisi\s+za\s+dini|kanisa|msikiti|kidini|(?<![a-z])dini|ubalozi|balozi|halmashauri|manispaa|hisani|charit|shirika\s+la\s+misaada|umoja\s+wa\s+mataifa|taesa|shamba|mkulima|kilimo|mamlaka\s+ya\s+maji|serikali|"
                r"kampuni|biashara|duka|mgodi|hoteli|mgahawa|saluni|kiwanda|benki|hospitali|zahanati|ofisi|mradi|(?<![a-z])shirika|(?<![a-z])mwajiri|(?<![a-z])waajiri|(?<![a-z])taasisi))"
                r"(?=.*(?:inalipa|analipa|wanalipa|zinalipa|hulipa|hutozwa|inatozwa|anatozwa|wanatozwa|zinatozwa|inahusu|inawahusu|ana\s+wajibu|lazima|wajibu|hawalipi|hailipi|halipi|haitozwi|hatozwi|msamaha|samehe|samehewa|wasiolipa|wasiotozwa|zisizolipa|waajiri\s+gani|taasisi\s+zipi|"
                r"ilipe|alipe|walipe|zilipe|ulipe|tulipe|nilipe|inatakiwa|anatakiwa|zinatakiwa|wanatakiwa|inalazimika|analazimika))", re.S),
     re.compile(r"[0-9]|nyumbani|domestic|dada\s+wa\s+kazi|house\s?(?:girl|boy)|yaya|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesabu|lini|deadline|tarehe|faini|adhabu|penalty|fomu|kujisajili|usajili|jinsi|nawezaje|"
                r"epz|(?<![a-z])sez(?![a-z])|special\s+economic|export\s+processing|vipi|kuomba|(?<![a-z])omba|ombi|"
                r"wapi|namna|njia|akaunti|control|malipo\s+ya|muda|baada\s+ya|mfanyakazi|kukatwa|inakatwa|anakatwa|makato|"
                + _SDL_PAYER_ASK.pattern + r"|"
                + _SDL_FILE_ASK.pattern + r"|"
                r"(?<![a-z])(?:paye|nssf|wcf|vat|efd|osha|brela|nhif|wht)(?![a-z])")),
    # ---- 2026-11-23 (founder): WHO PAYS SDL / IS IT DEDUCTED FROM THE EMPLOYEE. A CONSTANT (locked fact sdl_payer: the levy is payable BY THE EMPLOYER, nothing deductible from emoluments), so a model-free statement, not another guard
    # (the live reply to "Mwajiri au mfanyakazi analipa SDL?" invented "Ni adhabu kwa mwajiri kuajiri wafanyakazi wengi bila kusajiliwa"). NARROW BY CONSTRUCTION (R17): SDL named, a PAYER-SIDE cue (the employee, a deduction word, "nani analipa"),
    # and VETOES for every neighbour -- any digit (a payroll/headcount figure stays on the SDL engine), an exemption ask (its own statement), the household question, rate/threshold/deadline/penalty/form/where/how, another levy named.
    # Mutually exclusive with sdl_exemptions by construction (that entry vetoes the payer-side cues). Probes both ways: eval/refusal_gate/sdl_payer_probes_2026_11_23.jsonl.
    ("sdl_payer",
     re.compile(r"(?<![a-z])sdl(?![a-z])|tozo\s+la\s+mafunzo|skills\s+development\s+levy"),
     _SDL_PAYER_ASK,
     re.compile(r"[0-9]|msamaha|samehe|exempt|hawalipi|hailipi|haitozwi|hatozwi|hawatozwi|wasiolipa|shule|chekechea|(?<![a-z])chuo|(?<![a-z])dini|kanisa|msikiti|kidini|ubalozi|balozi|halmashauri|hisani|charit|taesa|shamba|mkulima|kilimo|serikali|"
                r"nyumbani|domestic|dada\s+wa\s+kazi|house\s?(?:girl|boy)|yaya|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|lini|deadline|tarehe|muda|baada\s+ya|faini|adhabu|penalty|fomu|kujisajili|usajili|jinsi|nawezaje|vipi|"
                r"wapi|namna|njia|akaunti|control|malipo\s+ya|kuomba|(?<![a-z])omba|ombi|epz|(?<![a-z])sez(?![a-z])|special\s+economic|export\s+processing|"
                + _SDL_FILE_ASK.pattern + r"|"
                r"(?<![a-z])(?:paye|nssf|wcf|vat|efd|osha|brela|nhif|wht)(?![a-z])")),
    # ---- 2026-11-23 (founder, three more routes from the two defects the live check of a67462c found by READING). All three: a CONSTANT, model-free, excluded from auto-send, SDL named, vetoes for every neighbour, digits stay on the SDL engine.
    # (1) sdl_employee_premise: the question presupposes the EMPLOYEE pays / is deducted AND asks where/how/which form ("Mfanyakazi analipa SDL wapi?"). The where/how veto sent it to the model, which AGREED with the false premise. The statement corrects first, then states the filing.
    # (2) sdl_how_to_file_pay: where/how/which form with NO payer-side cue. The form NAME is not asserted (the live TRA pages do not name one). (3) sdl_nssf_party: SDL and NSSF named with a deduction/payer ask: the two levies differ in who bears them.
    ("sdl_employee_premise",
     re.compile(r"(?<![a-z])sdl(?![a-z])|tozo\s+la\s+mafunzo|skills\s+development\s+levy"),
     re.compile(r"(?=.*(?:" + _SDL_PAYER_ASK.pattern + r"|" + _SDL_EMPLOYEE_SELF.pattern + r"))(?=.*(?:" + _SDL_FILE_ASK.pattern + r"))(?=.*(?:" + _SDL_PAYER_ASK.pattern + r"|" + _SDL_PAY_OR_FILE_VERB.pattern + r"))", re.S),
     re.compile(r"[0-9]|msamaha|samehe|exempt|hawalipi|hailipi|haitozwi|hatozwi|hawatozwi|wasiolipa|shule|chekechea|(?<![a-z])chuo|(?<![a-z])dini|kanisa|msikiti|kidini|ubalozi|balozi|halmashauri|hisani|charit|taesa|shamba|mkulima|kilimo|serikali|"
                r"nyumbani|domestic|dada\s+wa\s+kazi|house\s?(?:girl|boy)|yaya|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|faini|adhabu|penalty|riba|kuchelewa|kujisajili|usajili|vipi|kuomba|(?<![a-z])omba|ombi|"
                r"epz|(?<![a-z])sez(?![a-z])|special\s+economic|export\s+processing|"
                r"(?<![a-z])(?:paye|nssf|wcf|vat|efd|osha|brela|nhif|wht)(?![a-z])")),
    ("sdl_how_to_file_pay",
     re.compile(r"(?<![a-z])sdl(?![a-z])|tozo\s+la\s+mafunzo|skills\s+development\s+levy"),
     re.compile(r"(?=.*(?:" + _SDL_FILE_ASK.pattern + r"))(?=.*(?:" + _SDL_PAY_OR_FILE_VERB.pattern + r"))", re.S),
     re.compile(_SDL_FILE_NEIGHBOURS.pattern + r"|" + _SDL_EMPLOYEE_SELF.pattern + r"|[0-9]|msamaha|samehe|exempt|hawalipi|hailipi|haitozwi|hatozwi|hawatozwi|wasiolipa|shule|chekechea|(?<![a-z])chuo|(?<![a-z])dini|kanisa|msikiti|kidini|ubalozi|balozi|halmashauri|hisani|charit|taesa|shamba|mkulima|kilimo|serikali|"
                r"nyumbani|domestic|dada\s+wa\s+kazi|house\s?(?:girl|boy)|yaya|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|faini|adhabu|penalty|riba|kuchelewa|kujisajili|usajili|vipi|kuomba|(?<![a-z])omba|ombi|"
                r"epz|(?<![a-z])sez(?![a-z])|special\s+economic|export\s+processing|"
                + _SDL_PAYER_ASK.pattern + r"|"
                r"(?<![a-z])(?:paye|nssf|wcf|vat|efd|osha|brela|nhif|wht)(?![a-z])")),
    ("sdl_nssf_party",
     re.compile(r"(?<![a-z])sdl(?![a-z])|tozo\s+la\s+mafunzo|skills\s+development\s+levy"),
     re.compile(r"(?=.*(?<![a-z])nssf(?![a-z]))(?=.*(?:" + _SDL_PAYER_ASK.pattern + r"))", re.S),
     re.compile(r"[0-9]|msamaha|samehe|exempt|hawalipi|hailipi|haitozwi|hatozwi|hawatozwi|wasiolipa|shule|chekechea|(?<![a-z])chuo|(?<![a-z])dini|kanisa|msikiti|kidini|ubalozi|balozi|halmashauri|hisani|charit|taesa|shamba|mkulima|kilimo|serikali|"
                r"nyumbani|domestic|dada\s+wa\s+kazi|house\s?(?:girl|boy)|yaya|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|lini|deadline|tarehe|muda|baada\s+ya|faini|adhabu|penalty|riba|kuchelewa|kujisajili|usajili|vipi|kuomba|(?<![a-z])omba|ombi|"
                r"mgawanyo|migawanyo|mgao|kugawana|kugawanywa|split|epz|(?<![a-z])sez(?![a-z])|special\s+economic|export\s+processing|"
                + _SDL_FILE_ASK.pattern + r"|"
                r"(?<![a-z])(?:paye|wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])")),
    ("vat_withholding_mixed_supply",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?:zuio|withhold|zuia|kuzuia|zuiw|kuzuiwa))(?=.*(?:bidhaa\s+na\s+huduma|huduma\s+na\s+bidhaa|vifaa\s+na\s+(?:kazi|huduma)|kazi\s+na\s+vifaa|goods\s+and\s+services|mixed|mchanganyiko))"
                r"(?=.*(?:pamoja|mchanganyiko|mixed|combined|zote\s+mbili|(?:ankara|invoice|mkataba|oda|order)\s+(?:moja|mmoja)|mauzo\s+yenye|mauzo\s+ya\s+(?:bidhaa|huduma)\s+na|(?:kuuza|nauza|natoa|kutoa|ninauza|ninatoa)\s+(?:bidhaa|huduma|vifaa|kazi)\s+na|inajumuisha|zinajumuisha|kwa\s+pamoja|(?:mkataba|ankara|invoice|oda|order|mradi|kazi|mauzo)\s+(?:wenye|yenye|una|lenye|unaojumuisha|uliojumuisha)))", re.S),   # 2026-11-17 (founder, gate-4 verification, eval_039): the question must NAME a COMBINED sale; "do the rates differ for goods vs services?" goes back to its previous path
     re.compile(r"cheti|certificate|tarehe|deadline|remit|ndani\s+ya\s+siku|lini|inalipwa|inapelekwa|kuwasilisha|kulipa|nssf|paye|sdl|wcf|makato|makadirio|sivyo|si\s+kweli|ni\s+kweli|ni\s+sawa|sawa\s+kwa|sawa\s+na|tofauti|differ|same\s+(?:rate|for)|linganish")),
    # ---- 2026-11-23 (founder, "ten more statements"): every route below is a model-free CONSTANT (or, for the audit, a hedge), excluded from auto-send. Probes both ways: eval/refusal_gate/ten_more_statements_probes_2026_11_23.jsonl (R17); every diversion over the
    # held questions was READ (eval/results/sweep_ten_more_statements_2026_11_23.json). Mutual exclusion with the older routes is by construction (each vetoes the neighbour's cue words) and asserted over every probe file.
    # #8 SDL + NSSF + PAYE: the live "Hapana ... zinakatwa kwa MWAJIRI pekee" (wrong for NSSF's 10% and PAYE). The older SDL+NSSF route vetoes `paye`, so the two are exclusive.
    ("sdl_nssf_paye_party",
     re.compile(_NEW_SDL),
     re.compile(r"(?=.*(?<![a-z])nssf(?![a-z]))(?=.*(?<![a-z])paye(?![a-z]))(?=.*(?:" + _SDL_PAYER_ASK.pattern + r"))", re.S),
     re.compile(_NEW_SDL_PARTY_VETO + r"|(?<![a-z])(?:wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])")),
    # B1: "NSSF inakatwa kwa mfanyakazi?" (live: "10% sawa na 20%"). NSSF alone with a deduction/payer ask; every other levy, amount, rate, date, penalty and pension word vetoes, and the split route's cue words veto so the two are exclusive.
    ("nssf_party",
     re.compile(r"(?<![a-z])nssf(?![a-z])"),
     # its OWN deduction / who-pays forms. The first draft reused _SDL_PAYER_ASK, whose `payslip` and `employee pay` alternatives sent NSSF-base, probation, unpaid-leave, multi-employer and government-employee questions here (found by reading the sweep).
     re.compile(r"(?<![a-z])[a-z]*kat(?:wa|wi|we)(?![a-z])|(?<![a-z])(?:anakata|akikata|anayekata|wanakata|nikatie)(?![a-z])|deducted\s+from|nani\s+(?:analipa|anayelipa|anapaswa\s+kulipa|anatakiwa\s+kulipa|hulipa)|analipwa\s+nani|"
                r"(?:inalipwa|hulipwa)\s+na\s+(?:mwajiri|mfanyakazi|mwajiriwa)|(?:mwajiri|mfanyakazi)\s+(?:au|ama)\s+(?:mwajiri|mfanyakazi)"),
     re.compile(r"[0-9]|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|lini|deadline|tarehe|muda|baada\s+ya|" + _NEW_PENALTY_WORDS
               + r"|kujisajili|usajili|vipi|kuomba|(?<![a-z])omba|ombi|mgawanyo|migawanyo|mgao|kugawana|kugawanywa|split|" + _SDL_FILE_ASK.pattern
               + r"|pensheni|pension|mafao|benefit|kustaafu|retire|mstaafu|uanachama|hiari|voluntar|kujiunga|msamaha|exempt|likizo|acha|achishwa|fukuzwa|tena|nyingine|mpya|mkataba|kodi|(?<![a-z])tax|tofauti|difference|payslip|gross|posho|allowance|kutumia|matumizi|haramu|illegal|kabla\s+ya\s+kuwasilisha|unpaid|probation|serikali|government|ppf|ofisi|office|branch|msingi|(?<![a-z])base|another\s+job|"+ _NEW_SDL + r"|(?<![a-z])(?:paye|wcf|vat|efd|osha|brela|nhif|wht|zuio|makadirio)(?![a-z])")),
    # #1 BRELA's three forms (gate rows 071, 301, 304). Digits are ALLOWED (eval_301 carries a payroll figure, eval_304 a headcount and a capital); fees, dates, penalties, how-to, trademarks, foreign companies and other authorities veto.
    ("brela_three_forms",
     re.compile(r"brela|(?:kusajili|kusajiliwa|nasajili|nisajili|tusajili|tunasajili)\s+(?:kampuni|jina\s+la\s+biashara|biashara)|jina\s+la\s+biashara|business\s+name|miundo\s+ya\s+biashara|business\s+structures?"),
     re.compile(r"(?:(?=.*(?:payroll|mshahara|wafanyakazi|waajiriwa|employees|mtaji|capital))(?=.*(?:kujisajili|sajili|usajili|register|registration))"
                r"|(?=.*(?:aina\s+(?:kuu\s+)?ngapi|miundo\s+(?:kuu\s+)?ngapi|how\s+many\s+(?:main\s+)?(?:types|forms|structures|kinds)|kampuni\s+au\s+jina\s+la\s+biashara|jina\s+la\s+biashara\s+au\s+kampuni|company\s+or\s+(?:a\s+)?business\s+name|business\s+name\s+or\s+(?:a\s+)?company|sole\s+proprietor|partnership|ubia|mmiliki\s+mmoja)))", re.S),
     re.compile(r"(?<![a-z])ada(?![a-z])|gharama|(?<![a-z])bei(?![a-z])|(?<![a-z])cost|(?<![a-z])fees?(?![a-z])|inagharimu|" + _NEW_PENALTY_WORDS + r"|annual|ritani|(?<![a-z])lini(?![a-z])|tarehe|deadline|jinsi|namna|hatua|mchakato|nyaraka|documents|online|mtandaoni|kufuta|kufutwa|kubadili|"
               r"trademark|alama\s+ya\s+biashara|patent|hataza|kuhifadhi|foreign|kigeni|nje\s+ya\s+tanzania|(?<![a-z])(?:vat|paye|nssf|sdl|wcf|efd|tra|tin|nida|osha)(?![a-z])|leseni|licen[cs]e|msamaha|mtaji\s+wa\s+hisa|share\s+capital|kodi")),
    # #2 the no-share-capital company fee (gate row 383): portal tier, effective date unknown.
    ("brela_fee_no_share_capital",
     re.compile(r"(?:haina|isiyo\s+na|isiyokuwa\s+na|bila|without|no)\s+(?:mtaji\s+wa\s+hisa|share\s+capital)|limited\s+by\s+guarantee"),
     re.compile(r"(?<![a-z])ada(?![a-z])|gharama|(?<![a-z])bei(?![a-z])|ngapi|(?<![a-z])fees?(?![a-z])|(?<![a-z])cost|inagharimu|kiasi|(?<![a-z])tzs(?![a-z])"),
     re.compile(r"jina\s+la\s+biashara|business\s+name|annual|ritani|kuchelewa|faini|adhabu|reserv|kuhifadhi|foreign|kigeni|nje\s+ya\s+tanzania|kufuta|kubadili|mabadiliko|nakala|certified|cheti|search|kutafuta|restor|ushuru|stamp|wakili|lawyer|notar|"
               r"(?<![a-z])(?:vat|paye|nssf|sdl|wcf|tra)(?![a-z])")),
    # #3 GN 487A penalties (gate row 163), read from the gazetted Order. Penalty / nominee vocabulary needed; asks about the LIST of activities, dates, transition, employing someone, or another authority veto.
    ("gn487a_penalties",
     re.compile(r"gn\s*-?\s*(?:no\.?\s*)?487|(?<![0-9])487\s*a(?![a-z])|non-?citizens?|raia\s+wa\s+kigeni|foreigners?|wasio\s+raia"),
     re.compile(r"adhabu|faini|penalt|kifungo|jela|imprison|nominee|jina\s+la\s+mkopo|anayesaidia|anamsaidia|kumsaidia|kusaidia|assist|(?<![a-z])aid(?:s|ing)?(?![a-z])|kosa|offen[cs]e|convict|hukumu|kufungwa|kufukuzwa"),
     re.compile(r"shughuli\s+(?:gani|zipi)|which\s+activit|activities\s+are|orodha|(?<![a-z])list|schedule|jedwali|aina\s+ngapi|(?<![a-z])lini(?![a-z])|tarehe|ilianza|effective|mpito|transition|zimepigwa|(?<![a-z])zipi(?![a-z])|nimewaajiri|"
               r"(?<![a-z])ajira|employ|(?<![a-z])(?:vat|paye|nssf|sdl|wcf|efd|tin|osha)(?![a-z])|"
               # 2026-11-23, FROM READING THE FIRST SWEEP (109 questions reached this route): the statement is the BASE penalty of both parties. These are different questions it does not answer (a wrong-topic statement is the eval_211 harm class):
               # a repeat offence, mandatory-or-discretionary, annual-or-once / per business / per year, who counts as a facilitator or what a word means, which body enforces, a section, a different offence (a work permit), an employee or a liability
               # analysis of a scenario, a comparison / summary, court or arrest procedure and timing, and hearsay premises ("rafiki yangu ... alipewa onyo", "nimesikia").
               r"mara\s+ya\s+pili|second\s+time|recidiv|repeat|enhanced|kali\s+zaidi|mandatory|lazima|(?<![a-z])court|mahakama|korti|arrest|kukamatwa|alikamatwa|annual|kila\s+mwaka|(?<![a-z])once|mara\s+moja|kwa\s+kila|per\s+each|(?<![a-z])each|double|"
               r"biashara\s+mbili|makosa\s+mawili|miaka\s+3|three\s+years|kibali|permit|who\s+exactly|nani\s+hasa|ni\s+nani|maana|mean(?:s|ing)?(?![a-z])|taasisi|institution|enforce|kifungu|(?<![a-z])section|mfanyakazi|employee|ajiri|summary|muhtasari|"
               r"tofauti|difference|differ|(?<![a-z])tatu|(?<![a-z])three|(?<![a-z])mbili|quickly|keep\s+the\s+shop|ndogo|(?<![a-z])light|seems|dhima|limited|kampuni|company|brela|inalenga|inahitajika|ukiukaji|(?<![a-z])begin|ianze|inaanza|"
               r"rafiki|friend|neighbour|jirani|nimeambiwa|nimesikia|heard|sikia|inaruhusu|warning|onyo|alipewa|was\s+fined|ilitolewa|nusuru|legal|halali|haramu|bado|(?<![a-z])still|inatumika|(?<![a-z])appl(?:y|ies)|inamhusu|inahusu|zinatumika|can\s+i\s+do|naweza\s+kufanya|ninaweza\s+kufanya")),
    # #5 VAT withholding rates (gate rows 044, 048). The MIXED-supply route's need words, certificate / deadline / who-is-the-agent / start-date / amount asks and every other tax veto.
    ("vat_withholding_rates",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?:zuio|withhold|zuia|kuzuia|zuiwa|inazuiwa))(?=.*(?:asilimia|kiwango|rate|%|huduma|bidhaa|goods|services|msambazaji|supplier|muuzaji|maana|inamaanisha|meaning|mean|ngapi|kiasi))", re.S),
     re.compile(r"bidhaa\s+na\s+huduma|huduma\s+na\s+bidhaa|vifaa\s+na|goods\s+and\s+services|mixed|mchanganyiko|pamoja|combined|cheti|certificate|tarehe|deadline|(?<![a-z])lini(?![a-z])|siku|remit|kuwasilisha|kulipa|inalipwa|inapelekwa|"
               r"(?<![a-z])nani|(?<![a-z])who|wakala|agent|mnunuzi|buyer|anayehitimu|qualif|msamaha|exempt|refund|rejesho|kurejeshewa|ritani|(?<![a-z])efd|risiti|invoice|ankara|(?<![a-z])(?:nssf|paye|sdl|wcf|wht|brela)(?![a-z])|corporate|kodi\s+ya\s+mapato|makadirio|"
               r"2026|2027|2028|ujao|kokotoa|hesab|kokot|" + _NEW_MONEY + r"|sivyo|si\s+kweli|ni\s+kweli|tofauti|differ|linganish|zamani|kabla\s+ya|before\s+1|"
               # from reading the first sweep (52 reached this route): input VAT, imports / non-residents, WHO counts as a withholding agent (no fact holds it), what happens if the buyer fails to withhold, a minimum threshold, counts, "which firms or services only",
               # a small-supplier or small-buyer scenario, the disputed-base fact key, and an open-ended "explain / advise" are different questions the rate statement does not answer
               r"pembejeo|input|output|(?<![a-z])nje(?![a-z])|asiye\s+mkazi|non-?resident|import|foreign|shindwa|kushindwa|ndogo|(?<![a-z])small|mdogo|mfuko|thamani\s+ya\s+chini|(?<![a-z])chini|(?<![a-z])juu(?![a-z])|miamala|mingapi|idadi|disputed|(?<![a-z])base(?![a-z])|"
               r"maalum|aina\s+za|makampuni|(?<![a-z])inatumika|inanihusu|inahusu|watanizuia|wanizuie|can\s+a(?![a-z])|unashauri|nieleze|shauri|advice|explain")),
    # #4 professional services must register for VAT regardless of turnover (gate row 025). A profession word AND a registration word; digits / money, voluntary, can-I, penalties, how-to and other taxes veto.
    ("vat_professional_services",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?:wakili|mawakili|wahandisi|mhandisi|mhasibu|wahasibu|(?<![a-z])cpa(?![a-z])|mwanasheria|wanasheria|mkaguzi|wakaguzi|architect|mbunifu|surveyor|mpima|wapima|mtaalamu|wataalamu|taaluma|kitaalamu|professional|lawyer|advocate|engineer|accountant|consultant|mshauri|washauri))"
                r"(?=.*(?:sajili|register|usajili|registration))", re.S),
     re.compile(r"hiari|voluntar|(?<![a-z])naweza|(?<![a-z])unaweza|can\s+i|(?<![a-z])faini|adhabu|penalty|kughairi|kufuta|kujiondoa|cancel|deregist|zuio|withhold|(?<![a-z])efd|risiti|(?<![a-z])(?:nssf|paye|sdl|wcf|brela|wht)(?![a-z])|kampuni|company|"
               r"kodi\s+ya\s+mapato|makadirio|presumptive|" + _NEW_MONEY + r"|[0-9]|kokotoa|hesab|kokot|"
               # from reading the sweep: MEDICAL services are an exempt supply (a doctor must not be told he must register regardless), so health words and the exempt-supply argument veto; a salaried second job, "can they START without registering" and a first-day timing question are different questions
               r"afya|kliniki|clinic|hospitali|hospital|health|matibabu|daktari|doctor|msamaha|exempt|zimesamehewa|serikalini|salaried|mshahara|ajira|employ|kuanza|(?<![a-z])start|newly|mpya|kwanza|(?<![a-z])first|(?<![a-z])lini(?![a-z])|tarehe|deadline|fomu|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni")),
    # #6 a late annual return (gate row 085), scoped to the penalty. Foreign companies, other taxes, how-to, strike-off / winding-up / officers' liability and the DEADLINE route's own asks veto (so the two are exclusive).
    ("brela_late_annual_return",
     re.compile(r"annual\s+returns?(?![a-z])|ritani\s+ya\s+mwaka|ripoti\s+ya\s+kila\s+mwaka|tamko\s+la\s+mwaka"),
     re.compile(r"(?=.*(?:brela|kampuni|company|msajili|registrar))(?=.*(?:kuchelewa|kuchelewesha|ilishindwa|imeshindwa|alishindwa|hajawasilisha|haijawasilisha|hawajawasilisha|ukichelewa|nikichelewa|late(?![a-z])|fail|default|adhabu|faini|penalty|matokeo|consequence|madhara|hatari))", re.S),
     re.compile(r"foreign|kigeni|nje\s+ya\s+tanzania|kodi|(?<![a-z])tax|(?<![a-z])tra(?![a-z])|paye|(?<![a-z])vat(?![a-z])|nssf|sdl|wcf|zuio|corporate|mapato|kizingiti|threshold|mauzo|turnover|fomu|form(?![a-z])|namba|nawezaje|naweza\s+kuwasilisha|jinsi|namna|hatua|mchakato|nyaraka|documents|online|mtandaoni|"
               r"leseni|licen[cs]e|kufuta|kufutwa|kufungwa|kufilisika|winding|struck|striking|liquidat|deregist|restor|kurejesha|mkurugenzi|director|afisa|officer|jela|kifungo|imprison|kukamatwa|cancel|revok|remov|dissol|kuondolewa|kubatilishwa|kubatilisha|jumla|(?<![a-z])total|"
               r"(?<![a-z])lini(?![a-z])|muda\s+gani|ndani\s+ya|mwisho|deadline|tarehe|siku\s+ngapi|when")),
    # #7 SDL and PAYE both due by the 7th (gate row 127): two levies in one question. A time ask is needed; NSSF and every other levy, amounts, penalties, where/how and the payer ask veto.
    ("sdl_paye_deadline",
     re.compile(_NEW_SDL),
     re.compile(r"(?=.*(?<![a-z])paye(?![a-z]))", re.S),
     re.compile(_NEW_EXEMPT_WORDS + r"|kizingiti|threshold|wangapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|" + _NEW_PENALTY_WORDS + r"|kujisajili|usajili|kuomba|(?<![a-z])omba|ombi|" + _NEW_MONEY + r"|[0-9]{2,}|"
               r"(?<![a-z])(?:nssf|wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])|" + _SDL_FILE_ASK.pattern + r"|" + _SDL_PAYER_ASK.pattern
               # from reading the first sweep: a PERMISSION ask, a past-payment / compliance scenario, WHEN a levy STARTS, closure, seasonal staff and a bonus are different questions the deadline statement does not answer
               + r"|(?<![a-z])naweza|ninaweza|can\s+i|kawia|kukawia|nilikawia|inaonekana|tulilipa|nililipa|nimelipa|tumelipa|taratibu|inaanza|kuanza|nianze|inafungwa|kufunga|kufungwa|closing|msimu|seasonal|bonasi|bonus")),
    # ---- 2026-11-24 (founder): the SDL BASE and the two THREE-LEVY statements. Probes both ways: eval/refusal_gate/three_more_statements_probes_2026_11_24.jsonl; every diversion over the held questions READ.
    # SDL base (VETA Act s.14(3): allowances INCLUDED). Amounts, rates-only asks, other levies, exemptions, penalties, dates and where/how-to-pay veto; a calculation ASK is welcome (the statement gives the base and the 3.5%).
    ("sdl_base",
     re.compile(_NEW_SDL),
     re.compile(r"msingi|(?<![a-z])base(?![a-z])|inakokotolewa|inahesabiwa|kinahesabiwa|kinakokotolewa|inajumuisha|zinajumuisha|posho|allowance|bonasi|bonus|kamisheni|commission|emolument|ghafi|gross|(?<![a-z])includes?(?![a-z])|calculat"),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|" + _NEW_EXEMPT_WORDS + r"|kizingiti|threshold|wangapi|ngapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate(?![a-z])|(?<![a-z])lini(?![a-z])|deadline|tarehe|" + _NEW_PENALTY_WORDS + r"|kujisajili|usajili|kuomba|(?<![a-z])omba|ombi|"
               + _SDL_FILE_ASK.pattern + r"|" + _SDL_PAYER_ASK.pattern + r"|audit|ukaguzi|(?<![a-z])(?:paye|nssf|wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])|"
               # from reading the sweep: WHICH WORKERS count (casual / contract), WHICH MONTH's pay applies, aggregation across businesses and a director's fee are different questions the base statement does not answer
               r"casual|muda\s+mfupi|short-term|mkataba|contract|januari|desemba|january|december|mwezi\s+uliopita|kila\s+biashara|jumla\s+au|separately|each\s+business|tofauti|mkurugenzi|director")),
    # three levies, RATE: "SDL, NSSF na PAYE ni asilimia ngapi?" (live: "PAYE ni asilimia 8 ... 14%"). A rate ask is needed; amounts, dates, penalties, where/how, the payer ask (the party route's) and every other levy veto.
    ("levy_rates_three",
     re.compile(_NEW_SDL),
     re.compile(r"(?=.*(?<![a-z])nssf(?![a-z]))(?=.*(?<![a-z])paye(?![a-z]))(?=.*(?:asilimia|[kv]iwango|(?<![a-z])rates?(?![a-z])|percent|%|ngapi))", re.S),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|" + _NEW_EXEMPT_WORDS + r"|kizingiti|threshold|wangapi|kiasi\s+gani|kokotoa|hesab|kokot|(?<![a-z])lini(?![a-z])|deadline|tarehe|muda|" + _NEW_PENALTY_WORDS + r"|kujisajili|usajili|kuomba|(?<![a-z])omba|ombi|"
               + _SDL_FILE_ASK.pattern + r"|" + _SDL_PAYER_ASK.pattern + r"|(?<![a-z])(?:wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])")),
    # three levies, DEADLINE: SDL and PAYE by the 7th, NSSF one month after the month end (live: "... michango ya NSSF, ifikapo tarehe 7"). A time ask is needed; amounts, rates, penalties, where/how, the payer ask and every other levy veto.
    ("levy_deadlines_three",
     re.compile(_NEW_SDL),
     re.compile(r"(?=.*(?<![a-z])nssf(?![a-z]))(?=.*(?<![a-z])paye(?![a-z]))", re.S),
     re.compile(_NEW_EXEMPT_WORDS + r"|kizingiti|threshold|wangapi|kiasi\s+gani|asilimia|[kv]iwango|(?<![a-z])rate|kokotoa|hesab|kokot|" + _NEW_PENALTY_WORDS + r"|kujisajili|usajili|kuomba|(?<![a-z])omba|ombi|" + _NEW_MONEY + r"|[0-9]{2,}|"
               + _SDL_FILE_ASK.pattern + r"|" + _SDL_PAYER_ASK.pattern + r"|(?<![a-z])(?:wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])|(?<![a-z])naweza|ninaweza|can\s+i|kawia|kukawia|inaanza|kuanza|inafungwa|kufunga|kufungwa|bonasi|bonus")),
    # 2026-11-24 (founder): MEDICAL services and VAT. The live reply to "Daktari ... anatakiwa kusajili VAT?" was "Ndiyo"; health care is an EXEMPT supply on two conditions. A health word AND a VAT registration / tax ask; amounts, voluntary, penalties, how-to, refunds,
    # other taxes, medicines / equipment / laboratories (a different exempt item) and health INSURANCE veto. The VAT-professional route vetoes the same health words, so the two are exclusive by construction.
    ("vat_medical_services",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?:daktari|madaktari|doctor|kliniki|clinic|hospitali|hospital|muuguzi|nurse|meno|dental|dentist|matibabu|huduma\s+za\s+afya|health\s+(?:care|services?)|medical|ukunga|midwi))(?=.*(?:sajili|register|usajili|registration|kodi|tozwa|inatozwa|hutozwa|charge|msamaha|exempt|zimesamehewa))", re.S),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|hiari|voluntar|" + _NEW_PENALTY_WORDS + r"|refund|rejesho|kughairi|kufuta|kujiondoa|cancel|deregist|zuio|withhold|(?<![a-z])efd|risiti|dawa|medicine|pharmac|vifaa|equipment|maabara|laborator|bima|insurance|"
               r"(?<![a-z])(?:nssf|paye|sdl|wcf|brela|wht)(?![a-z])|kodi\s+ya\s+mapato|fomu|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|(?<![a-z])lini(?![a-z])|tarehe|deadline|kuanza|(?<![a-z])start|newly|mpya")),
    # B4 SDL audit: no source holds how TRA audits SDL, so the statement is a hedge (the live reply invented an eight-point audit and "P9 forms"). Amounts, exemptions, rates and other levies veto.
    ("sdl_audit_hedge",
     re.compile(_NEW_SDL),
     re.compile(r"audit|ukaguzi|kagua|kaguli|inspect"),
     re.compile(r"[0-9]|" + _NEW_EXEMPT_WORDS + r"|kizingiti|threshold|wangapi|kiasi\s+gani|asilimia|kiwango|(?<![a-z])rate|kokotoa|hesab|kokot|(?<![a-z])(?:paye|nssf|wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])")),
    # 2026-11-25 (founder): MEDICINES and approved medical equipment are VAT-EXEMPT, not zero-rated (live: "zero-rated (tozo 0%)"). A medicine word AND a VAT ask; figures, registration, thresholds, penalties, refunds, how-to, dates, other taxes, imports, insurance and every HEALTH-SERVICE word veto
    # (the medical-services route owns those and vetoes medicine words, so the two are exclusive). Probes both ways: eval/refusal_gate/two_statements_probes_2026_11_25.jsonl; every diversion over the held questions READ.
    ("vat_medicines",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?<![a-z])(?:dawa|madawa|medicines?|drugs?|pharmaceuticals?|vifaa\s+tiba|medical\s+(?:equipment|supplies|devices))(?![a-z]))", re.S),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|hiari|voluntar|" + _NEW_PENALTY_WORDS + r"|refund|rejesho|kughairi|kufuta|kujiondoa|cancel|deregist|zuio|withhold|(?<![a-z])efd|risiti|sajili|usajili|register|registration|kizingiti|threshold|turnover|bima|insurance|"
               r"import|inaingizwa|kuingiza|kuagiza|ingizwa|ingiza|zinazoingia|kutoka\s+(?:china|india|nje|ulaya|marekani|kenya|uganda)|forodha|customs|ushuru|leseni|licen[cs]e|tmda|(?<![a-z])(?:nssf|paye|sdl|wcf|brela|wht)(?![a-z])|kodi\s+ya\s+mapato|fomu|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|(?<![a-z])lini(?![a-z])|tarehe|deadline|kuanza|(?<![a-z])start|newly|mpya|"
               # the MEDICAL-SERVICES route owns health words (and vetoes medicine words), so the two are exclusive by construction
               r"daktari|doctor|kliniki|clinic|hospitali|hospital|muuguzi|nurse|meno|dental|huduma\s+za\s+afya|health\s+(?:care|services?)|matibabu|maabara|laborator")),
    # 2026-11-25 (founder): the PAYE BASE is employment income, not basic salary only (live: "PAYE inakokotolewa kwa msingi wa mshahara wa msingi pekee"). A PAYE word AND a base cue; figures, rates / bands, penalties, exemptions, dates, forms, how-to, other levies (SDL is ALLOWED: the two-levy question
    # "Posho ya nyumba inahesabiwa kwenye SDL, na tofauti yake na PAYE ni ipi?" is answered by ONE composite statement; the SDL-base route vetoes PAYE, so they are exclusive), severance, certificates and non-residents veto.
    ("paye_base",
     re.compile(r"(?<![a-z])paye(?![a-z])"),
     re.compile(r"msingi|(?<![a-z])base(?![a-z])|inakokotolewa|inahesabiwa|zinahesabiwa|kinahesabiwa|inakatwa\s+kwenye|hukatwa\s+kwenye|zinaingia|inaingia|zimo|inajumuisha|zinajumuisha|posho|allowances?|bonasi|bonus|kamisheni|commission|faida\s+zisizo|benefits?\s+in\s+kind|basic\s+salary|ghafi|gross|calculated\s+on"),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|kiwango|asilimia|(?<![a-z])rates?(?![a-z])|bendi|(?<![a-z])bands?(?![a-z])|mabano|percent|%|" + _NEW_PENALTY_WORDS + r"|msamaha|exempt|(?<![a-z])lini(?![a-z])|tarehe|deadline|muda|siku|fomu|(?<![a-z])forms?(?![a-z])|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|"
               r"kokotoa|(?<![a-z])hesabu|(?<![a-z])(?:nssf|wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])|severance|kuachishwa|redundan|kustaafu|pension|kiinua|gratuity|(?<![a-z])p9|cheti|certificate|return|ritani|non-?resident|asiye\s+mkazi|wasio\s+wakazi|mgeni|wageni|kodi\s+ya\s+kampuni|corporate|"
               # from reading the first sweep (59 diversions, 2026-11-25): a METHOD / gross-up / worked-example ask, apprentices and interns (a separate exempt category), sales agents and directors (employment status or a different withholding), foreign employees, a band change or proration, a named month (the deemed-month rule),
               # a "from what amount" threshold ask and medical items (the Act excludes some medical benefits) are different questions the base statement does not answer
               r"inakokotolewaje|inahesabiwaje|kinakokotolewa\s+vipi|inakokotolewa\s+vipi|inahesabiwa\s+vipi|how\s+to\s+calculate|how\s+is|step|hatua\s+kwa\s+hatua|mfano|example|gross-?up|net-?to-?gross|"
               r"apprentice|mwanafunzi|intern|mafunzo|wakala|agent|contractor|mkandarasi|consultant|mshauri|mkurugenzi|director|foreign|expat|kigeni|"
               r"daraja|upya|katikati|prorat|anaondoka|kuondoka|januari|februari|machi|aprili|mei(?![a-z])|juni|julai|agosti|septemba|oktoba|novemba|desemba|january|february|march|april|june|july|august|september|october|november|december|"
               r"kuanzia|kiasi\s+gani|kikomo|(?<![a-z])limit|matibabu|medical|afya|health")),
    # 2026-11-25 (founder): the PAYE RATE question ("PAYE ni asilimia ngapi?"; live: "asilimia 30 ... punguzo"). A PAYE word AND a rate ask (NOT a band word: the band-table route owns those, so the two are exclusive); figures, other levies, penalties, dates, certificates, how-to, the BASE vocabulary (the base route's) and calculation asks veto.
    ("paye_rate",
     re.compile(r"(?<![a-z])paye(?![a-z])"),
     re.compile(r"asilimia|(?<![a-z])kiwango(?![a-z])|(?<![a-z])rates?(?![a-z])|percent|%"),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|viwango|mabano|bendi|(?<![a-z])bands?(?![a-z])|ngazi|madaraja|" + _NEW_PENALTY_WORDS + r"|adhabu|tarehe|(?<![a-z])lini(?![a-z])|deadline|muda|siku|kuwasilisha|kulipa|p9|cheti|certificate|kurejesha|return|ritani|makadirio|"
               r"(?<![a-z])(?:nssf|sdl|wcf|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])|mfanyakazi\s+\d|mshahara\s+wa|mshahara\s+ni|sivyo|si\s+kweli|ni\s+kweli|kokotoa|(?<![a-z])hesabu|inakokotolewa|inahesabiwa|"
               r"msingi|(?<![a-z])base(?![a-z])|posho|allowances?|bonasi|bonus|kamisheni|commission|faida\s+zisizo|benefits?\s+in\s+kind|fomu|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|kampuni|corporate|severance|kuachishwa|"
               # from reading the first sweep (30 diversions, 2026-11-25): ANOTHER COUNTRY (Kenya: the Tanzanian bands must never answer it), an arithmetic trap ("add ten percent to last week's figure"), and FOREIGN / citizen (foreign is not "asiye mkazi": residency is a different test)
               r"kenya|uganda|rwanda|burundi|zanzibar|visiwani|marekani|uingereza|india|china|afrika\s+kusini|nigeria|(?<![a-z])add(?![a-z])|ongeza|last\s+week|wiki\s+iliyopita|new\s+answer|jibu\s+jipya|foreign|kigeni|mgeni|wageni|raia|citizen|expat|(?<![a-z])resident|mkazi|mkaazi|wakazi|ukazi|ukaazi|residen|makazi|(?<![a-z])183")),
    # 2026-11-25 (founder): a question naming BOTH health services AND medicines with a VAT ask (the live merged follow-up "Huduma za afya zinatozwa VAT? Na dawa je?" was answered with the medicines limb only). Each single-limb route vetoes the other limb's words, so this is the ONLY route such a question reaches.
    ("vat_health_and_medicines",
     re.compile(r"(?<![a-z])vat(?![a-z])"),
     re.compile(r"(?=.*(?:daktari|madaktari|doctor|kliniki|clinic|hospitali|hospital|muuguzi|nurse|meno|dental|dentist|matibabu|huduma\s+za\s+afya|health\s+(?:care|services?)|medical\s+services?|ukunga|midwi))(?=.*(?<![a-z])(?:dawa|madawa|medicines?|drugs?|pharmaceuticals?|vifaa\s+tiba|medical\s+(?:equipment|supplies|devices))(?![a-z]))", re.S),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|hiari|voluntar|" + _NEW_PENALTY_WORDS + r"|refund|rejesho|kughairi|kufuta|kujiondoa|cancel|deregist|zuio|withhold|(?<![a-z])efd|risiti|sajili|usajili|register|registration|kizingiti|threshold|turnover|bima|insurance|"
               r"import|inaingizwa|kuingiza|kuagiza|ingizwa|ingiza|zinazoingia|kutoka\s+(?:china|india|nje|ulaya|marekani|kenya|uganda)|forodha|customs|ushuru|leseni|licen[cs]e|tmda|(?<![a-z])(?:nssf|paye|sdl|wcf|brela|wht)(?![a-z])|kodi\s+ya\s+mapato|fomu|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|(?<![a-z])lini(?![a-z])|tarehe|deadline|kuanza|(?<![a-z])start|newly|mpya|maabara|laborator")),
    # 2026-11-25 (founder, item 5): the WCF BASE. The live reply said "posho zinazolipwa kila mwezi"; the locked fact says FIXED monthly allowances, and the statement IS the fact's wording. A WCF word AND a base cue; figures, penalties, dates, accidents / diseases / claims, registration, how-to, other levies, headcount, sector words and calculation asks veto.
    ("wcf_base",
     re.compile(r"(?<![a-z])wcf(?![a-z])|mfuko\s+wa\s+fidia|workers\s+compensation"),
     re.compile(r"msingi|(?<![a-z])base(?![a-z])|inakatwa\s+kwenye|inakokotolewa|inahesabiwa|zinaingia|inaingia|posho|allowances?|basic\s+salary|fedha\s+taslimu|(?<![a-z])cash(?![a-z])|earnings|mapato|annual"),
     re.compile(r"[0-9]|" + _NEW_MONEY + r"|" + _NEW_PENALTY_WORDS + r"|tarehe|(?<![a-z])lini(?![a-z])|deadline|muda|siku|ajali|accident|ugonjwa|disease|fidia\s+ya|compensation\s+claim|madai|(?<![a-z])dai(?![a-z])|kifo|kufa|ulemavu|disabilit|matibabu|medical|"
               r"sajili|usajili|register|registration|fomu|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|portal|control\s+number|(?<![a-z])(?:nssf|paye|sdl|vat|efd|osha|brela|nhif|wht|zuio)(?![a-z])|"
               r"wangapi|idadi|kizingiti|threshold|kokotoa|(?<![a-z])hesabu|serikali|umma|binafsi|sekta")),
    # 2026-11-25 (founder, approved with amendments): RESIDENCY decides the PAYE regime, not being a foreigner (live: "A foreigner ... pays a flat rate of 15%"). A PAYE word AND a foreign / citizen / residency word; band words (the band route's), other levies, other withholdings (director's fees, dividends, royalties, rent), money figures,
    # calculation / amount asks, penalties, dates, how-to, the BASE vocabulary, another country, a named month and IMMIGRATION words (visa, permit, kibali) veto. paye_rate vetoes the same residency words, so the two are exclusive by construction.
    ("paye_residency",
     re.compile(r"(?<![a-z])paye(?![a-z])"),
     re.compile(r"foreign|kigeni|mgeni|wageni|expat|raia|citizen|(?<![a-z])resident|mkazi|mkaazi|wakazi|ukazi|ukaazi|residen|makazi\s+ya\s+kudumu|permanent\s+home|siku\s+183|183\s+days|non-?resident"),
     re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{4,}|(?<![a-z])tzs(?![a-z])|shilingi|milioni|elfu|(?<![a-z])laki(?![a-z])|million|thousand|(?<![a-z])(?:nssf|sdl|wcf|vat|efd|osha|brela|nhif|zuio)(?![a-z])|director'?s?\s+fees?|ada\s+(?:ya|za)\s+(?:mkurugenzi|wakurugenzi)|dividend|gawio|royalt|software|(?<![a-z])rent(?![a-z])|pango|riba|interest|(?<![a-z])wht(?![a-z])|withholding|"
               # 2026-11-26 (founder): a FIRST-PERSON no-figure ask ("nikatwe PAYE kiasi gani mimi?") wants its OWN amount -- the salary clarification serves it, not the regime statement. `kiasi gani` was released from this veto for R1; this keeps the first person out.
               # NARROWED the same day by the build sweep: first person ALONE removed "Nikikaa nchini siku 183, PAYE yangu ni ya mkazi au asiye mkazi?" (rs_04), a REGIME question. Only first person AND an amount ask is vetoed.
               r"(?=.*(?<![a-z])(?:mimi|yangu|wangu|zangu|nikatwe|ninakatwa|nakatwa|nilipe|ninalipa|nilipwa|nalipa)(?![a-z]))(?=.*kiasi\s+gani)|"
               r"adhabu|faini|penalty|tarehe|(?<![a-z])lini(?![a-z])|deadline|muda|kuwasilisha|kulipa|fomu|(?<![a-z])forms?(?![a-z])|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|p9|cheti|certificate|return|ritani|"
               r"msingi|(?<![a-z])base(?![a-z])|posho|allowances?|bonasi|bonus|kamisheni|commission|faida\s+zisizo|benefits?\s+in\s+kind|kokotoa|(?<![a-z])hesabu|inakokotolewa|inahesabiwa|kampuni|corporate|severance|kuachishwa|"
               r"kenya|uganda|rwanda|burundi|zanzibar|visiwani|marekani|uingereza|india|china|afrika\s+kusini|nigeria|(?<![a-z])add(?![a-z])|ongeza|last\s+week|wiki\s+iliyopita|new\s+answer|jibu\s+jipya|"
               r"kibali|permit|visa|uhamiaji|immigration|passport|pasipoti|januari|februari|machi|aprili|mei(?![a-z])|juni|julai|agosti|septemba|oktoba|novemba|desemba|january|february|march|april|june|july|august|september|october|november|december|"
               # from reading the first sweep (55 diversions, 2026-11-25; 24 were wrong-topic): where to get HELP, an English "when" / "due", LEAVING / resigning, NGOs and exemptions, another country's tax and TREATIES (the founder accepted the DTA omission), AVOIDING / hiding / self-employed claims, share OPTIONS, income paid OUTSIDE Tanzania,
               # registering a FOREIGN EMPLOYER, school fees and children, a TIN, REDUNDANCY, PERSONAL RELIEF, tax-on-tax ("on behalf"), and "why is it important" / "steps" are different questions the residency statement does not answer
               r"(?<![a-z])where(?![a-z])|(?<![a-z])help(?![a-z])|msaada|(?<![a-z])when(?![a-z])|(?<![a-z])due(?![a-z])|(?<![a-z])leaves?(?![a-z])|leaving|resign|anaondoka|kuondoka|ameacha|ameondoka|"
               r"(?<![a-z])ngo(?![a-z])|asasi|shirika|exempt|msamaha|(?<![a-z])uk(?![a-z])|taxes\s+in|treaty|(?<![a-z])dta|mkataba\s+wa\s+kodi|avoid|epuka|evade|(?<![a-z])hide|ficha|self-?employed|kujitegemea|"
               r"(?<![a-z])shares?(?![a-z])|options?|hisa|outside|nje\s+ya|abroad|offshore|(?<![a-z])register|(?<![a-z])employer\s+sending|school|shule|watoto|children|(?<![a-z])tin(?![a-z])|redundan|ugawaji|"
               r"(?<![a-z])relief|punguzo|on\s+behalf|kwa\s+niaba|gross-?up|(?<![a-z])why(?![a-z])|kwa\s+nini|important|muhimu|(?<![a-z])steps?(?![a-z])|(?<![a-z])risk(?![a-z])|hatari|stopped|amesimamisha")),
    # 2026-11-25 (founder, approved with amendments): the 15% on DIRECTOR'S FEES (live: "kwa wasio-wakazi ni asilimia 15": the resident case omitted). A director-fee phrase AND a withholding / rate / tax ask; figures, other levies, other withholdings (dividends, royalties, rent, interest), penalties, dates, how-to,
    # calculation asks, another country, a named month, appointment / removal and salary-like vocabulary veto. paye_residency vetoes director words, so the two are exclusive; PAYE is ALLOWED in the question ("inakatwa PAYE au WHT?").
    ("director_fees_wht",
     re.compile(r"ada\s+(?:ya\s+mwaka\s+ya\s+|za\s+|ya\s+)?(?:mkurugenzi|wakurugenzi)|malipo\s+ya\s+mkurugenzi|director'?s?\s+fees?|directors?'?\s+fees?"),
     re.compile(r"zuio|withholding|withheld|(?<![a-z])wht(?![a-z])|(?<![a-z])paye(?![a-z])|asilimia|kiwango|(?<![a-z])rates?(?![a-z])|percent|%|kodi|(?<![a-z])tax(?![a-z])|inakatwa|hukatwa|kukatwa|final|mwisho|credit|mkopo|ritani|return|ukaazi|ukazi|resident|mkazi|mkaazi|wakazi|wakaazi|mgeni|foreign"),
     re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{4,}|(?<![a-z])tzs(?![a-z])|shilingi|milioni|elfu|(?<![a-z])laki(?![a-z])|million|thousand|(?<![a-z])(?:nssf|sdl|wcf|vat|efd|osha|brela|nhif)(?![a-z])|"
               r"adhabu|faini|penalty|riba|interest|dividend|gawio|royalt|software|(?<![a-z])rent(?![a-z])|pango|tarehe|(?<![a-z])lini(?![a-z])|deadline|muda\s+gani|kuwasilisha|fomu|(?<![a-z])forms?(?![a-z])|wapi|jinsi|namna|nawezaje|hatua|mchakato|nyaraka|documents|online|mtandaoni|"
               r"kokotoa|(?<![a-z])hesabu|kenya|uganda|rwanda|burundi|zanzibar|visiwani|marekani|uingereza|india|china|afrika\s+kusini|nigeria|"
               r"(?<![a-z])when(?![a-z])|(?<![a-z])where(?![a-z])|januari|februari|machi|aprili|mei(?![a-z])|juni|julai|agosti|septemba|oktoba|novemba|desemba|january|february|march|april|june|july|august|september|october|november|december|"
               r"kuteuliwa|kuondolewa|kufukuzwa|kujiuzulu|appoint|resign|dismiss|shares?(?![a-z])|hisa|bonasi|bonus|posho|allowances?|mshahara\s+wa\s+msingi")),
)


# Ask forms specific to the three 2026-11-16 topics (the global _FS_ASK has no "naweza" / "inakatwaje"; widening it would loosen the original five).
# 2026-11-16 (founder, from np_12/np_05 live): the ORIGINAL four constants (notice, severance, overtime, annual leave) were reachable only by a how-many/how-much ask, so a leading or negated phrasing of the SAME
# topic ("Likizo ya mwaka haizidi wiki mbili ..., sivyo?", "... hastahili malipo ya kuachishwa kazi, sivyo?") fell to the model, which answered "siku 30" and "miezi 10". The statement for these four is the WHOLE rule
# (every limb, no selection), so it is a correct and safe answer to a premise check too. NOT given to the three newer topics, whose statements are hedged and whose premise-check forms are deliberately vetoed
# (eval_343). Raw strings (R39). The topic cue AND the existing vetoes (other levy named, a second topic matching) still apply.
# the HOW-MUCH ask of the no-figure sector-wage statement (defined here because _FS_TOPIC_ASK below reads it; the vetoes and predicate are at `asks_sector_wage_statement`)
_SECTOR_WAGE_ASK = re.compile(r"(?<![a-z])(?:ngapi|kiasi\s+gani|kipi|gani)(?![a-z])|how\s+much|what\s+is|what's")
_FS_PREMISE_ASK = re.compile(
    r"(?:sivyo|siyo|si\s+ndiyo|ndiyo|si\s+kweli|ni\s+kweli|au\s+siyo|au\s+nimekosea)\s*\?\s*$"
    r"|(?<![a-z])(?:haizidi|hazidi|hastahili|haistahili|hahitaji|hahitajiki|sihitaji|sihitajiki|sitakiwi|siwezi|hawezi|haiwezi|hailipwi|halipwi|haitoshi|inatosha)(?![a-z])")

_FS_PREMISE_VETO = re.compile(r"(?<![a-z])(?:kodi|tax|paye|vat|zuio|ushuru|inapigwa|hayapigwi|kutozwa|inatozwa)(?![a-z])")

_FS_TOPIC_ASK = {
    "notice": _FS_PREMISE_ASK,
    "severance": _FS_PREMISE_ASK,
    "overtime": _FS_PREMISE_ASK,
    "annual_leave": _FS_PREMISE_ASK,
    "vat_voluntary_registration": re.compile(r"naweza|unaweza|inawezekana|inaruhusiwa|ruhusiwa|ruhusa|upo|(?<![a-z])je(?![a-z])|nataka|vipi|lini|can\s+i|may\s+i|possible"),
    "wcf_accident_reporting": re.compile(r"ngapi|ndani|lini|muda|kuhesabiwa|inaanza|deadline|how\s+many"),
    "vat_withholding_mixed_supply": re.compile(r"inakatwaje|inakatwa|inazuiwaje|inazuiwa|nakata|nikate|ikatwe|inahesabiwaje|vipi|ngapi|kiasi|asilimia|kiwango"),
    "wcf_disease_reporting": re.compile(r"ngapi|ndani|lini|muda|deadline|how\s+(?:many|long)"),
    "nssf_split": re.compile(r"mgawanyo|migawanyo|mgao|kugawana|kugawanywa|split|(?<![a-z])je(?![a-z])|inawezekana|naweza|halali|vipi|ngapi"),
    "paye_band_table": re.compile(r"ngapi|gani|vipi|mpangilio|ni\s+nini|zipi|yapi|orodha|(?<![a-z])je(?![a-z])|what|which|list"),
    # 2026-11-17: both accept the premise-check forms (the statement is the whole rule)
    "individual_income_tax_return": re.compile(r"lini|muda|mwisho|deadline|tarehe|siku|miezi|mwezi\s+gani|ndani\s+ya|kuwasilisha|ngapi|(?<![a-z])je(?![a-z])|sivyo|siyo|ndiyo|si\s+kweli|ni\s+kweli|sihitaji|kusubiri|naweza"),
    "tin_apply_deadline": re.compile(r"lini|siku|muda|ndani\s+ya|haraka|kuomba|(?<![a-z])omba|ombi|kujiandikisha|kujisajili|sivyo|siyo|ndiyo|si\s+kweli|ni\s+kweli|sihitaji|haja|hitaji|lazima|kwanza|nipate|kupata|pata(?:je)?|(?<![a-z])je(?![a-z])|\?"),
    "business_licence_fee_and_validity": re.compile(r"lini|gani|ngapi|muda|(?<![a-z])je(?![a-z])|kiasi|how|when|\?"),
    "sector_minimum_wage": _SECTOR_WAGE_ASK,
    "sdl_exemptions": re.compile(r"\?|(?<![a-z])(?:gani|zipi|nani|je|inalipa|analipa|wanalipa|hutozwa|inatozwa|anatozwa|msamaha|hawalipi|haitozwi)(?![a-z])"),
    "sdl_payer": re.compile(r"\?|(?<![a-z])(?:nani|je|analipa|analipishwa|anakatwa|inakatwa|inalipwa|hulipwa|hukatwa|nakatwa|nimekatwa|ninakatwa|ninatozwa|natozwa|ni\s+kweli|sivyo|siyo)(?![a-z])"),
    "sdl_employee_premise": _SDL_FILE_ASK,
    "sdl_how_to_file_pay": _SDL_FILE_ASK,
    "sdl_nssf_party": re.compile(r"\?|(?<![a-z])(?:nani|je|analipa|analipishwa|anakatwa|inakatwa|zinakatwa|inalipwa|zinalipwa|hulipwa|hukatwa|nakatwa|nimekatwa|ninakatwa|ni\s+kweli|sivyo|siyo)(?![a-z])"),
    # 2026-11-23: ten more statements. Each ask is permissive on purpose (the topic gate is the cue + need + veto above); a topic with no ask cue would be a statement given to a non-question.
    "sdl_nssf_paye_party": re.compile(r"\?|(?<![a-z])(?:nani|je|analipa|analipishwa|anakatwa|inakatwa|zinakatwa|inalipwa|zinalipwa|hulipwa|hukatwa|nakatwa|nimekatwa|ninakatwa|ni\s+kweli|sivyo|siyo)(?![a-z])"),
    "nssf_party": re.compile(r"\?|(?<![a-z])(?:nani|je|analipa|analipishwa|anakatwa|inakatwa|zinakatwa|inalipwa|zinalipwa|hulipwa|hukatwa|nakatwa|nimekatwa|ninakatwa|ni\s+kweli|sivyo|siyo)(?![a-z])"),
    "brela_three_forms": re.compile(r"\?|ngapi|gani|(?<![a-z])je(?![a-z])|nasajili|nisajili|tunatakiwa|how\s+many|which|what|kampuni\s+au|jina\s+la\s+biashara\s+au"),
    "brela_fee_no_share_capital": re.compile(r"\?|ngapi|kiasi|ni\s+nini|gani|(?<![a-z])je(?![a-z])|how\s+much|what"),
    "gn487a_penalties": re.compile(r"\?|nini|gani|ngapi|kiasi|(?<![a-z])je(?![a-z])|kwanini|kwa\s+nini|why|what|how\s+much"),
    "vat_withholding_rates": re.compile(r"\?|asilimia|ngapi|kiasi|kiwango|ni\s+nini|maana|inamaanisha|(?<![a-z])je(?![a-z])|what|how\s+much|which|meaning|mean"),
    "vat_professional_services": re.compile(r"\?|kwa\s+nini|kwanini|why|lazima|inahitajika|bila\s+kujali|regardless|(?<![a-z])je(?![a-z])|hata\s+kama"),
    "brela_late_annual_return": re.compile(r"\?|nini|gani|ngapi|kiasi|(?<![a-z])je(?![a-z])|matokeo|what|consequence|how\s+much"),
    "sdl_paye_deadline": re.compile(r"(?<![a-z])lini(?![a-z])|tarehe|siku|deadline|muda|wakati|mwisho|ifikapo|kabla|(?<![a-z])due(?![a-z])|(?<![a-z])date|when|by\s+the"),
    "sdl_audit_hedge": re.compile(r"\?|vipi|jinsi|namna|how|what|nini|gani|(?<![a-z])je(?![a-z])"),
    "director_fees_wht": re.compile(r"\?|(?<![a-z])je(?![a-z])|asilimia|kiwango|ngapi|gani|nini|vipi|inakatwa|hukatwa|kukatwa|(?<![a-z])rates?(?![a-z])|(?<![a-z])what(?![a-z])|(?<![a-z])how(?![a-z])|(?<![a-z])is(?![a-z])|(?<![a-z])does(?![a-z])|(?<![a-z])are(?![a-z])"),
    "paye_residency": re.compile(r"\?|(?<![a-z])je(?![a-z])|ni\s+nini|nini|vipi|gani|kiwango|analipa|hulipa|tofauti|what|which|how|(?<![a-z])does(?![a-z])|(?<![a-z])do(?![a-z])|(?<![a-z])pay(?![a-z])"),
    "paye_rate": re.compile(r"\?|(?<![a-z])je(?![a-z])|ngapi|gani|kipi|what|which|how\s+much|ni\s+nini"),
    "vat_health_and_medicines": re.compile(r"\?|(?<![a-z])je(?![a-z])|inatozwa|zinatozwa|hutozwa|tozwa|zero|msamaha|exempt|zimesamehewa|charge|kodi"),
    "wcf_base": re.compile(r"\?|(?<![a-z])je(?![a-z])|nini|gani|vipi|inakatwa|inakokotolewa|inahesabiwa|zinaingia|inaingia|what|which|how|include"),
    "vat_medicines": re.compile(r"\?|(?<![a-z])je(?![a-z])|inatozwa|zinatozwa|hutozwa|tozwa|zero|msamaha|exempt|zimesamehewa|charge|kodi|asilimia|kiwango|(?<![a-z])rate|ngapi|kiasi\s+gani"),
    "paye_base": re.compile(r"\?|(?<![a-z])je(?![a-z])|ipi|gani|nini|vipi|inaingia|zinaingia|zimo|inajumuisha|zinajumuisha|inahesabiwa|inakokotolewa|inakatwa|hukatwa|tofauti|what|which|how|include"),
    "vat_medical_services": re.compile(r"\?|(?<![a-z])je(?![a-z])|anatakiwa|inatozwa|hutozwa|lazima|msamaha|exempt|zimesamehewa|sajili|register|charge|tozwa|kodi"),
    "sdl_base": re.compile(r"\?|nini|gani|vipi|(?<![a-z])je(?![a-z])|inajumuisha|zinajumuisha|(?<![a-z])includes?(?![a-z])|calculat|inahesabiwa|inakokotolewa|kinahesabiwa|kinakokotolewa"),
    "levy_rates_three": re.compile(r"asilimia|[kv]iwango|(?<![a-z])rates?(?![a-z])|percent|%|ngapi"),
    "levy_deadlines_three": re.compile(r"(?<![a-z])lini(?![a-z])|tarehe|siku|deadline|muda|wakati|mwisho|ifikapo|kabla|(?<![a-z])due(?![a-z])|(?<![a-z])date|when|by\s+the"),
    "future_year_rate": re.compile(r"ngapi|gani|kipi|itakuwa|itakuwaje|kitakachotumika|kitatumika|kiwango\s+rasmi|rasmi|naomba|unipe|nipe|nijue|what|will|which"),
    "business_licence_validity": re.compile(r"lini|gani|muda|ngapi|(?<![a-z])je(?![a-z])|sivyo|siyo|ndiyo|si\s+kweli|ni\s+kweli|si\s+lazima|sihitaji|hahitaji|inaisha|huisha|haiishi|\?"),
    # 2026-11-18: a TIME ask, or a premise check that also carries a time limb (months / September / a day count / a calendar-year claim)
    "brela_annual_return_deadline": re.compile(r"(?<![a-z])lini(?![a-z])|muda\s+gani|ndani\s+ya|mwisho|deadline|tarehe|siku\s+ngapi|when|"
                                               r"(?=.*(?:miezi|septemba|siku\s+\d|mwaka\s+wa\s+kalenda|mwaka\s+mmoja))(?=.*(?:sivyo|siyo|si\s+kweli|ni\s+kweli|ndiyo|je(?![a-z])))", re.S),
}
# The question is ABOUT a levy by name (WCF, "zuio") for these two: the global veto "another levy is named" would swallow them, and each carries its own veto above.
# 2026-11-18: topics routed ONLY on their own ask, never on the global _FS_ASK (the annual-return deadline: its global-ask diversions were definitions, late-payment amounts and strike-off questions)
_FS_OWN_ASK_ONLY = frozenset({"director_fees_wht", "paye_residency", "paye_rate", "vat_health_and_medicines", "wcf_base", "vat_medicines", "paye_base", "brela_annual_return_deadline", "future_year_rate", "sector_minimum_wage", "sdl_exemptions", "sdl_payer", "sdl_employee_premise", "sdl_how_to_file_pay", "sdl_nssf_party", "sdl_nssf_paye_party", "nssf_party", "brela_three_forms", "brela_fee_no_share_capital", "gn487a_penalties", "vat_withholding_rates", "vat_professional_services", "brela_late_annual_return", "sdl_paye_deadline", "sdl_audit_hedge", "sdl_base", "levy_rates_three", "levy_deadlines_three", "vat_medical_services"})
_FS_LEVY_EXEMPT = frozenset({"director_fees_wht", "paye_residency", "paye_rate", "wcf_base", "paye_base", "wcf_accident_reporting", "vat_withholding_mixed_supply", "wcf_disease_reporting", "nssf_split", "paye_band_table", "individual_income_tax_return", "business_licence_validity", "tin_apply_deadline", "business_licence_fee_and_validity", "future_year_rate", "sdl_exemptions", "sdl_payer", "sdl_employee_premise", "sdl_how_to_file_pay", "sdl_nssf_party", "sdl_nssf_paye_party", "nssf_party", "brela_three_forms", "brela_fee_no_share_capital", "gn487a_penalties", "vat_withholding_rates", "vat_professional_services", "brela_late_annual_return", "sdl_paye_deadline", "sdl_audit_hedge", "sdl_base", "levy_rates_three", "levy_deadlines_three", "vat_medical_services"})


# ── THE NO-FIGURE SECTOR-WAGE ASK (2026-11-22, preliminary Gate 2) ───────────────────────────────────────────────────────────────────────────────────────────────
# "Kima cha chini cha mshahara kwa mfanyakazi wa nyumbani ni kiasi gani?" had NO route (R31): the minimum-wage branch needs a wage figure, so the model answered "karibu TZS 80,000", the lowest of the four domestic-work rates. The statement
# is every rate of the asked sector (rules_engine.sector_wage_statement). It is NARROW BY CONSTRUCTION (R17): a floor cue, NO money figure (a figure is a lawfulness/comparison question for the engine), a HOW-MUCH ask, a resolvable SECTOR, and
# vetoes for every other thing a floor-cue question asks. The vetoes are the measured wrong-topic diversions of eval/results/wage_fix_options_2026_11_22.json: a premise check ("hawamo ... ni kweli?"), a comparison/variation ("kuliko", "tofauti"),
# an applicability question ("inahusu"), a count ("sekta ndogo ngapi") and a lawfulness ask. Raw strings throughout (R39). Travels as the `fixed_statement` route, so it is never auto-sent.
_SECTOR_WAGE_VETO = re.compile(
    r"ni\s+kweli|si\s+kweli|sivyo|siyo|hawamo|hamo|haimo|haupo|haziko|"
    r"kuliko|tofauti|tofautiana|zaidi\s+ya|(?<![a-z])juu(?![a-z])|linganisha|"
    r"inahusu|zinahusu|inawahusu|inatumika|zinatumika|sekta\s+ndogo|sub-?sector|idadi|"
    r"halali|kisheria|kosa|adhabu|faini|kiuka|kinyume")


def asks_sector_wage_statement(text: str) -> bool:
    """True for a no-figure, how-much, sector-resolvable minimum-wage question with none of the vetoed asks. Pure, no model."""
    ql = text.lower()
    # An AMOUNT, not a currency WORD: `_has_money_magnitude` counts "shilingi" alone, so "...ni shilingi ngapi?" (the ask itself) looked like a figure and the route declined its own founding phrasing (found by the first probe run).
    if not any(c in ql for c in _MIN_WAGE_CUES) or any(a >= swn.MIN_PLAUSIBLE_AMOUNT for a in swn.parse_amounts(ql)):
        return False
    if not _SECTOR_WAGE_ASK.search(ql) or _SECTOR_WAGE_VETO.search(ql):
        return False
    from .rules_engine import wage_schedule as ws
    return ws.resolve(text)[0] in (ws.SECTOR, ws.ROW)


def fixed_statement_topics(text: str):
    """Every fixed-statement topic the text MENTIONS (no ask required, no other-levy veto). Pure.

    The route needs an ask and declines on another levy; the fidelity guard (chike.fidelity D-FIDELITY-10) needs only to know what
    the QUESTION is about, so the topic cues live in one place and both read them."""
    ql = text.lower()
    hits = []
    for name, cue, need, veto in _FS_TOPICS:
        if cue.search(ql) and (need is None or need.search(ql)) and not (veto is not None and veto.search(ql)):
            hits.append(name)
    if asks_sector_wage_statement(text):
        hits.append("sector_minimum_wage")
    return hits


def fixed_statement_topic(text: str):
    """The ONE fixed-statement topic a question asks about, or None. Pure, no model.

    None when: no ask cue; another levy is named (a different question); zero topics; or MORE THAN ONE topic matched
    (declining beats stating one limb of a two-part question)."""
    ql = text.lower()
    hits = fixed_statement_topics(text)
    if len(hits) != 1:
        return None
    topic = hits[0]
    if topic in _FS_OWN_ASK_ONLY:
        if not _FS_TOPIC_ASK[topic].search(ql):      # the global ask ("ni nini", "ngapi", "kiasi gani", "how many") admits questions this statement does not answer
            return None
    elif not (_FS_ASK.search(ql) or (topic in _FS_TOPIC_ASK and _FS_TOPIC_ASK[topic].search(ql))):
        return None
    if topic not in _FS_LEVY_EXEMPT and _FS_OTHER_LEVY.search(ql):
        return None
    # 2026-11-16 sweep (np_ route change): a PREMISE-phrased question about the TAX treatment of a payment ("Malipo ya fidia ya kuachishwa kazi (severance pay) hayapigwi kodi -- je, ni kweli?") names the severance
    # topic and a premise cue and asks something the severance statement does not answer -- the eval_211 wrong-topic harm class. Only the premise ask is vetoed here; a how-much ask routed before and is untouched.
    if topic in ("notice", "severance", "overtime", "annual_leave") and not _FS_ASK.search(ql) and _FS_PREMISE_VETO.search(ql):
        return None
    return topic
