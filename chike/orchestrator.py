"""Orchestrator — the shared pipeline skeleton that turns a user question into a reply.

Pipeline shape (this module proves the *shape* and the dependency-injection pattern;
several stages are deliberately thin stubs until their own build items land):

    classify (out-of-scope check)
      -> decompose (multi-part question splitting)
        -> for each sub-question:
            route -> fact-lookup path OR compute path
              fact-lookup: retrieve facts   (STUB retriever — wire real RAG later)
              compute:     call rules_engine (COMPLETE — already built and tested)
            -> generate reply via a ModelBackend (FakeBackend in tests)
            -> validate                       (STUB — fidelity check is a later item)
          -> merge sub-answers into the final reply

Dependency injection is the whole point: the orchestrator is handed a ModelBackend
at construction, so tests inject FakeBackend (no network, no GPU) and production
wires in LocalAdapter or FrontierAPI. Nothing here imports a model directly.

Design invariant carried from the rules engine: arithmetic is NEVER trusted to the
language model. The compute path's authoritative figure is the deterministic
ComputationResult.working, which is carried on the SubAnswer and rendered verbatim
into the final reply — the model only supplies Swahili persona around it.
"""

import re
import dataclasses
from dataclasses import dataclass
from typing import Callable, Optional, Sequence

from . import rules_engine
from . import swahili_numbers as swn
from .rules_engine import rent_wht as _rent_wht_mod
from .rules_engine import premise, rates
from .rules_engine.results import ComputationResult
from .model_abstraction import ModelBackend
from .extraction import SlotExtractor, REQUIRED_FIELDS, APPLICABILITY_REQUIRED_FIELDS
from .retrieval import retrieve as default_retrieve
from . import prompting
from . import generation_cleanup
from . import decomposition
from . import routing
from . import classification
from . import clarification
from . import fidelity
from . import think_guard
from . import coverage
from . import locality
from . import typo_repair

# --- Stage-level configuration ---------------------------------------------

# The OOC refusal a user actually receives. Delegated to chike.classification so it is the
# SAME text production (modal_app.py) and the gate (kaggle/eval.py) emit — this module used
# to carry its own terser string, which the refusal gate could not catch (both match
# refusal_phrases) but which would have regressed every refused user on wiring. See the
# REFUSAL_TEXT comment in chike/classification.py.
REFUSAL_TEXT = classification.REFUSAL_TEXT

# Legacy internal marker. Clarifications no longer RENDER this sentinel — they render real
# Swahili copy from chike.clarification, and callers detect a clarification via the structured
# SubAnswer.needs_clarification flag / Reply.needs_clarification (not a magic string in the
# text). Kept defined only for backward-compatible imports; do not use it for detection.
CLARIFICATION_PENDING = "<CLARIFICATION_NEEDED>"


@dataclass(frozen=True)
class SubQuestion:
    """One atomic question after decomposition, with its routing decision.

    `kind` is 'compute' or 'fact'. For 'compute', `computation_type` names the
    rules_engine calculation; the field VALUES are resolved later by the slot
    extractor, not stored here.
    """

    text: str
    kind: str                                   # 'compute' | 'fact'
    computation_type: Optional[str] = None


@dataclass(frozen=True)
class SubAnswer:
    """The answer to one sub-question.

    `text` is the model's Swahili reply (post-clean). `raw_text` is the model's
    generation BEFORE clean_reply ran — kept so a future clean_reply change can be
    rescored offline against saved data instead of forcing a fresh GPU run. Empty
    until the validate/clean stage populates it (clarification/refusal paths never
    call the model, so their raw_text stays ""). `computation` is the authoritative
    deterministic result when this went down the compute path (None otherwise) —
    it, not the model text, is the source of truth for any number.
    """

    sub_question: SubQuestion
    text: str
    raw_text: str = ""
    facts: tuple = ()
    computation: Optional[ComputationResult] = None
    needs_clarification: bool = False
    # Set when the coverage gate refused this part: the corpus holds no facts on its topic, so
    # no model call was made. Structured rather than inferred from the text, because a
    # transcript review needs to count these without string-matching Swahili copy.
    coverage_refused: bool = False
    # Which fidelity guard acted on this part: "" (none) | "blanked" (a model body deleted, the engine's working kept)
    # | "replaced" (a model body replaced by guard copy). Bookkeeping only -- never changes the text. The review
    # timeout (2026-11-13) refuses to auto-send anything a guard touched.
    guard: str = ""


@dataclass(frozen=True)
class Reply:
    """Final orchestrator output for one user question."""

    question: str
    in_scope: bool
    refused: bool
    text: str
    raw_text: str = ""
    sub_answers: tuple = ()
    needs_clarification: bool = False           # any sub-answer asked to clarify (never-guess)
    # HOW MANY TIMES THE MODEL WAS CALLED to produce this reply (generation AND slot-extraction fallback). None =
    # unknown (an externally supplied extractor cannot be counted). ZERO means no model-written word is in the reply.
    # FAIL-CLOSED CONSUMER: the review timeout auto-sends only on an explicit 0; None, missing or >0 never does.
    model_calls: Optional[int] = None


_LEVY_TYPES = ("sdl", "paye", "nssf", "wcf")


class _CountingBackend:
    """Delegates to the real backend and counts `generate`/`generate_raw` into the owning orchestrator."""

    def __init__(self, inner, owner):
        self._inner = inner
        self._owner = owner

    def generate(self, *a, **k):
        self._owner._model_calls += 1
        return self._inner.generate(*a, **k)

    def __getattr__(self, name):
        return getattr(self._inner, name)


class Orchestrator:
    """Runs the classify -> decompose -> route -> generate -> validate -> merge pipeline.

    Args:
        backend: the injected ModelBackend. Tests pass FakeBackend; production
            passes LocalAdapter or FrontierAPI. This is the entire reason the
            model abstraction layer (item 1) exists.
        retriever: fact-lookup — callable(question) -> sequence of fact strings.
            Defaults to the real v15 RAG retrieval (chike.retrieval.retrieve, e5-base
            + the 210-fact index). Tests inject a stub the same way they inject
            FakeBackend; dependency injection is preserved.
        ooc_phrases: out-of-scope markers for the classifier stub.
        gen_params: generation params forwarded to backend.generate().
    """

    def __init__(
        self,
        backend: ModelBackend,
        retriever: Optional[Callable[[str], Sequence[str]]] = None,
        ooc_phrases: Optional[Sequence[str]] = None,
        in_scope_phrases: Optional[Sequence[str]] = None,
        gen_params: Optional[dict] = None,
        extractor: Optional[SlotExtractor] = None,
        system_prompt: Optional[str] = None,
        coverage_gate: bool = False,
        locality_guard: bool = False,
    ):
        self.backend = backend
        # THE COVERAGE GATE IS OFF BY DEFAULT AND MUST STAY OFF UNTIL ITS SIGNAL IMPROVES.
        #
        # Measured 2026-08-23 on the held-out probe set frozen before the gate existed
        # (eval/results/coverage_gate_shipped.json): of 21 realistic questions about topics the
        # corpus DOES hold, it refuses 15 and passes only 2 for the right reason. The same
        # mechanism costs 8 false refusals across 411 corpus questions — 1.9% — because the
        # gate corpora were authored from the same source families as the facts and share their
        # vocabulary. **The 1.9% was a fit; the held-out number is the measurement.**
        #
        # The gate's SHAPE is sound and worth keeping: per-part, fact-path only, no similarity
        # score, a constant comparison in R19's sense, and a refusal that routes the user to the
        # right authority. What fails is the SIGNAL — a hand-authored cue list cannot cover
        # paraphrase space, which is the three-axes problem at corpus scale.
        #
        # With the flag off, every path below is byte-identical to the pre-gate orchestrator.
        self.coverage_gate = coverage_gate
        # LOCALITY + COVERAGE guard on the fact path (chike/locality.py, founder 2026-12-02). Default OFF so every existing caller is byte-identical; production turns it on (modal_app.py).
        self.locality_guard = locality_guard
        # Default to the real v15 retrieval; an injected retriever overrides it.
        self.retriever = retriever if retriever is not None else default_retrieve
        # OOC classifier phrase lists: default to the production set resolved from
        # chike_config.json via the shared chike.classification module (R11/R12 parity —
        # the 53 ooc / 24 in_scope union, no longer an 8-phrase stub). Either list can be
        # overridden for tests; a partial override still fills the other from config.
        if ooc_phrases is None or in_scope_phrases is None:
            # CONTAINER-PATH-1 (2026-08-09): load_local_config() reads a REPO-RELATIVE path and
            # fails SOFT to {}. Inside the Modal image that path does not exist, so defaulting
            # here would silently yield the hardcoded-only list — 39 OOC phrases instead of
            # 107, dropping the entire SAFETY-1 audit and reopening a launch-blocking Gate-2
            # leak. Refuse to default from a config that could not be read: a caller on a
            # serving path must pass the phrase lists explicitly from ITS OWN loaded config.
            _cfg = classification.load_local_config()
            if not _cfg:
                raise RuntimeError(
                    "cannot default ooc_phrases/in_scope_phrases: "
                    f"{classification._LOCAL_CONFIG_PATH} is unreadable, so resolve_phrases() "
                    "would silently return the hardcoded-only list and drop every "
                    "config-only phrase (107 -> 39, the whole SAFETY-1 audit). Pass both "
                    "lists explicitly — see CONTAINER-PATH-1 in PROGRESS.md."
                )
            cfg_ooc, cfg_in = classification.resolve_phrases(_cfg)
        self.ooc_phrases = tuple(ooc_phrases) if ooc_phrases is not None else tuple(cfg_ooc)
        self.in_scope_phrases = (tuple(in_scope_phrases) if in_scope_phrases is not None
                                 else tuple(cfg_in))
        self.gen_params = gen_params
        # R14 stop_strings: resolve from gen_params -> chike_config.json -> the module
        # default, and pass them EXPLICITLY into clean_reply (see _validate_and_clean).
        # The module default happens to equal the config list today, so this is a behavioural
        # no-op right now — but relying on that made a config-only edit to
        # generation_params.stop_strings silently NOT reach the v16 clean stage while it did
        # reach production and the gate. A latent config divergence inside a measurement run
        # is the wrong thing to leave open.
        _cfg_stops = (classification.load_local_config()
                      .get("generation_params", {}).get("stop_strings"))
        self.stop_strings = tuple(
            (gen_params or {}).get("stop_strings")
            or _cfg_stops
            or generation_cleanup.STOP_STRINGS
        )
        # Slot extractor shares the injected backend by default (same DI contract).
        # Every model call is counted (`_model_calls`), including the slot extractor's fallback, so `Reply.model_calls`
        # can say whether ANY model-written text could be in a reply. Under concurrency the count can only OVER-state.
        self._model_calls = 0
        self._extractor_external = extractor is not None
        self.extractor = extractor or SlotExtractor(_CountingBackend(backend, self), gen_params)
        # Chike system prompt (R14) for the generate-stage RAG wrapper.
        self.system_prompt = (
            system_prompt if system_prompt is not None else prompting.load_system_prompt()
        )

    # --- Stage 1: classify -------------------------------------------------

    def classify(self, question: str) -> bool:
        """Return True if the question is in scope. Delegates to the shared
        chike.classification.classify — byte-for-byte the same R11 OOC gate the Modal
        edge (modal_app.py) and the eval gate (kaggle/eval.py) run, over the same
        config-resolved phrase lists. This closes Finding 3 (the former 8-phrase stub)."""
        return classification.classify(question, self.ooc_phrases, self.in_scope_phrases)

    # --- Stage 2: decompose ------------------------------------------------

    def decompose(self, question: str) -> list:
        """Split a multi-part question into sub-queries via chike.decomposition —
        the proven production decompose_query (R12): '?'-splitting, Swahili
        connectors ('na pia' ...), and enumeration lists ('A, B, na C') that carry
        the preamble context (salary, employee count) to each item."""
        return decomposition.decompose_query(question)

    # --- Stage 3: route ----------------------------------------------------

    def route(self, text: str) -> SubQuestion:
        """Decide compute vs fact-lookup for one sub-question, via chike.routing
        (ADR 0001 Phase A — the Candidate-C deterministic router that validated at
        precision 1.0 / 8-of-8 boundary pairs / 0 OOC misroutes on the natural set).

        route only picks the path and the computation TYPE; field VALUES are resolved
        (with confidence) by the slot extractor. 'ambiguous_multi' is compute-intent with
        an unresolved specific levy — it takes the compute path, where the missing type
        surfaces as a never-guess clarification (see _answer_compute)."""
        intent = routing.detect_intent(text)
        if intent == "none":
            fixed = typo_repair.repair(text)             # v21 PC3: a second look, only at a message no engine claimed
            if fixed != text and routing.detect_intent(fixed) in _LEVY_TYPES:
                return SubQuestion(text=fixed, kind="compute", computation_type=routing.detect_intent(fixed))
            return SubQuestion(text=text, kind="fact")
        return SubQuestion(text=text, kind="compute", computation_type=intent)

    # --- Stage 4: answer one sub-question ----------------------------------

    def _answer_sub(self, sq: SubQuestion) -> SubAnswer:
        # A FIGURE WE CANNOT READ IS NOT THE SAME AS NO FIGURE, and declining to parse it is
        # only half a never-guess contract. `milioni 1,500` is 1.5 million under one Swahili
        # writing convention and 1,500 million under the other — a factor of a THOUSAND — so
        # swahili_numbers refuses to resolve it. But a refusal that merely drops the number
        # sends the question on with the figure MISSING: the compute path would clarify about
        # a salary the user did in fact state, and the fact path would generate free-hand next
        # to a number it never received. Both are worse than the guess they replaced.
        #
        # So the decline is surfaced HERE, above the compute/fact fork, because the ambiguity
        # is a property of the QUESTION and not of the route it takes — ds_10 with a levy ask
        # routes to `sdl` and the identical sentence without one routes to `none`.
        unreadable = self._unreadable_figure_reply(sq)
        if unreadable is not None:
            return self._validate_and_clean(unreadable)
        sub = (self._answer_compute(sq) if sq.kind == "compute"
               else self._answer_fact(sq))
        if sub.needs_clarification and sq.computation_type in _LEVY_TYPES:
            fixed = typo_repair.repair(sq.text)          # v21 PC3: asked for something a mistyped word may already say ("Nina wfanyakazi 6"). Kept only if it ANSWERS.
            if fixed != sq.text and routing.detect_intent(fixed) == sq.computation_type:
                retry = self._answer_compute(SubQuestion(text=fixed, kind="compute", computation_type=sq.computation_type))
                if not retry.needs_clarification:
                    sub = retry
        return self._validate_and_clean(sub)

    def _unreadable_figure_reply(self, sq: SubQuestion) -> Optional[SubAnswer]:
        """The clarification for a figure whose convention cannot be determined, or None.

        CALLED FROM TWO PLACES, and the second one is the point. An all-fact message never
        passes through `_answer_sub` at all — it is collapsed into
        `_answer_facts_single_pass` — so a guard on the fork alone leaves the commonest
        route uncovered. The test that found this asserted the model was not called and it
        was. The two `is_uncomputable_payroll_amount` guards below are duplicated across the
        same pair of sites for exactly this reason; this is the third instance of the shape,
        which is why it is a named helper rather than a third copied condition.
        """
        unreadable = swn.ambiguous_scale_figures(sq.text)
        if not unreadable:
            return None
        return SubAnswer(sub_question=sq,
                         text=clarification.ambiguous_figure(unreadable[0]),
                         needs_clarification=True)

    def _answer_compute(self, sq: SubQuestion) -> SubAnswer:
        """Compute path: extract fields WITH confidence first, and only call the
        rules engine if every required field is present and high-confidence. A
        missing OR low-confidence required field routes to clarification — the
        rules engine is never handed a guessed value."""
        # MINIMUM WAGE (GN 605A) — answered on its own branch, ahead of the levy machinery.
        # It has no REQUIRED_FIELDS and never consults the slot extractor: the wage, the
        # period and the Schedule row are all resolved deterministically, so no model is in
        # this loop at all. See rules_engine/minimum_wage.py for why that is the fix rather
        # than a nicety (six wordings of a locked fact were measured live and none of them
        # produced the correct comparison).
        if sq.computation_type == "minimum_wage":
            return self._answer_minimum_wage(sq)
        # PAYE IS PER EMPLOYEE, SO IT IS NEVER COMPUTED ON A TOTAL (founder, 2026-12-02). Found live: "PAYE ya jumla ya mishahara ya wafanyakazi wote TZS 8,000,000" returned PAYE on 8,000,000 as ONE salary
        # (2,228,000). A question that offers a TOTAL payroll, or several employees with no per-person marker ("kila mmoja"), gets the per-employee explanation + ask, model-free. Safe direction: it asks.
        if sq.computation_type == "paye" and routing.paye_offered_a_total(sq.text):
            return SubAnswer(sub_question=sq, text=clarification.PAYE_PER_EMPLOYEE, needs_clarification=True)
        # VAT REGISTRATION / EFD — same treatment, same reason (SAFETY-3: the threshold was
        # recited correctly in the sentence that misapplied it). No REQUIRED_FIELDS, no slot
        # extractor, no model on the path.
        if sq.computation_type == "vat_registration":
            return self._answer_vat_registration(sq)
        if sq.computation_type == "efd_requirement":
            return self._answer_efd_requirement(sq)
        # PRESUMPTIVE INCOME TAX — same treatment: no REQUIRED_FIELDS, no slot extractor, no
        # model on the path. Added to close a COVERAGE gap rather than a wrong answer.
        if sq.computation_type == "presumptive":
            return self._answer_presumptive(sq)
        # CORPORATE / PARTNERSHIP INCOME TAX — same treatment: no REQUIRED_FIELDS, no slot
        # extractor. A rate statement, not a levy computation (see rules_engine/corporate_tax.py
        # for why a turnover-to-shillings figure is never produced here).
        if sq.computation_type == "corporate_tax":
            return self._answer_corporate_tax(sq)
        if sq.computation_type == "partnership_tax":
            return self._answer_partnership_tax(sq)
        if sq.computation_type == "rent_wht":
            return self._answer_rent_wht(sq)
        # FIXED STATUTORY STATEMENTS (2026-11-16) -- model-free, all limbs, never a picked one. NOT auto-send
        # eligible (handler_core.engine_only_verdict allowlist): reviewed like a model answer, with a correct draft.
        if sq.computation_type == "fixed_statement":
            return self._answer_fixed_statement(sq)
        # 'ambiguous_multi' (or any type the rules engine doesn't define) is compute-intent
        # with an unresolved levy — never guess which one; clarify.
        required = REQUIRED_FIELDS.get(sq.computation_type)
        if required is None:
            return SubAnswer(
                sub_question=sq, text=clarification.AMBIGUOUS_LEVY, needs_clarification=True,
            )
        # PREREQ-1 M4: the headcount CROSSES the threshold mid-period ("nina wafanyakazi 9 na
        # ninaajiri mfanyakazi wa 10..."). routing._COUNT_TRANSITION vetoes the static
        # headcount shortcut — correctly, since a static read of '9' would answer 'haihusiki'
        # — but that veto alone dropped the question onto the amount path, which then demanded
        # a salary the yes/no never needs (eval_124). Answer the crossing deterministically,
        # and ONLY at/above the threshold: below it the crossing settles nothing, so the
        # never-guess refusal stands untouched (probe ap_15).
        if sq.computation_type == "sdl" and routing.asks_applicability(sq.text):
            ordinal = routing.count_transition_ordinal(sq.text)
            if ordinal is not None and ordinal >= rates.SDL_MIN_EMPLOYEES:
                return self._deterministic_answer(
                    sq, rules_engine.sdl_crosses_threshold(ordinal))
        # Applicability-only question (obligation/threshold, no amount asked): answer the
        # yes/no from headcount (SDL) or the flat no-threshold rule (NSSF/WCF) — no salary
        # required, which the amount path below would otherwise demand (Finding 1).
        # THRESHOLD ASK -> THE STATEMENT, NOT A CLARIFICATION (2026-10-09). "What headcount
        # triggers SDL" is answered by the statement, which names the threshold; sending it to
        # the applicability branch asks the user for a count they did not supply and were not
        # asked about. Placed BEFORE that branch for exactly that reason.
        # THE DISCRIMINATION IS THE HEADCOUNT, NOT THE WORDING: a threshold ask with NO usable
        # count is asking what the threshold IS; one WITH a count is asking whether it applies,
        # and keeps the applicability verdict below. "Nina wafanyakazi wachache tu, SDL
        # itanihusu?" names no quantified count and no threshold token, so it still clarifies —
        # correctly, because there the user really is asking about their own unstated headcount.
        #
        # ⛔ AND IT ANSWERS WITH THE THRESHOLD STATEMENT, NOT THE RATE STATEMENT — corrected the
        # same day, after measuring a regression this branch had shipped. Calling
        # `levy_rate_statement` here answered eval_233 ("Ni idadi gani ya waajiriwa …") led by
        # "Kiwango cha SDL ni asilimia 3.5", with the threshold mid-paragraph and a request for
        # payroll figures at the end: a 0e11c3d PASS became a FAIL, because the gold holds no
        # rate and an unsupported figure is a defect. Right branch, wrong renderer.
        if (rules_engine.rate_statement_supports_threshold(sq.computation_type)
                and routing.asks_levy_threshold(sq.text)
                and swn.sole_headcount(sq.text) is None
                and not swn.states_no_employees(sq.text)):
            return self._deterministic_answer(
                sq, rules_engine.levy_threshold_statement(sq.computation_type))
        # Applicability, now including the OPTIONALITY form ("si ya hiari"). eval_394 routes
        # here from the statement route; without the second disjunct it fell through to the
        # amount path and asked for a payroll figure on a yes/no question.
        if (rules_engine.supports_applicability(sq.computation_type)
                and (routing.is_applicability_question(sq.text)
                     or routing.asks_levy_optionality(sq.text))):
            return self._answer_applicability(sq)
        # Phase D re-run: SDL below the threshold is TZS 0 WHATEVER the payroll is, so an
        # AMOUNT question does not need the payroll either — the same "input not needed"
        # reasoning as the applicability branch above (Finding 1), applied to 'ni ngapi'.
        # eval_378 answered correctly but never stated a figure; eval_376/eval_379 asked for
        # a payroll that cannot change the answer. Placed AFTER the applicability branch so
        # yes/no questions keep their 'Hapana.' verdict, and gated on a KNOWN sub-threshold
        # count so a question that merely omits the headcount still clarifies.
        #
        # TWO GUARDS, both added after the 569-question sweep caught this branch asserting a
        # confident wrong number — the nat_07 class, third occurrence this cycle:
        #   * sole_headcount, not parse_count: gp_02 ("vibarua 8 ... na 4 ...") is a 12-person
        #     employer and the branch answered TZS 0 on the first group's 8.
        #   * no stated threshold CROSSING: "wafanyakazi 9 na ninaajiri mfanyakazi wa 10"
        #     answered TZS 0 when SDL is in fact due. That is exactly the case M4's veto
        #     exists for, so the veto governs here too and the question keeps clarifying.
        if (sq.computation_type == "sdl"
                and routing.count_transition_ordinal(sq.text) is None):
            zero_count = (0 if swn.states_no_employees(sq.text)
                          else swn.sole_headcount(sq.text))
            if zero_count is not None and zero_count < rates.SDL_MIN_EMPLOYEES:
                # Model in the loop, not _deterministic_answer: eval_247/371/372/378 already
                # reached compute_sdl's below-threshold branch and were judged CORRECT — they
                # failed only for want of a figure. Keeping the same rendering path adds the
                # figure without also changing their register, and _render appends `working`
                # verbatim so 'TZS 0' is guaranteed present whatever the model says.
                result = rules_engine.sdl_zero_below_threshold(zero_count)
                # 2026-12-02 (founder, C): a deterministic answer is the ENGINE'S TEXT ONLY -- no model-written sentence before or after it. The verify line is appended by _render, last.
                return self._deterministic_answer(sq, result)

        # PATTERN F2. The headcount differs BY NAMED MONTH and straddles the threshold
        # (eval_329: Januari 9, Februari 10, one payroll). One figure is wrong whichever month
        # it describes, so answer per month.
        #
        # DELIBERATELY OUTSIDE the crossing veto above. That veto exists because a stated
        # crossing means a single static count is not the whole story — which is precisely what
        # this branch supplies rather than assumes: it reads BOTH counts and answers both. The
        # first version sat inside the veto and could never fire on eval_329, the one row it was
        # written for; ex_09 only reached it because a separate regex bug hid its crossing.
        # _deterministic_answer, not the model-in-the-loop path, because the whole point is a
        # two-part shape the model would flatten.
        if sq.computation_type == "sdl":
            periods = swn.parse_month_headcounts(sq.text)
            payroll = swn.sole_plausible_amount(sq.text)
            if periods and payroll is not None:
                return self._deterministic_answer(
                    sq, rules_engine.sdl_by_month(periods, payroll))

        # RATE QUESTION ("Kiwango cha SDL ni ngapi kwa mtu mwenye mshahara wa TZS 480,000?").
        # The rate is the answer and does not depend on the figure the question carries.
        #
        # GATED ON AN AMOUNT BEING PRESENT, deliberately. eval_111 and eval_112 ask the same
        # thing with no figure, already answer correctly on the fact path, and carry detail this
        # branch does not reproduce (SDL is employer-only; WCF is paid to the WCF Authority, not
        # TRA). Firing here would replace a correct richer answer with a thinner one, so the
        # branch engages only where a figure is present — which is exactly the case that was
        # clarifying instead of answering.
        # ⛔ THE `amount is not None` GATE IS GONE (2026-10-09), AND THE REASON IT EXISTED IS
        # NOW HANDLED RATHER THAN AVOIDED. The note above is kept because it was correct: with
        # the old thinner statement, firing on a figure-free question WOULD have replaced
        # eval_111/112's richer fact-path answers with poorer ones. The statement now carries
        # the incidence detail those golds carry (`rate_statement._INCIDENCE`: SDL is
        # employer-only; WCF is employer-only AND paid to the WCF Authority, not TRA; NSSF's
        # employer share is not deducted from the wage while the employee's is), so the engine
        # is at least as rich as the fact path on every row in that population.
        #
        # Measured before opening it: the candidate population is 8 rows, 4 of which the fact
        # path already answers correctly. ENRICH THEN ROUTE — widening the route first would
        # have traded 4 right answers for 3.
        #
        # ⛔ A METHOD ASK GETS THE METHOD STATEMENT, AND THE RATE STATEMENT IS NOT A SUBSTITUTE —
        # corrected 2026-10-09, after measuring the first version of this branch. The note that
        # used to sit here claimed "SDL inahesabiwa vipi? is answered by exactly this statement —
        # the rate AND the base". It is not: eval_130 asks HOW the amount is computed, and the
        # rate statement gives the rate, the base, the threshold and the incidence while never
        # stating THE OPERATION. Live on the deployed build the judge moved the row from WRONG to
        # UNDETERMINED — the inverted "divide by 3.5%" gone (an A1 win) and the method still not
        # stated (so A2 unearned). Third instance of one renderer serving a different ask; the
        # other two were the threshold and WCF's base.
        #
        # Ordered BEFORE the rate branch because a method ask can also satisfy `asks_rate`, and
        # the more specific renderer must win. Population: exactly ONE row in 2,473 reaches a
        # method ask on a levy route (eval_130), asserted in tests.
        if (rules_engine.rate_statement_supports_method(sq.computation_type)
                and routing.asks_levy_method(sq.text)
                and swn.sole_plausible_amount(sq.text) is None):
            return self._deterministic_answer(
                sq, rules_engine.levy_method_statement(sq.computation_type))
        # ⛔ A PARTY ASK GETS THE PARTY'S OWN FIGURE FIRST — THE FOURTH INSTANCE, AND THE FIRST
        # ONE THIS ROUTE CAUSED RATHER THAN INHERITED (measured 2026-10-09 on the fixed build).
        # eval_087 asks the EMPLOYEE's share and the rate statement answers "Kiwango cha NSSF ni
        # asilimia 20 …", leaving the asked-for 10% in a parenthetical: the judge moved it from
        # CORRECT to a 2-wrong/2-correct/1-undetermined split. eval_086 asks the EMPLOYER's share
        # and survives the identical text only because the clause after the parenthetical happens
        # to lead with the employer — so the two rows differ by luck, not by handling.
        #
        # Ordered after METHOD and before RATE: "how do I compute the employer's share" is a
        # method ask first, while "what IS the employer's share" is a party ask and must not be
        # answered with the total.
        #
        # GATED ON NO FIGURE, like the method branch. With an amount present the question is a
        # computation and `compute_nssf` already resolves the party through this same
        # `nssf_party` — so the gate keeps this change's blast radius to figure-free party
        # questions and leaves every computing row byte-identical.
        # ⛔⛔ `asks_rate` IS LOAD-BEARING AND ITS ABSENCE WAS MEASURED AS SIX REGRESSIONS.
        # My first version fired on the party signal alone, and a party name is not an ask: it
        # appears in every AMOUNT question about a levy ("Mfanyakazi alifanya kazi siku 26,
        # NSSF YAKE ni kiasi gani?"). Those rows asked for a figure, had none, and correctly
        # CLARIFIED — so the branch replaced six never-guess clarifications with a rate
        # statement that answers a question nobody asked. eval_289 was the worst: it had a
        # correct COMPUTED answer (10% x TZS 7,000,000 = TZS 700,000) and lost it, because two
        # salaries are present so `sole_plausible_amount` returns None and my amount gate let
        # it straight through.
        #
        # The rate and method branches never had this problem because each is gated on its own
        # ASK. Gating on the party alone was asking "is a party mentioned" where the question
        # that matters is "is the party's SHARE what was requested".
        # eval/routing/sweep_levy_party_2026_10_10.py — control arm plus these six rows.
        party = routing.levy_party(sq.text, sq.computation_type)
        if (party is not None
                and routing.asks_rate(sq.text)
                and swn.sole_plausible_amount(sq.text) is None
                and rules_engine.rate_statement_supports_party(sq.computation_type, party)):
            return self._deterministic_answer(
                sq, rules_engine.levy_party_share_statement(sq.computation_type, party))
        if (rules_engine.rate_statement_supports(sq.computation_type)
                and (routing.asks_rate(sq.text) or routing.asks_levy_method(sq.text))):
            amount = swn.sole_plausible_amount(sq.text)
            return self._deterministic_answer(
                sq, rules_engine.levy_rate_statement(sq.computation_type, amount))
        extraction = self.extractor.extract(sq.text, required, sq.computation_type)
        if not extraction.usable(required):
            # PREREQ-2 pattern B. GATED TO RUN ONLY WHERE EXTRACTION ALREADY FAILED, so a
            # question that computes today (eval_092, eval_302) can never be diverted here.
            #
            # eval_399 shape first: INDIVIDUALS enumerated, not a group. PAYE bands are
            # progressive, so summing two salaries is not a presentation choice but an
            # arithmetic error (1,600,000 as one salary = TZS 308,000; the true answer is
            # 10,400 + 188,000 = TZS 198,400).
            if sq.computation_type == "paye":
                individuals = swn.parse_individual_salaries(sq.text)
                if individuals:
                    return self._deterministic_answer(sq, rules_engine.compute_paye_each(
                        individuals, resident=routing.paye_resident(sq.text)))
                if not routing.paye_residency_unclear(sq.text):      # v21 PC2 (eval_326, eval_334): figures the question itself labels
                    mixed = swn.parse_salaries_by_residency(sq.text)
                    if mixed:
                        return self._deterministic_answer(sq, rules_engine.compute_paye_each(mixed[0], resident=mixed[1]))
                    parts = swn.parse_pay_components(sq.text)
                    if parts:
                        return self._deterministic_answer(sq, rules_engine.compute_paye_components(parts, resident=routing.paye_resident(sq.text)))
            grouped = swn.parse_payroll_groups(sq.text)
            if grouped and grouped.get("groups"):
                inputs = {"gross_monthly_payroll": grouped["payroll"]}
                if "employee_count" in required:
                    inputs["employee_count"] = grouped["headcount"]
                # eval_289 asks for the employer share of a GROUP total — the same party
                # resolution the single-figure path already applies must reach here too.
                if sq.computation_type == "nssf":
                    inputs["party"] = routing.nssf_party(sq.text)
                    split = routing.nssf_agreed_split(sq.text)          # 2026-11-16 (R31): see the standard path below
                    if split == "invalid":
                        return SubAnswer(sub_question=sq, text=clarification.NSSF_SPLIT_INVALID, needs_clarification=True)
                    if split:
                        inputs["employer_rate"], inputs["employee_rate"] = split
                        inputs["party"] = "total"
                result = rules_engine.compute(sq.computation_type, **inputs)
                # 2026-12-02 (founder, C): a deterministic answer is the ENGINE'S TEXT ONLY -- no model-written sentence before or after it. The verify line is appended by _render, last.
                return self._deterministic_answer(sq, result)
            # PREREQ-1 M1/M2/M3: the compute path is blocked because the only figure offered
            # is NOT a payroll base (a loan, rent, market value, utility bill, or a count of
            # machines/invoices/branches). Asking for a salary here validates the false
            # premise — it implies the figure IS a base and only the salary is missing. Name
            # the real base instead. This is an ANSWER, not a clarification (see
            # rules_engine/base_rejection.py), so it re-enters the judged denominator.
            #
            # Placed AFTER the usable() check so it can never divert a question that computes:
            # the 483-question sweep found exactly one currently-computing question affected
            # (eval_363, which moves to the applicability branch and keeps its verdict).
            rejectable = swn.detect_rejectable_base(sq.text, sq.computation_type)
            if rejectable:
                stated = (swn.rejectable_base_amount(sq.text)
                          if rejectable == "wrong_base" else None)
                return self._deterministic_answer(
                    sq, rules_engine.reject_base(sq.computation_type, stated))
            copy = clarification.compute_clarification(
                sq.computation_type, extraction.clarification_reasons(required), sq.text)
            return SubAnswer(sub_question=sq, text=copy, needs_clarification=True)

        inputs = {name: extraction.fields[name].value for name in required}
        # D-NSSF-1: NSSF asks for the employee's / employer's / total share. Resolve the party
        # from the question so the engine returns the right headline (it used to always return
        # the 20% total, doubling single-party answers). Levy-gated, like the applicability
        # branch above; other levies are untouched.
        if sq.computation_type == "nssf":
            inputs["party"] = routing.nssf_party(sq.text)
            # 2026-11-16 (R31): an AGREED split ("mwajiri 15% na mfanyakazi 5%") was never extracted; the engine answered it with the default 10/10. Valid split -> the engine computes with it and shows both shares;
            # an unsatisfiable one (not summing to 20%) -> decline, never guess which number the user meant.
            split = routing.nssf_agreed_split(sq.text)
            if split == "invalid":
                return SubAnswer(sub_question=sq, text=clarification.NSSF_SPLIT_INVALID, needs_clarification=True)
            if split:
                inputs["employer_rate"], inputs["employee_rate"] = split
                inputs["party"] = "total"
        # D-PAYE-1: a non-resident employee pays flat 15%, not the resident progressive bands.
        # Resolve residency from the question (guarded against the mixed two-person case, which
        # defers to decompose/merge). Levy-gated like the NSSF branch; other levies untouched.
        if sq.computation_type == "paye":
            # SAFETY-2 / D-RESIDENCY-1: the question RAISED residency without settling it.
            # Both engine answers are defensible and they differ by up to 18.75x, so
            # computing either one would attach the engine's authority to a coin flip.
            # Declines instead — see routing._PAYE_RESIDENCY_UNCLEAR_CUES for why this is a
            # clarification and not the cue extension the 2026-08-06 entry proposed.
            if routing.paye_residency_unclear(sq.text):
                return SubAnswer(sub_question=sq,
                                 text=clarification.PAYE_RESIDENCY_UNCLEAR,
                                 needs_clarification=True)
            inputs["resident"] = routing.paye_resident(sq.text)
        result = rules_engine.compute(sq.computation_type, **inputs)
        # 2026-12-02 (founder, C): a deterministic answer is the ENGINE'S TEXT ONLY -- no model-written sentence before or after it. The verify line is appended by _render, last.
        return self._deterministic_answer(sq, result)

    def _generate(self, prompt):
        self._model_calls += 1
        return self.backend.generate(prompt, self.gen_params)

    @staticmethod
    def _deterministic_answer(sq: SubQuestion, result: ComputationResult) -> SubAnswer:
        """A compute answer whose text is the engine's `working` ALONE — no model call.

        Used where the deterministic verdict IS the whole answer and a model preamble could
        only distort it (PREREQ-1: base rejections and the SDL threshold crossing). The body
        is left empty so _render emits `working` verbatim, the same discipline D-FIDELITY-1
        applies after the fact. needs_clarification stays False: these are answers, and the
        judge_gradeable exclusion of clarifications is precisely what made Phase D's
        judge-augmented comparison not like-for-like.

        The blanked body also protects the yes/no scorer, which reads the polarity of the
        FIRST paragraph: _render joins body and working with a single newline, so a model
        preamble leading with the wrong word would flip a correct 'Hapana.' verdict."""
        return SubAnswer(sub_question=sq, text="", computation=result)

    @staticmethod
    def _resolve_premise(sa: SubAnswer) -> SubAnswer:
        """Make the engine's yes/no lead answer the premise the question actually asserted.

        ⛔ ONE SITE, FOR EVERY BRANCH, DELIBERATELY. The defect this closes was patched twice
        row by row (eval_393, eval_394) before the mirror sweep showed it was a property of
        the mechanism: 37 of 65 polarity pairs received the SAME lead in both directions, and
        the only pair that flipped was the one fixed by hand the day before. Resolving per
        branch would mean doing it ten more times and missing the eleventh.

        Applied AFTER `_answer_sub` rather than inside `_deterministic_answer`, because the
        applicability path can put the model in the loop — `_render` then emits the engine's
        `working` alongside the body, so the lead reaches the user on BOTH paths and only a
        post-dispatch hook covers both. SubAnswer carries the question and the computation
        together, which is exactly what the resolution needs.

        A no-op unless the verdict declares a `lead_claim` AND the question's own ask asserts
        a listed premise AND that premise is negated or answers a different proposition — so
        every plain positive question is byte-identical and the blast radius is the pairs the
        sweep enumerated.
        """
        if sa.computation is None:
            return sa
        res = premise.resolve(sa.sub_question.text, sa.computation)
        if res.action == "untouched":
            return sa
        return dataclasses.replace(sa, computation=res.result)

    def _answer_minimum_wage(self, sq: SubQuestion) -> SubAnswer:
        """GN 605A lawfulness — deterministic end to end, with four never-guess exits.

        Every exit below declines rather than defaults, and each declines for a DIFFERENT
        reason, which is the point: the one exit that would be easy to collapse is the
        sector one. TZS 175,000 (First Schedule item 16) is a real gazette figure, and using
        it when the user simply did not say what the work is would be answering a question we
        cannot answer with a number the user could act on. Item 16 is the rate for a sector
        the ORDER does not list — a different thing, and wage_schedule keeps them apart.

        Ordering is by how fundamental the missing piece is: employment status (is the Order
        engaged at all?) -> the wage figure -> the period -> the Schedule row."""
        # 1. Is this person an 'employee' under Cap. 366 at all? Not our determination.
        if routing.wage_status_unclear(sq.text):
            return SubAnswer(sub_question=sq, text=clarification.MIN_WAGE_STATUS_UNCLEAR,
                             needs_clarification=True)
        # 2. The wage itself. sole_plausible_amount, not the extractor: exactly one plausible
        #    figure or none — two figures and no deterministic way to say which is the wage.
        paid = swn.sole_plausible_amount(sq.text)
        # WHO IS ASKING decides the wording, not the facts. Until _WAGE_PAY_CONCORD shipped
        # only employers reached this route, so the copy addressed one; an employee asking
        # about their own wage was told to describe "your employee".
        worker = routing.wage_asker_is_worker(sq.text)
        if paid is None:
            return SubAnswer(sub_question=sq,
                             text=clarification.min_wage_no_amount(worker),
                             needs_clarification=True)
        # 3. The period. Absent, the monthly reading is assumed ONLY where it is plausible:
        #    below the Order's lowest monthly rate the figure is as likely a daily wage, and
        #    comparing it to the monthly column would call a lawful wage unlawful.
        period = routing.wage_period(sq.text)
        if period is None:
            if paid < rules_engine.wage_schedule.LOWEST_MONTHLY:
                return SubAnswer(sub_question=sq,
                                 text=clarification.MIN_WAGE_PERIOD_UNCLEAR,
                                 needs_clarification=True)
            period = "monthly"
        # 4. The Schedule row. ROW -> verdict; SECTOR -> the sector's rates, no verdict;
        #    UNLISTED -> item 16; NONE -> ask what the work is.
        outcome, value = rules_engine.wage_schedule.resolve(sq.text)
        if outcome == rules_engine.wage_schedule.NONE:
            return SubAnswer(sub_question=sq,
                             text=clarification.min_wage_no_sector(worker),
                             needs_clarification=True)
        if outcome == rules_engine.wage_schedule.SECTOR:
            return self._deterministic_answer(
                sq, rules_engine.sector_rates_statement(value, paid, period))
        sector_no, sub = (16, '') if outcome == rules_engine.wage_schedule.UNLISTED else value
        return self._deterministic_answer(sq, rules_engine.compare_to_floor(
            paid, sector_no, sub, period, routing.wage_question_frame(sq.text)))

    def _answer_vat_registration(self, sq: SubQuestion) -> SubAnswer:
        """VAT registration — deterministic, with the period as the never-guess axis.

        Ordering: the figure first (nothing to test without it), then the period. The period
        exit is the one that matters and the one it would be easiest to collapse: assuming
        'annual' when the question does not say, or annualising a monthly rate, both produce a
        confident verdict on a limb the trader never addressed. Neither is done."""
        turnover = swn.sole_plausible_amount(sq.text)
        if turnover is None:
            # 2026-11-17 (np_22): TWO amounts, one of them a bound ("bado hayajafika milioni 200 lakini ndani ya miezi 6 nimeuza milioni 110"): the other is the turnover and its period is the cue next to it.
            resolved = routing.turnover_with_local_period(sq.text)
            if resolved is not None:
                if resolved[1] == "monthly_average":
                    # 2026-11-17 (founder): a STATED average monthly figure is annualised, working shown (registration_thresholds.vat_registration_monthly_average)
                    return self._deterministic_answer(sq, rules_engine.vat_registration_monthly_average(resolved[0]))
                return self._deterministic_answer(sq, rules_engine.vat_registration(resolved[0], resolved[1]))
            # 2026-11-17 (founder, gate-4 enumeration: eval_333 / eval_353): ONE ANNUAL and ONE SIX-MONTH figure, no bound -- each is tested against its OWN limb. Anything else still asks.
            pair = routing.turnover_pair_with_periods(sq.text)
            if pair is not None:
                return self._deterministic_answer(sq, rules_engine.vat_registration_both_limbs(pair[0], pair[1]))
            return SubAnswer(sub_question=sq, text=clarification.VAT_NO_TURNOVER,
                             needs_clarification=True)
        # A THRESHOLD NAMED INSIDE A NEGATED PREMISE IS A BOUND, NOT THE USER'S TURNOVER (2026-11-12).
        bound = routing.upper_bound_amount(sq.text)
        if bound is not None and routing.turnover_period(sq.text) != \
                rules_engine.registration_thresholds.MONTHLY:
            return SubAnswer(
                sub_question=sq, needs_clarification=True,
                text=clarification.vat_upper_bound(
                    bound, routing.turnover_period(sq.text),
                    bool(re.search(r"hiari|voluntar", sq.text, re.IGNORECASE)),
                    rules_engine.registration_thresholds.VAT_ANNUAL,
                    rules_engine.registration_thresholds.VAT_SIX_MONTH))
        # AND A LOWER BOUND IS "AT LEAST B", NOT B (2026-11-12): "yamezidi TZS 100 milioni" must never read
        # as exactly 100M -- that denied a liable trader's duty to register.
        lower = routing.lower_bound_amount(sq.text)
        if lower is not None and routing.turnover_period(sq.text) != \
                rules_engine.registration_thresholds.MONTHLY:
            text, settled = clarification.vat_lower_bound(
                lower, routing.turnover_period(sq.text),
                rules_engine.registration_thresholds.VAT_ANNUAL,
                rules_engine.registration_thresholds.VAT_SIX_MONTH)
            return SubAnswer(sub_question=sq, text=text, needs_clarification=not settled)
        period = routing.turnover_period(sq.text)
        if period is None:
            # v21 PC2 (eval_318): at or above the larger threshold every period the law tests gives the same verdict, so there is nothing to ask.
            if turnover >= rules_engine.registration_thresholds.VAT_ANNUAL and routing.states_sales_without_long_period(sq.text):
                return self._deterministic_answer(sq, rules_engine.vat_registration_any_period(turnover))
            return SubAnswer(sub_question=sq, text=clarification.VAT_NO_PERIOD,
                             needs_clarification=True)
        if period == rules_engine.registration_thresholds.MONTHLY:
            if routing.monthly_average_stated(sq.text):
                # 2026-11-17 (founder): "kwa wastani wa X kila mwezi" with no competing period cue anywhere -> X x 12, working shown. A BARE monthly figure still gets the exit below.
                return self._deterministic_answer(sq, rules_engine.vat_registration_monthly_average(turnover))
            return SubAnswer(sub_question=sq, text=clarification.VAT_PERIOD_IS_A_RATE,
                             needs_clarification=True)
        return self._deterministic_answer(
            sq, rules_engine.vat_registration(turnover, period))

    def _exempt_sales_caveat(self, sub: SubAnswer, question: str) -> SubAnswer:
        """v21 PC7b (founder, 2026-12-28): no unconditional "Ndiyo, unatakiwa kujisajili VAT" when the message names what is sold without saying how VAT treats it, or says part of it is exempt. Read on the WHOLE message:
        the goods can be in another part than the VAT question. The answer moves to the reviewed fixed_statement route, so it is never auto-sent."""
        verdict = sub.computation.working if sub.computation is not None else sub.text
        if sub.sub_question.computation_type != "vat_registration" or not verdict.startswith("Ndiyo"):
            return sub
        if not (routing.states_exempt_sales(question) or routing.goods_named_without_vat_status(question)):
            return sub
        return self._deterministic_answer(dataclasses.replace(sub.sub_question, computation_type="fixed_statement"), rules_engine.vat_exempt_sales_statement())

    def _answer_efd_requirement(self, sq: SubQuestion) -> SubAnswer:
        """EFD: TRA's published rule (2026-12-08; reverses the 2026-08-29 "no turnover figure" engine).

        VAT-registered: always. Not VAT-registered: TZS 11,000,000 or more of ANNUAL turnover, or a TRA-listed sector or prime area; anyone else issues a manual receipt in duplicate. NEVER GUESS: only an ANNUAL figure the
        trader states is used (a monthly rate is never annualised and is not echoed), the sector comes only from a named business (routing.states_efd_listed_group), and when the inputs do not settle the verdict
        the engine states the whole rule as a conditional instead of choosing."""
        vat_registered = routing.states_vat_registered(sq.text)
        turnover = swn.sole_plausible_amount(sq.text)
        if turnover is not None and routing.turnover_period(sq.text) != rules_engine.registration_thresholds.ANNUAL:
            turnover = None
        return self._deterministic_answer(
            sq, rules_engine.efd_required(vat_registered=vat_registered, turnover=turnover, listed_group=routing.states_efd_listed_group(sq.text)))

    def _answer_presumptive(self, sq: SubQuestion) -> SubAnswer:
        """Presumptive income tax — deterministic, with FOUR exits and one of them narrowed.

        Order matters and is the same reasoning as the VAT arm: the exclusion first (an
        excluded professional's turnover is irrelevant, so asking for it would be asking for
        something that cannot change the answer), then the figure, then the period, then the
        records axis.

        THE RECORDS EXIT IS ASKED ONLY WHERE IT CHANGES THE FIGURE. Outside
        4,000,001–11,000,000 the two columns of the statutory table are identical, so an
        unstated records status is not a missing input at all — it is an input the answer does
        not use. Clarifying anyway would be the delivery failure the 48-question re-run found
        in five of its six CLARIFY rows: routing correct, figure computable, nothing delivered.
        """
        if routing.states_excluded_service(sq.text):
            return self._deterministic_answer(
                sq, rules_engine.compute_presumptive(0, False, excluded_service=True))
        turnover = swn.sole_plausible_amount(sq.text)
        if turnover is None:
            return SubAnswer(sub_question=sq, text=clarification.PRESUMPTIVE_NO_TURNOVER,
                             needs_clarification=True)
        # Presumptive tax is on ANNUAL turnover alone. A monthly figure is not a twelfth of it
        # and is never annualised; an unstated period addresses no year at all.
        if routing.turnover_period(sq.text) != rules_engine.registration_thresholds.ANNUAL:
            return SubAnswer(sub_question=sq, text=clarification.PRESUMPTIVE_PERIOD_IS_A_RATE,
                             needs_clarification=True)
        # A LOWER BOUND IS NOT A FIGURE EITHER: "zaidi ya milioni 2" says AT LEAST 2M, which settles nothing
        # about the tax -- never settle on B (it would put a 40M trader on the zero band).
        lower = routing.lower_bound_amount(sq.text)
        if lower is not None:
            return SubAnswer(sub_question=sq, text=clarification.presumptive_lower_bound(lower),
                             needs_clarification=True)
        # A BOUND IS NOT A FIGURE (2026-11-12): "mauzo hayajafika milioni 4" says turnover is BELOW 4M.
        bound = routing.upper_bound_amount(sq.text)
        if bound is not None:
            return SubAnswer(
                sub_question=sq, needs_clarification=bound > rules_engine.presumptive._RECORDS_MATTER_ABOVE,
                text=clarification.presumptive_upper_bound(
                    bound, rules_engine.presumptive._RECORDS_MATTER_ABOVE))
        records = routing.keeps_records(sq.text)
        if records is None:
            if rules_engine.records_status_matters(turnover):
                return SubAnswer(
                    sub_question=sq, text=clarification.PRESUMPTIVE_NO_RECORDS_STATUS,
                    needs_clarification=True)
            records = False          # outside the window the column makes no difference
        return self._deterministic_answer(
            sq, rules_engine.compute_presumptive(turnover, records))

    def _answer_corporate_tax(self, sq: SubQuestion) -> SubAnswer:
        """Corporate income tax rate statement — deterministic, no model in the loop.

        Reads whatever DSE-listing/public-float/loss-year/sector signals routing.py could
        find in the text (each independently None when unstated — never-guess per field, not
        per question) and hands them straight to the engine, which is itself built to answer
        usefully even when every optional field is None (the plain 30%/25% statement).
        `sector` was added 2026-09-05 — see routing.corporate_sector's docstring; before this,
        the engine's own s.4(8) exemption branches were unreachable from any live question."""
        return self._deterministic_answer(
            sq, rules_engine.corporate_tax_rate_statement(
                is_dse_listed=routing.is_dse_listed(sq.text),
                meets_public_float=self._dse_float_verdict(sq.text),
                loss_years=routing.corporate_loss_years(sq.text),
                sector=routing.corporate_sector(sq.text)))

    def _dse_float_verdict(self, text: str) -> Optional[bool]:
        """The stated public-float percentage, compared against the CURRENT qualifying
        threshold — the comparison lives here (orchestrator), not in routing.py, which only
        ever reads raw text and must not know a tax-law threshold (see rates.py for why that
        threshold itself has a change date attached, not just a value)."""
        pct = routing.dse_public_float_percent(text)
        if pct is None:
            return None
        from decimal import Decimal
        return (Decimal(pct) / 100) >= rates.CORPORATE_DSE_PUBLIC_FLOAT_CURRENT

    def _answer_partnership_tax(self, sq: SubQuestion) -> SubAnswer:
        """A partnership is not itself taxed (Cap 332 s.48(1)) — deterministic, no model."""
        return self._deterministic_answer(
            sq, rules_engine.partnership_tax_statement())

    def _answer_fixed_statement(self, sq: SubQuestion) -> SubAnswer:
        """The whole verified statement for the topic the question asks about -- deterministic, no model.

        The topic is re-derived here from the same text rather than carried on the SubQuestion: a sub-question that
        reaches this branch with no resolvable topic (a split that separated the topic word from the ask) must not
        guess one, so it falls back to the fact path's honest behaviour -- a clarification."""
        if routing.vat_registration_on_exempt_sales(sq.text) or routing.vat_registration_on_named_goods(sq.text):      # v21 PC7 / PC7b: approved wording only
            return self._deterministic_answer(sq, rules_engine.vat_exempt_sales_statement(routing.wholly_exempt_figure(sq.text)))
        topic = routing.fixed_statement_topic(sq.text)
        if topic is None:
            return SubAnswer(sub_question=sq, text=clarification.FIXED_STATEMENT_NO_TOPIC, needs_clarification=True)
        if topic == "sector_minimum_wage":                # the one DYNAMIC topic: the body is built from the sector the question names (never from a static table)
            return self._deterministic_answer(sq, rules_engine.sector_wage_statement(sq.text))
        return self._deterministic_answer(sq, rules_engine.fixed_statement(topic, sq.text))   # the question is read by ONE topic only (gn487a_penalties: an explicit "Hapana" when a stated figure contradicts the Order)

    def _answer_rent_wht(self, sq: SubQuestion) -> SubAnswer:
        """Rent WHT is 10% for BOTH residencies (Cap.332 First Schedule para 4(b)(ii)) —
        deterministic, no model.

        `payer_is_withholding_agent` is deliberately NOT passed and has no extractor: whether
        a payer is a withholding agent is a fact about their own tax status that no question
        states. Inferring it is how ext_43 went wrong, telling a small individual trader he
        must withhold. The statement names both limbs instead.
        """
        return self._deterministic_answer(
            sq,
            rules_engine.rent_wht_statement(
                letting_is_commercial=routing.rent_letting_is_commercial(sq.text),
                rent_amount=_rent_wht_mod.rent_amount(sq.text)))      # one rent figure -> the conditional "Ikiwa wewe ni wakala wa kuzuia: 10% × X = Y" line; else the statement alone

    def _answer_applicability(self, sq: SubQuestion) -> SubAnswer:
        """Deterministic yes/no for an applicability-only levy question. SDL needs the
        headcount (clarify for the COUNT — not a salary — if absent); NSSF/WCF need no
        field (flat no-threshold rule). The verdict's `working` is rendered as ground
        truth through the same compute prompt (Finding 1)."""
        appl_required = APPLICABILITY_REQUIRED_FIELDS[sq.computation_type]
        # 2026-12-03 (founder, v2 plan item 4): an explicitly STATED ZERO headcount ("sina wafanyakazi") is a headcount of 0, read deterministically; it used to re-ask the headcount. Only when no
        # other people-count is stated (sole_headcount None), so "sina wafanyakazi wa kudumu, nina 12 vibarua" is not taken as zero.
        if (sq.computation_type == "sdl" and tuple(appl_required) == ("employee_count",)
                and swn.states_no_employees(sq.text) and swn.sole_headcount(sq.text) is None
                and not re.search(r"\d", sq.text)):
            inputs = {"employee_count": 0}
        elif appl_required:
            # 2026-12-01: the HEADCOUNT is read deterministically only (no model fallback): see SlotExtractor.extract.
            extraction = self.extractor.extract(sq.text, appl_required, sq.computation_type, deterministic_only=True)
            if not extraction.usable(appl_required):
                return SubAnswer(
                    sub_question=sq,
                    text=clarification.applicability_clarification(sq.computation_type),
                    needs_clarification=True,
                )
            inputs = {name: extraction.fields[name].value for name in appl_required}
        else:
            inputs = {}
        result = rules_engine.applicability(sq.computation_type, **inputs)
        # eval_393: a NEGATED premise put to us for confirmation ("...haitakiwi kulipa SDL,
        # sivyo?") is AGREED with when the verdict confirms it — leading 'Hapana.' reads as a
        # contradiction of an answer that in fact agrees. Gated on applicable is False, so a
        # negated premise the verdict CONTRADICTS is still denied (eval_391's shape). The body
        # is blanked too: the yes/no polarity is read from the first paragraph, so a model
        # preamble in front of the re-led verdict would put the lead back out of reach.
        if not result.applicable and routing.confirms_negated_premise(sq.text):
            return self._deterministic_answer(
                sq, rules_engine.agree_with_negated_premise(result))
        # ⛔ AN OPTIONALITY QUESTION IS NOT AN APPLICABILITY QUESTION, AND THE VERDICT'S LEAD
        # WAS ANSWERING THE WRONG ONE IN BOTH DIRECTIONS (measured 2026-10-10).
        #
        # eval_394 ("Je, NSSF si ya hiari …") came back "<body>\nNdiyo. NSSF haina kizingiti cha
        # idadi ya wafanyakazi …" — a HEADCOUNT answer to a question about COMPULSION, led by a
        # "Ndiyo." that contradicted the model body's "Hapana, si ya hiari" in the next
        # sentence. The judge marked the row WRONG for that contradiction and THE BODY WAS THE
        # CORRECT HALF, which is why the fix is here and not a body-blanking rule: blanking on
        # disagreement would have deleted the right answer and kept the confusing one.
        #
        # AND THE MIRROR WAS WORSE. "Je, NSSF NI ya hiari?" asserts the levy IS voluntary, the
        # verdict contradicts that, and the same "Ndiyo." read as agreeing with it — flatly
        # wrong, in the engine's voice. Found by asking the mirror of the gate row rather than
        # only the gate row (R17 step 2, applied to a premise instead of a cue list).
        #
        # The body is blanked for the same reason the eval_393 branch above blanks it: the
        # yes/no polarity is read from the first paragraph, so a model preamble in front of the
        # re-led verdict puts the lead back out of reach. Compute path, so `_render` still
        # emits the engine's working and the user loses no substance (R35's path asymmetry).
        if (result.applicable and routing.asks_levy_optionality(sq.text)
                and rules_engine.rate_statement_supports_optionality(sq.computation_type)):
            claim = rules_engine.levy_optionality_claim(sq.computation_type)
            agrees = routing.negates_optionality(sq.text)
            return self._deterministic_answer(
                sq, rules_engine.agree_with_negated_premise(
                    result, confirmed_when_applicable=True, restate=claim)
                if agrees else
                rules_engine.deny_positive_premise(result, restate=claim))
        # 2026-12-02 (founder, D): an SDL verdict "applies" (10 or more employees) whose question ALSO states the payroll gets the AMOUNT too: 3.5% x payroll, from the locked rate via compute_sdl. The payroll
        # goes through the SAME deterministic extractor checks as the compute path (wage evidence, non-payroll bases such as mauzo/faida/mtaji, foreign currency, vague/approximate quantities): a figure that
        # does not pass them is NOT used and the reply stays the verdict alone. No model fallback, so the answer stays model-free.
        if sq.computation_type == "sdl" and result.applicable and "employee_count" in inputs:
            pay = self.extractor.extract(sq.text, ("gross_monthly_payroll",), "sdl", deterministic_only=True)
            if pay.usable(("gross_monthly_payroll",)):
                comp = rules_engine.compute("sdl", gross_monthly_payroll=pay.fields["gross_monthly_payroll"].value,
                                            employee_count=inputs["employee_count"])
                if comp.applicable and comp.amount is not None:
                    result = dataclasses.replace(result, amount=comp.amount, working=f"{result.working}\n{comp.working}",
                                                 inputs={**result.inputs, "gross_monthly_payroll": pay.fields["gross_monthly_payroll"].value})
        # 2026-12-02 (founder, C): a deterministic answer is the ENGINE'S TEXT ONLY -- no model-written sentence before or after it. The verify line is appended by _render, last.
        return self._deterministic_answer(sq, result)

    def _answer_fact(self, sq: SubQuestion) -> SubAnswer:
        # Never-guess (R8) fabrication guard: a situation-specific payroll-levy AMOUNT
        # with no salary/payroll figure given can't be computed — clarify instead of
        # letting the fact/RAG model invent a number (rc_22). No model call, no retrieval.
        if routing.is_uncomputable_payroll_amount(sq.text):
            return SubAnswer(sub_question=sq, text=clarification.payroll_amount_for(sq.text),
                             needs_clarification=True)
        facts = tuple(self.retriever(sq.text))
        prompt = self._build_fact_prompt(sq.text, facts)
        reply = self._generate(prompt)
        return SubAnswer(sub_question=sq, text=reply, facts=facts)

    def _pool_facts(self, retrieval_queries) -> tuple:
        """Retrieve facts for each sub-query and pool them (dedup, preserve order,
        cap 9) — the v15 run() retrieval-merge (modal_app.py:437-443) that a single
        whole-question generation is then built on."""
        facts, seen = [], set()
        for q in retrieval_queries:
            for fact in self.retriever(q):
                if fact not in seen:
                    facts.append(fact)
                    seen.add(fact)
        return tuple(facts[:9])

    def _answer_facts_single_pass(self, retrieval_queries, generation_question) -> SubAnswer:
        """v15-style single fact generation: pool facts across retrieval_queries, then
        generate ONCE over generation_question. This is the collapse that restores v15's
        proven whole-question behaviour for all-fact messages (closing the per-fragment
        Q1 empty-output and Q12 fabricated-turn regressions), and produces the pooled fact
        answer for the fact remainder of a mixed compute+fact message."""
        sq = SubQuestion(text=generation_question, kind="fact")
        unreadable = self._unreadable_figure_reply(sq)
        if unreadable is not None:
            return self._validate_and_clean(unreadable)
        # Same never-guess fabrication guard as _answer_fact, applied to the collapsed
        # whole-question generation (rc_22 arrives here via the all-fact path).
        if routing.is_uncomputable_payroll_amount(generation_question):
            return SubAnswer(sub_question=sq, text=clarification.payroll_amount_for(generation_question),
                             needs_clarification=True)
        facts = self._pool_facts(retrieval_queries)
        prompt = self._build_fact_prompt(generation_question, facts)
        reply = self._generate(prompt)
        return self._validate_and_clean(SubAnswer(sub_question=sq, text=reply, facts=facts))

    # --- Generate-stage prompts (production-aligned RAG wrapper, chike.prompting) ---

    def _backend_tokenizer(self):
        # The real GPU backend (KaggleDirectBackend / Modal) exposes .tokenizer; passing
        # it makes build_chat_prompt route through apply_chat_template — byte-identical to
        # production and to the format v15 was trained on, so the model actually stops at
        # EOS (see chike/prompting.py docstring). FakeBackend has none -> test fallback.
        return getattr(self.backend, "tokenizer", None)

    def _build_compute_prompt(self, question: str, result: ComputationResult) -> str:
        # Hand the model the deterministic working as GROUND TRUTH, injected through
        # the same production RAG wrapper as facts so the generate stage is uniform.
        working_fact = f"Jibu sahihi (hesabu iliyothibitishwa): {result.working}"
        return prompting.build_chat_prompt(
            question, [working_fact], self.system_prompt,
            tokenizer=self._backend_tokenizer())

    def _build_fact_prompt(self, question: str, facts: Sequence[str]) -> str:
        # Production-aligned wrapper (system prompt + UKWELI block + tokenizer chat
        # template) — the format the v16 diagnostic proved reproduces production quality.
        return prompting.build_chat_prompt(
            question, facts, self.system_prompt,
            tokenizer=self._backend_tokenizer())

    def _validate_and_clean(self, sub: SubAnswer) -> SubAnswer:
        """Validate/clean stage. Real implementation of the stop/clean step: truncate
        fabricated follow-on turns and apply production's domain corrections
        (chike.cleaning). Clarification sentinels pass through untouched.

        D-FIDELITY-1: for a compute answer, if the cleaned model body numerically contradicts
        the authoritative sub.computation (it ignored the working and re-derived a naive figure —
        e.g. an SDL amount below the 10-employee threshold, or progressive PAYE for a non-resident),
        the body is BLANKED so _render emits the deterministic working alone. This upholds the
        arithmetic-never-trusted-to-the-model invariant (ADR 0001): a body proven to contradict the
        engine is discarded whole, not partially salvaged. raw_text keeps the pre-clean generation.

        D-FIDELITY-3 runs at the same call site because the blanking is identical and idempotent.
        It closes ONE family D-FIDELITY-1 cannot see — a body that asserts the correct figure and
        then DERIVES A SMALLER ONE FROM IT (the phantom TZS 26,000 relief: 78,000 - 26,000 =
        52,000), which the presence-of-correct rule clears by design. It is deliberately partial:
        the paraphrase family, where the wrong conclusion is stated without writing the arithmetic
        out, REMAINS OPEN. See chike.fidelity for the misses, named.

        D-FIDELITY-5 closes the family none of the others can see: a body that asserts NO
        figure and denies the obligation in words ("hakuna PAYE ya kulipa" against an engine
        amount of TZS 6,400). Every rule above compares figures, so an empty asserted-set
        satisfies all of them vacuously. It fires only on a POSITIVE amount — a denial is the
        faithful body when the engine says zero, and ten corpus rows prove it.

        D-FIDELITY-4 runs here too, and is a different KIND of rule rather than a widening: it
        settles the case from information the body does not contain — the party the engine
        resolved — because whether the cross-party total is a legitimate conversion or the wrong
        answer is a property of the QUESTION. It fires only when a specific party's share was
        computed and the body tells the ASKER they owe the total. See chike.fidelity for why the
        obvious presence-of-the-total form was measured at 4-for-1 against and rejected.

        GUARD A (2026-08-14) checks the FACT path against the QUESTION rather than against a
        working, because on the fact path there is no working. It fires only when the body
        tells the user they have FEWER THAN N employees while the question states N or more —
        a claim no transformation can make true, which is what makes it safe to act on.
        Unlike the compute path a fact body cannot simply be blanked: _render would emit
        nothing and silence is worse than a wrong answer, so it is replaced with clarification
        copy that quotes the user's own count back. See chike.fidelity for why its sibling
        (fabricated AMOUNTS) is impossible rather than merely unbuilt."""
        if sub.needs_clarification:
            return sub
        # THINK GUARD (2026-12-10, chike/think_guard.py): a reply carrying a <think> tag is the model's reasoning, never an answer. REPLACED (a fact body cannot be blanked: _render would emit nothing), the leak is counted
        # (think_guard.LEAKS; stage 2 counts any leak as a failure) and the original stays in raw_text for the person who reads the stored rows.
        if think_guard.has_think(sub.text):
            return dataclasses.replace(sub, text=think_guard.refuse(sub.text), raw_text=sub.text, needs_clarification=True, guard="replaced")
        # Preserve the pre-clean generation in raw_text before overwriting text,
        # so future clean_reply changes can be rescored offline (see SubAnswer docstring).
        cleaned = generation_cleanup.clean_reply(sub.text, self.stop_strings)
        guard = ""
        if sub.computation is not None and (
                fidelity.body_contradicts_working(cleaned, sub.computation)
                or fidelity.body_reduces_authoritative_amount(cleaned, sub.computation)
                or fidelity.body_offers_total_as_own_obligation(cleaned, sub.computation)
                or fidelity.body_denies_a_positive_obligation(cleaned, sub.computation)
                # D-FIDELITY-6 (2026-08-22): a wrong STATUTORY RATE for a levy. Deliberately
                # inside the compute branch and NOT gated on `amount`: nat_24's WCF sub-answer
                # was an APPLICABILITY verdict with amount=None, which made every rule above
                # vacuous while the body said "10% ... kwa ajili ya WCF". Blanking is safe here
                # for the same reason it is safe for the rules above — _render still emits the
                # engine's authoritative working, so the user loses a wrong sentence and keeps
                # the right figure.
                #
                # NOT applied to the FACT path, though the sweep found real conflations there
                # (nat_01, nat_04, the ad-hoc probe). A fact body cannot simply be blanked —
                # _render would emit nothing, and GUARD A's note applies: silence is worse than
                # a wrong answer. Closing the fact-path case needs replacement copy, which is
                # its own scoped piece of work. Named here rather than half-done.
                or fidelity.body_states_wrong_levy_rate(cleaned)
                # D-FIDELITY-7 (built 2026-08-23, WIRED 2026-10-06). A stated turnover threshold
                # that is not the statutory one. Safe to blank here for the same reason as every
                # rule above: the engine's working still renders.
                or fidelity.body_states_wrong_threshold(cleaned, sub.sub_question.text)
                # D-FIDELITY-9 (scoped, priced and wired 2026-10-10). A money figure the body
                # asserts that NEITHER the question NOR the engine's working contains, and only
                # when the question supplies no figure at all — th_22's live "Kwa mfanyakazi
                # MMOJA: WCF = TZS 50,000 kwa mwaka", invented from a salary nobody gave, which
                # the judge voted CORRECT 5/5.
                #
                # COMPUTE PATH ONLY AND THAT IS THE SOFTNESS. The loose form of this rule — any
                # body figure absent from the working — is 1/14 precise and would delete
                # eval_092's per-head breakdown and eval_395's net pay, the latter being the
                # exact thing its question asked for. The question-has-no-figure gate drops all
                # 13. Priced before wiring over 439 stored replies and 66 gold answers with a
                # working: 1 flag, 0 golds (eval/fidelity/
                # scope_render_body_working_disagreement_2026_10_10.py).
                #
                # ONE TRUE POSITIVE ON 62 PAIRS IS ONE ROW, NOT A RATE. Widening it to the fact
                # path or to figure-bearing questions is a HOLD WITH AN EXPIRY rather than a
                # note, so "until it has seen more" is a decision somebody takes on a date.
                or fidelity.body_states_unsupported_figure(
                    sub.sub_question.text, cleaned, sub.computation.working)
                # D-FIDELITY-11 (2026-11-16): a PAYE band edge assigned to the wrong band ("TZS 760,000 ni kiwango cha pili cha PAYE (8%)"; it is the top of the 20% band). A constant
                # comparison, so it needs no engine result; blanking is safe for the same reason as every rule above -- the working still renders and it has the right band.
                or fidelity.body_misnames_paye_band(cleaned)
                # D-FIDELITY-25b (2026-11-22, founder, three conditions at fidelity.sdl_body_contradicts_verdict): a model sentence whose SDL polarity contradicts the engine's boolean on an UNNEGATED applicability question. Body only; the working renders.
                or fidelity.sdl_body_contradicts_verdict(sub.sub_question.text, cleaned, sub.computation)
                # D-FIDELITY-29 (2026-11-23, founder): NSSF stated as due by the 7th ("Zote mbili zinalipwa ndani ya siku 7", the live SDL+NSSF compute reply). A constant (nssf_payment_deadline: within ONE MONTH), so no engine result is needed; body blanked, the working renders.
                or fidelity.nssf_deadline_misstated(sub.sub_question.text, cleaned)):
            cleaned = ""
            guard = "blanked"
        elif sub.computation is None and fidelity.body_states_wrong_threshold(cleaned, sub.sub_question.text):
            # ⛔ THE FACT PATH CANNOT BE BLANKED, AND THAT IS WHY THIS IS A SECOND BRANCH RATHER
            # THAN ONE MORE `or` ABOVE. _render returns the body alone when there is no
            # computation, so blanking a fact answer returns an EMPTY REPLY. GUARD A's note
            # governs: silence is worse than a wrong answer. The body is REPLACED.
            #
            # This is the branch that reaches eval_347 — a FACT-path question whose live reply on
            # 2026-10-06 was "Kizingiti cha kuanza kutumia EFD ni mauzo ya TZS 11,000,000 (TZS
            # 10M +)", with the CORRECTED index row at rank 1 for both phrasings. Zero index-side
            # headroom, so no retrieval or content change can reach it; the guard layer is the
            # only one that can.
            #
            # IT STOPS THE WRONG ANSWER. IT DOES NOT PRODUCE THE RIGHT ONE. eval_347 goes from a
            # confident fabrication to a non-answer, which still scores as a miss. Said plainly
            # in clarification.wrong_threshold_withheld's docstring so a later reader does not
            # mistake a shrinking wrong-answer count for a rising correct-answer count.
            subject = fidelity.stated_wrong_thresholds(cleaned, sub.sub_question.text)[0][0]
            return dataclasses.replace(
                sub, text=clarification.wrong_threshold_withheld(subject),
                raw_text=sub.text, needs_clarification=True, guard="replaced")
        elif sub.computation is None and fidelity.body_denies_vat_registration_above_threshold(
                sub.sub_question.text, cleaned):
            # D-FIDELITY-12 (2026-11-16): eval_318's VAT limb -- a turnover of TZS 205,000,000 told it "huhitajiwi kusajili VAT". FACT PATH ONLY, and REPLACED not blanked (_render returns the body alone here).
            # The compute path is not wired on purpose: the VAT engine writes its own verdict there and no measured instance of a model body contradicting it exists.
            return dataclasses.replace(
                sub, text=clarification.vat_registration_verdict_withheld(),
                raw_text=sub.text, needs_clarification=True, guard="replaced")
        elif sub.computation is None and fidelity.body_states_wrong_fee_band(
                sub.sub_question.text, cleaned):
            # D-FIDELITY-8 (built, priced and WIRED 2026-10-08). A registration fee stated for
            # the WRONG BAND of BRELA's published share-capital ladder. The live reply gave TZS
            # 290,000 for TZS 2,000,000,000 — the >20M-50M band, with its floor misstated as
            # 5,000,000 — where the ladder gives TZS 600,000.
            #
            # FACT PATH ONLY, and deliberately so. The engine computes no fee, so a compute
            # body cannot carry this defect and there is no measured instance of it there;
            # adding the rule to the compute branch would widen the blast radius on no
            # evidence. That is the mirror of D-FIDELITY-6's note above, which is compute-only
            # for the opposite reason.
            #
            # ⛔ REPLACED, NOT BLANKED, FOR THE SAME REASON AS THE BRANCH ABOVE: _render returns
            # the body alone here, so blanking ships silence. The copy states the RULE rather
            # than a figure — the fee depends on share capital, here are all nine bands, read
            # off your own, confirm the current schedule with BRELA — and it PERFORMS NO BAND
            # SELECTION, so it cannot reproduce the 290,000 error. That structural property is
            # also why stating figures is safe here and is NOT in wrong_threshold_withheld's
            # case: that guard fires on a FABRICATED constant, where any number is a second
            # guess; this one fires on a MISAPPLIED LOOKUP of a real, pinned, already-served
            # table.
            #
            # ⚠️ CONTAINMENT, the same caveat eval_347 carries. It hands over the table instead
            # of the fee: A1 (confident wrong answers) moves, A2 (answered correctly) does not.
            # A trader can find their band in one line, which is why the trade is right for a
            # guard — but it is not an answer, and the gate should not be read as if it were.
            # Priced before wiring over 13,632 rows: 1 flag, 0 in GOLD, and the one flag IS
            # this defect (eval/fidelity/scope_fee_table_guard_2026_10_08.py).
            return dataclasses.replace(
                sub, text=clarification.wrong_fee_band_withheld(),
                raw_text=sub.text, needs_clarification=True, guard="replaced")
        elif sub.computation is None and fidelity.body_contradicts_stated_headcount(
                cleaned, sub.sub_question.text):
            stated = fidelity.stated_headcount(sub.sub_question.text)
            return dataclasses.replace(
                sub, text=clarification.headcount_contradiction(stated),
                raw_text=sub.text, needs_clarification=True, guard="replaced")
        elif sub.computation is None and fidelity.body_contradicts_fixed_figure(
                sub.sub_question.text, cleaned):
            # D-FIDELITY-10 (built and wired 2026-11-16). A FIXED STATUTORY FIGURE the model contradicted although the
            # correct fact was at rank 1: notice 4 days for a monthly employee, severance "+25%", overtime 25%, an annual
            # leave answer that never states 28 days, VAT "kidogo kidogo". REPLACED, not blanked (the fact path returns the
            # body alone, so blanking ships silence), and replaced with the SAME whole statement the model-free route gives:
            # every limb, none selected, no amount computed -- so unlike D-FIDELITY-7 it hands over the right answer.
            # The reply is still a model-path reply (model_calls > 0, guard 'replaced'): never auto-send eligible.
            # The WHOLE body is replaced, so the replacement answers EVERY fixed-statement topic the question names (a two-part
            # question must not lose its second limb), each as its own whole statement.
            topics = [t for t in routing.fixed_statement_topics(sub.sub_question.text) if t != "sector_minimum_wage"]   # a dynamic, route-only topic has no static statement to substitute
            return dataclasses.replace(
                sub, text="\n\n".join(rules_engine.fixed_statement(t).working for t in topics),
                raw_text=sub.text, needs_clarification=False, guard="replaced")
        elif sub.computation is None and fidelity.body_contradicts_constant(sub.sub_question.text, cleaned):
            # D-FIDELITY-13 (2026-11-16, np_13 / np_20 / np_26): a licence-expiry date other than 30 June, a record-keeping period other than 5 years, a TIN application deadline denied or not 15 days. Constants
            # (R19), so no engine result is needed and the fact path is reached. REPLACED with the statement lifted from the locked fact (the fact path cannot be blanked). Still a model-path reply
            # (model_calls > 0, guard 'replaced'): never auto-send eligible.
            topics = [t for t, _ in fidelity.constant_violations(sub.sub_question.text, cleaned)]
            return dataclasses.replace(
                sub, text=clarification.constants_restated(topics),
                raw_text=sub.text, needs_clarification=False, guard="replaced")
        elif sub.computation is None and fidelity.body_contradicts_d15(sub.sub_question.text, cleaned):
            # D-FIDELITY-15 (2026-11-17, s2_04 / s2_17): WCF described as deducted from the employee's wage; input VAT on a passenger car described as claimable. Constants (R19), FACT path, REPLACED with the
            # locked statement. Model-path reply (model_calls > 0, guard 'replaced'): never auto-send eligible.
            topics = [t for t, _ in fidelity.body_contradicts_d15(sub.sub_question.text, cleaned)]
            return dataclasses.replace(
                sub, text=clarification.constants_restated(topics),
                raw_text=sub.text, needs_clarification=False, guard="replaced")
        elif sub.computation is None and fidelity.body_contradicts_d16(sub.sub_question.text, cleaned):
            # D-FIDELITY-16 (2026-11-17): a non-resident dividend at 15%, a company income-tax return deadline of 12 months / 30 September, a flat 15% on severance. Constants (R19), FACT path, REPLACED with the
            # locked statement. Model-path reply (model_calls > 0, guard 'replaced'): never auto-send eligible.
            topics = [t for t, _ in fidelity.body_contradicts_d16(sub.sub_question.text, cleaned)]
            return dataclasses.replace(
                sub, text=clarification.constants_restated_for(sub.sub_question.text, topics),   # 2026-11-25: the replacement covers every limb the question names
                raw_text=sub.text, needs_clarification=False, guard="replaced")
        elif sub.computation is None and fidelity.body_states_derived_levy_amount(sub.sub_question.text, cleaned):
            # D-FIDELITY-13 (np_28, th_22): a shilling amount derived for a payroll levy from a wage nobody gave. D-FIDELITY-9's loose form restricted to the FACT path and to a sentence that DERIVES an amount.
            levies = routing.all_explicit_levies(sub.sub_question.text)
            rate_text = ""
            if len(levies) == 1 and levies[0] in ("sdl", "nssf", "wcf"):
                rate_text = rules_engine.levy_rate_statement(levies[0]).working
            return dataclasses.replace(
                sub, text=clarification.derived_amount_withheld(rate_text),
                raw_text=sub.text, needs_clarification=True, guard="replaced")
        elif sub.computation is None and fidelity.fact_path_wrong_levy_rate(cleaned, fidelity.asked_rate_levies(sub.sub_question.text)):
            # D-FIDELITY-6, FACT-PATH FORM (2026-12-03, founder decision 3: the constant guards on ALL answer paths). A rate for the levy the question ASKED the rate of that the statute does not give it (v2 eval_337: "Kiwango cha mchango wa
            # NSSF ni asilimia 3.5 kwa mfanyakazi"). The UNNARROWED compute-path rule flagged 67 of 3,928 training outputs on this path, most correct (denials, penalties, history), so this form is narrowed (fidelity.fact_path_wrong_levy_rate;
            # priced: eval/results/price_all_paths_guards_2026_12_03.json). REPLACED (a fact body cannot be blanked) by the levy's own rate statement. Model-path reply (guard 'replaced'): never auto-send eligible.
            wrong = list(dict.fromkeys(l for l, _r in fidelity.fact_path_wrong_levy_rate(cleaned, fidelity.asked_rate_levies(sub.sub_question.text))))
            return dataclasses.replace(
                sub, text="\n\n".join(rules_engine.levy_rate_statement(l).working for l in wrong if l in ("sdl", "nssf", "wcf")) or cleaned,
                raw_text=sub.text, needs_clarification=False, guard="replaced")
        elif sub.computation is None and fidelity.body_misnames_paye_band(cleaned):
            # D-FIDELITY-11 on the FACT path (2026-12-03): a PAYE band edge assigned to the wrong band. Priced: 0 flags over 5,752 stored texts (gate replies, gold, side-by-side, 3,928 training outputs), so no false positive was found
            # and no true positive either: wired on the strength of being a constant comparison (R19), planted in tests. REPLACED by the band table rendered from the engine's own constants (clarification.paye_bands_restated).
            return dataclasses.replace(sub, text=clarification.paye_bands_restated(), raw_text=sub.text, needs_clarification=False, guard="replaced")
        elif (getattr(self, "locality_guard", False) and sub.computation is None and cleaned.strip() and not locality.verdict(sub.sub_question.text, cleaned, tuple(str(f) for f in (sub.facts or ())), subject_only=True)[0]):
            # LOCALITY + COVERAGE (founder, 2026-12-02; chike/locality.py). A fact-path body is kept only if (1) every figure in it traces to the facts RETRIEVED for this answer -- to a fact ABOUT the
            # question's subject when it names one -- and (2) for a question naming a listed subject (Class C permit fee, interest / software withholding, a non-citizen employee under GN 487A) a retrieved
            # fact is ABOUT it and carries the figure asked for. The live specimens: Class C fee "TZS 250,000" (an OSHA course fee elsewhere in the index), interest / software WHT "10%" (the RENT rate),
            # AMT on "mapato ghafi" (the fact says turnover), a Kenyan employee answered as a Tanzanian one. REPLACED, not blanked (the fact path returns the body alone: blanking ships silence) by the
            # approved "Sina uhakika na hilo; thibitisha na <authority>". A model-path reply (model_calls > 0, guard 'replaced'): never auto-send eligible.
            from .core_v2 import phrase as _phrase
            return dataclasses.replace(
                sub, text=_phrase.unsure_reply(_phrase.authority_for(sub.sub_question.text)),   # the QUESTION alone: the retrieved facts are the noisy part when a subject is uncovered (the live Class C fee question retrieved an OSHA row and was sent to OSHA)
                raw_text=sub.text, needs_clarification=False, guard="replaced")
        # D-FIDELITY-14 (2026-11-16): a WRONG authority named in the "Thibitisha na ..." tail (np_19 immigration.go.tz on maternity leave, np_12 osha.go.tz on annual leave). REPAIRED, never withheld: one clause changes,
        # nothing is blocked. Applies to every model-written body that reaches here; R25's justification and every exclusion are at fidelity.repair_authority.
        repaired = fidelity.repair_authority(sub.sub_question.text, cleaned)
        # 2026-11-17: two more single-clause repairs (R25 blocks at fidelity.repair_gn605a_issuer and fidelity.repair_licence_authority): a consultancy named as the ISSUER of GN 605A, and a business-licence
        # citation that is BRELA alone or a non-licence authority.
        repaired = fidelity.repair_licence_authority(sub.sub_question.text, fidelity.repair_gn605a_issuer(sub.sub_question.text, repaired))
        # 2026-11-17 (D-FIDELITY-18): a practitioner FIRM named in words as the authority to confirm with ("Thibitisha na VELMA Law au PKF Eastern Africa") is replaced by the topic's authority. R25 block at fidelity.repair_firm_authority.
        repaired = fidelity.repair_firm_authority(sub.sub_question.text, repaired)
        # 2026-11-17 (D-FIDELITY-19): a BACKWARDS comparison between two figures the body itself states ("TZS 216,000,000 ... Hii ni chini ya kiwango cha milioni 200") has its comparator flipped so the sentence is true of its own figures. Constants (R19), fact path included, repaired never withheld. R25 block at fidelity.repair_comparisons.
        repaired = fidelity.repair_comparisons(repaired)
        # 2026-11-17 (D-FIDELITY-21): a wrong GN 605A SECTOR count ("sekta 15"; the Order's First Schedule lists sixteen) is corrected to 16 where the question asks for it. One number changes, nothing is blocked. R25 block at fidelity.repair_gn605a_sector_count.
        repaired = fidelity.repair_gn605a_sector_count(sub.sub_question.text, repaired)
        # 2026-11-17 (D-FIDELITY-17): a personal name in the body that the question and the served facts do not carry is removed (an office, an institution or an Act is never judged). R25 block at fidelity.strip_unsupported_names.
        repaired, _removed_names = fidelity.strip_unsupported_names(repaired, sub.sub_question.text, " ".join(str(f) for f in (sub.facts or ())))
        # 2026-11-22 (D-FIDELITY-26, founder): a figure attached to NHIF is removed (no NHIF rate is held anywhere). R25 block at fidelity.repair_nhif_figures; the unit of removal is the CLAUSE, so the correct NSSF part survives.
        repaired, _nhif_removed = fidelity.repair_nhif_figures(repaired)
        # 2026-11-23 (D-FIDELITY-30, founder): "P9" is Kenyan (KRA) terminology; Tanzania has the withholding certificate. A one-clause repair, nothing blocked. R25 block at fidelity.repair_p9.
        repaired = fidelity.repair_p9(repaired)
        # 2026-11-25 (founder): an out-of-country question never names a foreign authority or URL; ONE sentence is replaced by "wasiliana na mamlaka ya kodi ya nchi husika". R25 block at fidelity.repair_foreign_authority.
        repaired = fidelity.repair_foreign_authority(sub.sub_question.text, repaired)
        if repaired != cleaned:
            cleaned, guard = repaired, (guard or "repaired")
        return dataclasses.replace(sub, text=cleaned, raw_text=sub.text, guard=guard)

    @staticmethod
    def _unproduced_figure_guard(subs: Sequence[SubAnswer]) -> list:
        """D-FIDELITY-31 (2026-11-24, founder: wired ONLY because the pricing showed 0 gold flags and every stored flag read, eval/results/price_d31_2026_11_24.json).

        A compute body that asserts a money figure no engine working of the request produced, and no ONE-STEP arithmetic from the question's figures, rates and counts reaches, is BLANKED (the working still renders: one sentence is lost, never the answer).
        It runs as a pass over ALL compute sub-answers because a sibling levy's figure in this body is NOT an invention, so the support set must hold every sibling's working. The founding specimen is the live SDL+NSSF reply with 'TZS 150,000 kwa mwajiri'.
        A model-free statement (computation 'fixed_statement') has no model body and is skipped.
        """
        comps = [sa for sa in subs if sa.computation is not None]
        if not comps:
            return list(subs)
        workings = " ".join(str(getattr(sa.computation, "working", "") or "") for sa in comps)
        question = " ".join(sa.sub_question.text for sa in comps)
        out = []
        for sa in subs:
            if (sa.computation is not None and getattr(sa.computation, "computation", None) != "fixed_statement"
                    and not sa.needs_clarification and sa.text
                    and fidelity.body_states_unproduced_figure(question, sa.text, workings)):
                sa = dataclasses.replace(sa, text="", guard="blanked")
            out.append(sa)
        return out

    @staticmethod
    def _cross_levy_guard(subs: Sequence[SubAnswer]) -> list:
        """D-FIDELITY-2 — blank a compute body that volunteers a WRONG figure for a SIBLING levy.

        _validate_and_clean checks each body against its own ComputationResult, which cannot see
        a body that restates its own levy correctly while asserting wrong figures for the others
        in the same breath (eval_320: WCF right, SDL and PAYE wrong). This runs as a SECOND pass
        because the sibling results do not exist until every compute part has been answered.

        Blanking is idempotent, so running after the per-levy guard can only ever remove more
        text, never resurrect any. Compute sub-answers only — see the module docstring.
        """
        by_levy = {sa.computation.computation: sa.computation
                   for sa in subs if sa.computation is not None}
        if len(by_levy) < 2:
            return list(subs)                 # nothing to be a sibling OF
        out = []
        for sa in subs:
            if (sa.computation is not None and not sa.needs_clarification and sa.text
                    and fidelity.body_contradicts_siblings(
                        sa.text, {k: v for k, v in by_levy.items()
                                  if k != sa.computation.computation})):
                sa = dataclasses.replace(sa, text="", guard="blanked")
            out.append(sa)
        return out

    # --- Stage 5: merge ----------------------------------------------------

    @staticmethod
    def _render(sub: SubAnswer) -> str:
        if sub.needs_clarification:
            return sub.text.strip()          # real Swahili clarification copy (chike.clarification)
        # For compute answers, append the authoritative deterministic working so
        # the exact figure is guaranteed present regardless of what the model said.
        if sub.computation is not None:
            body = sub.text.strip()
            working = sub.computation.working
            if body:
                return f"{body}\n{working}"
            # ENGINE-ONLY answer (founder, 2026-12-02): the engine's text alone. The fixed verify line is added ONCE, LAST, for the whole reply (see _with_verify_line), never per part and never model-written.
            return working
        return sub.text.strip()

    @staticmethod
    def _with_verify_line(text: str, sub_answers) -> str:
        """Append ONE closing 'Thibitisha na ...' line naming each authority whose engine-only answer is in the reply (founder, 2026-12-02: answer first, the verify line last). Nothing is added to a reply with no
        engine-only part, to a clarification, or when the engine's own text already carries a 'Thibitisha' line."""
        names = [sa.computation.computation for sa in sub_answers
                 if sa.computation is not None and not sa.text.strip() and not sa.needs_clarification and "Thibitisha" not in (sa.computation.working or "")]
        line = clarification.combined_verify_line(names)
        return f"{text}\n{line}" if line and text.strip() else text

    @staticmethod
    def _raw_render(sub: SubAnswer) -> str:
        # Pre-clean counterpart of _render: the raw model generation when one was
        # produced, else the final text (clarification/compute-working have no raw).
        return sub.raw_text or sub.text.strip()

    @staticmethod
    def _fan_out_multi_levy(routed: list) -> list:
        """D-DECOMP-1: expand any compute sub-question that names >=2 levies into one compute
        sub-question per levy (same text, distinct computation_type), preserving order.
        Single-levy compute parts and all fact parts pass through unchanged, so every question
        that did not name multiple levies produces a byte-identical `routed` list. The first
        named levy keeps the position detect_intent already assigned; the remaining levies are
        inserted immediately after it.

        ROUTING-GAP-A (2026-08-22): now fans out on `all_compute_levies`, which enumerates
        NICKNAMED levies as well as explicitly-named ones. Previously this used
        `all_explicit_levies`, so a question reaching compute through a nickname could never
        fan out — measured live on nat_23 ("ile ya mafunzo na ile ya uzeeni"), where the NSSF
        engine computed correctly and SDL was silently dropped. Explicit names still lead the
        list, so any question naming >=2 levies outright fans out exactly as before."""
        out = []
        for sq in routed:
            if sq.kind == "compute" and sq.computation_type != "fixed_statement":   # a fixed statement answers its whole text (SDL+NSSF party, 2026-11-23); fanning it out per levy is what the live model-path did wrong
                levies = routing.all_compute_levies(sq.text)
                if len(levies) >= 2:
                    out.extend(dataclasses.replace(sq, computation_type=lv) for lv in levies)
                    continue
            out.append(sq)
        return out

    def guard_text(self, question: str, text: str, facts: Sequence = ()) -> tuple:
        """THE HARD RULE (founder, 2026-12-02): EVERY final reply, however it was produced (v1-written, phrased, selected), passes ALL the constant / fidelity guards and the locality check before it is sent.
        The v1 path gets them inside `_validate_and_clean`; a v2 reply (phrase / select) never went through that stage, so this runs the SAME stage on the text. -> (text, guard) where guard is
        "" (untouched) | "replaced" | "blanked" | "repaired". It is the production battery, not a copy of it: one method, so a guard added there is applied here by construction.
        `facts` are the facts the text was written from (the locality check and the name guard read them). Fact path only (no computation): an engine answer already went through the stage."""
        sq = SubQuestion(text=question, kind="fact")
        sub = self._validate_and_clean(SubAnswer(sub_question=sq, text=text, facts=tuple(str(f) for f in (facts or ()))))
        return sub.text, sub.guard

    def answer(self, question: str) -> Reply:
        """Full pipeline entry point; stamps `Reply.model_calls` (see Reply). The pipeline itself is `_answer`."""
        before = self._model_calls
        reply = self._answer(question)
        if not reply.refused and fidelity.question_names_nhif(question):   # 2026-11-23 (founder): NHIF named -> keep the answer, append one line (R25 block at fidelity.append_nhif_note)
            reply = dataclasses.replace(reply, text=fidelity.append_nhif_note(question, reply.text))
        calls = None if self._extractor_external else max(0, self._model_calls - before)
        return dataclasses.replace(reply, model_calls=calls)

    def _answer(self, question: str) -> Reply:
        """The pipeline.

        Route-aware merge (ADR 0001 Phase B): decomposition is a RETRIEVAL fan-out that
        RE-COLLAPSES to a single generation whenever every part is fact — matching v15
        run() (decompose -> pool facts -> generate once over the whole message), which is
        what closes the per-fragment Q1 empty-output and Q12 fabricated-turn regressions.
        Per-part generation is kept ONLY where two genuinely different answer sources are
        needed: a compute part goes through the deterministic rules engine (authoritative
        arithmetic, never trusted to the model), while the fact remainder is pooled into a
        single generation over just the fact sub-questions (so it never re-answers the
        compute part or does its sum)."""
        if not self.classify(question):
            return Reply(
                question=question, in_scope=False, refused=True,
                text=REFUSAL_TEXT, raw_text=REFUSAL_TEXT, sub_answers=(),
            )

        routed = [self.route(part) for part in self.decompose(question)]
        # D-DECOMP-1: a compute part that NAMES several levies ("...SDL na NSSF...") routed to
        # only the first (detect_intent -> _explicit_levy), silently dropping the rest
        # (eval_318 lost NSSF). Fan each such part out into one compute per named levy, sharing
        # the part text so each runs its own extraction + rules-engine compute. Fact parts and
        # single-levy compute parts are untouched (byte-identical). This only ADDS compute
        # sub-answers — it never folds a compute part into the pooled fact generation, so the
        # Phase B route-aware merge invariant is preserved.
        routed = self._fan_out_multi_levy(routed)
        compute_parts = [sq for sq in routed if sq.kind == "compute"]
        fact_parts = [sq for sq in routed if sq.kind == "fact"]

        # THE COVERAGE GATE, applied PER PART and only on the fact path.
        #
        # Per part, not wholesale, for two reasons that point the same way. Refusing a whole
        # message because half of it is uncovered DISCARDS a correct answer we already have —
        # and answering it wholesale is the nat_23 failure, where correct NSSF arithmetic
        # shipped with an entire second levy silently absent and no signal that half the
        # question went unanswered. Both mistakes are cured by being explicit about each part.
        #
        # Compute parts are never gated: an engine result is grounded by construction, not by
        # retrieval, which is also why 18 of the 29 correct rows on the natural set come from
        # the deterministic surface.
        if self.coverage_gate:
            covered_fact_parts = [sq for sq in fact_parts if coverage.is_covered(sq.text)]
            uncovered_fact_parts = [sq for sq in fact_parts if sq not in covered_fact_parts]
        else:
            covered_fact_parts, uncovered_fact_parts = fact_parts, []
        refusals = [SubAnswer(sub_question=sq, text=coverage.refusal_text(sq.text),
                              coverage_refused=True)
                    for sq in uncovered_fact_parts]

        if not compute_parts:
            if not uncovered_fact_parts:
                # UNCHANGED PATH, byte-identical: all-fact and all-covered collapses to v15's
                # single whole-question pass over `question` exactly as before. The gate can
                # only alter a message that actually contains an uncovered part, which is what
                # keeps the §5(d) answer-level bar meetable.
                sub_answers = (self._answer_facts_single_pass(
                    [sq.text for sq in fact_parts], question),)
            elif covered_fact_parts:
                # Mixed: generate over the COVERED parts only — never over `question`, or the
                # model would answer the part we just refused — then append the refusals.
                covered_text = " ".join(sq.text for sq in covered_fact_parts)
                sub_answers = tuple(
                    [self._answer_facts_single_pass(
                        [sq.text for sq in covered_fact_parts], covered_text)] + refusals)
            else:
                # Nothing covered: refusals only, and no model call at all.
                sub_answers = tuple(refusals)
        else:
            # Any compute part present -> per-part compute (rules engine), then AT MOST one
            # pooled fact generation over the fact sub-questions only. Compute parts are
            # NEVER folded into the fact generation (that would forfeit the authoritative
            # deterministic figure — the one load-bearing reason per-part generation exists).
            subs = self._unproduced_figure_guard(self._cross_levy_guard(
                [self._resolve_premise(self._exempt_sales_caveat(self._answer_sub(sq), question)) for sq in compute_parts]))   # D-FIDELITY-31 runs after the cross-levy pass
            if covered_fact_parts:
                fact_question = " ".join(sq.text for sq in covered_fact_parts)
                subs.append(self._answer_facts_single_pass(
                    [sq.text for sq in covered_fact_parts], fact_question))
            subs.extend(refusals)
            sub_answers = tuple(subs)

        merged = self._with_verify_line("\n\n".join(self._render(sa) for sa in sub_answers), sub_answers)
        merged_raw = "\n\n".join(self._raw_render(sa) for sa in sub_answers)

        # Merge-time empty guard: a genuinely empty merged reply (every sub-answer came back
        # blank after cleaning) must never be returned silently. Fall back to ONE v15-style
        # whole-question single-pass generation and return that instead.
        if not merged.strip():
            fallback = self._answer_facts_single_pass(
                [sq.text for sq in routed], question)
            sub_answers = (fallback,)
            merged = self._with_verify_line(self._render(fallback), sub_answers)
            merged_raw = self._raw_render(fallback)

        # `refused` is True only when EVERY part was refused. A mixed message answered its
        # covered half, and calling that a refusal would erase the half we got right — which is
        # the same error, in the reporting layer, that per-part gating exists to avoid in the
        # answering layer. `in_scope` stays True: the classifier accepted it; we simply hold no
        # facts on the topic, which is a different statement.
        all_refused = bool(sub_answers) and all(sa.coverage_refused for sa in sub_answers)
        return Reply(
            question=question, in_scope=True, refused=all_refused,
            text=merged, raw_text=merged_raw, sub_answers=sub_answers,
            needs_clarification=any(sa.needs_clarification for sa in sub_answers),
        )
