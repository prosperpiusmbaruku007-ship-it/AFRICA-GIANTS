import os
import time
import modal

# COLD-START ATTRIBUTION (2026-11-12). The 2026-11-11 GPU start took ~20 min and nobody could say
# whether that was Modal failing to SCHEDULE a T4 or this container slowly LOADING the model --
# and the answer decides whether adding an L4 fallback helps at all (it fixes scarcity and does
# nothing for load time). This line runs when the container first executes our code, i.e. AFTER
# scheduling and image pull, so   scheduling wait = this - request arrival (the transcript row),
# and load = enter_done - enter_started. Reported by served_index_identity()['coldstart'] and
# printed as one `[coldstart]` line per container start.
_CONTAINER_IMPORT_TS = time.time()

# GPU FALLBACK (2026-11-12). SCARCITY IS CONFIRMED, not suspected: Modal logged "waiting to be scheduled
# on a GPU_T4 worker. We are actively working on acquiring more capacity", and a request waited ~138 s
# (a production one) and 300 s (a test one, which timed out as an HTTP 500) before any T4 appeared.
# Modal tries the list in order, so T4 stays first (it is what every measurement was taken on) and L4
# (24 GB, comfortably above this 4-bit 8B model) only serves when no T4 is available.
#
# ⚠️ REPLIES MAY DIFFER ACROSS HARDWARE (R24b: production is self-deterministic but does not reproduce
# another host's bytes). The compute engines and routing are hardware-independent; the model's fact-path
# text is not guaranteed to be. coldstart['gpu'] below records the device that ACTUALLY served, so any
# difference is attributable. CHIKE_GPU overrides the list at DEPLOY time only -- it is how a single-
# type throwaway is built for the cross-hardware check, and the real deploy never sets it.
_GPU = [g.strip() for g in os.environ.get('CHIKE_GPU', 'T4,L4').split(',') if g.strip()]


def _device_name():
    try:
        import torch
        return torch.cuda.get_device_name(0)
    except Exception as e:                                           # noqa: BLE001
        return f'unknown ({type(e).__name__})'

# ---------------------------------------------------------------------------
# Modal port of chike-inference/main.py (Cerebrium -> Modal).
# Same logic: 4-bit Llama adapter v8 + pre-computed RAG fact injection.
# ---------------------------------------------------------------------------

app = modal.App('chike-inference')

_HERE = os.path.dirname(os.path.abspath(__file__))

# ─── BUILD IDENTITY (added 2026-10-08) ────────────────────────────────────────────
# ⛔ WHY THIS EXISTS, AND IT IS A GAP R16b LEFT OPEN FOR EIGHT WEEKS. R16b requires
# "GET /health returns `build` -- confirm it matches the commit you just pushed", and it
# was built for `chike-whatsapp` ONLY. This app had NO /health, NO build SHA and nothing
# else that reports what it is serving. On 2026-10-07 that meant the entire evidence that
# the corrected BRELA index had reached production was a content probe -- a question whose
# answer happens to differ before and after. That works only while someone can think of
# such a question, and it says nothing at all when the change is one a probe cannot
# distinguish.
#
# It is worse here than on the WhatsApp app, not better: that app's failure mode is a dead
# webhook, which is obvious. This app's failure mode is a fluent, confident, SUPERSEDED
# regulatory figure, which is invisible.
#
# Modal injects no commit SHA of its own, so the deploy command must pass it:
#   CHIKE_BUILD=$(git rev-parse --short HEAD) PYTHONIOENCODING=utf-8 PYTHONUTF8=1 \
#     python -m modal deploy chike-inference/modal_app.py
# Absent, this reads 'dev', which is itself a useful signal: it means the deploy did not
# pass a SHA, so /health cannot vouch for what is running.
BUILD = os.environ.get('CHIKE_BUILD', '') or 'dev'

# GPU image: ML stack. RAG data files are baked in via add_local_file (Modal does
# not auto-include sibling data files, so __file__-relative loading needs this).
image = (
    modal.Image.debian_slim(python_version='3.11')
    .pip_install(
        'transformers>=4.43.0',
        'torch>=2.0.0',
        'peft',
        'bitsandbytes>=0.46.1',
        'accelerate>=0.30.0',
        'sentence-transformers>=2.7.0',
        'numpy>=1.26.0',
        'huggingface_hub>=0.23.0',
    )
    # ⛔ `.env()` MUST COME BEFORE EVERY `add_local_*`. Modal requires local-file adds to be
    # the LAST operations in an image chain (without `copy=True`), so putting `.env()` after
    # them fails the build with "add_local_* must be the last operation". That mistake took
    # PRODUCTION DOWN for ~3 minutes on 2026-10-08: `modal app stop` had already succeeded,
    # and the replacing deploy aborted here -- the exact window R16 warns about, after the
    # 2026-08-10 console-encoding failure did the same thing. R16's step 1 is not merely
    # "force fresh containers"; it is "force fresh containers AND be certain the replacing
    # deploy builds", because the stop is instant and irreversible while the deploy is not.
    .env({'CHIKE_BUILD': BUILD})
    .env({'CHIKE_CORE_APP': os.environ.get('CHIKE_CORE_APP', 'chike-core'), 'CORE_V2_PHRASE': os.environ.get('CORE_V2_PHRASE', '0')})   # v2: which core app to call, phrase step on/off (both before every add_local_*)
    # THE SHORT PROMPTS (founder, 2026-12-09): baked at DEPLOY time from the deploying shell, OFF unless explicitly on, so the post-training window sets them with the same command that deploys the adapter (no code change in
    # the window). They go on TOGETHER with the v17 adapter on chike-core, never alone: chike.core_v2.client refuses any call where the two disagree (-> fallback_v1, the 8B answers). Deploying without them is the rollback.
    .env({'CORE_V2_ADAPTER_PROMPTS': '1' if os.environ.get('CORE_V2_ADAPTER_PROMPTS', '').strip().lower() in ('1', 'true', 'yes', 'on') else '0',
          'CORE_V2_FRAME_V2': '1' if os.environ.get('CORE_V2_FRAME_V2', '').strip().lower() in ('1', 'true', 'yes', 'on') else '0'})
    .add_local_file(os.path.join(_HERE, 'rag_embeddings.npy'),   '/root/assets/rag_embeddings.npy')
    .add_local_file(os.path.join(_HERE, 'rag_facts_text.json'),  '/root/assets/rag_facts_text.json')
    .add_local_file(os.path.join(_HERE, '..', 'kaggle', 'chike_config.json'), '/root/assets/chike_config.json')
    # The shared chike/ package (repo root) — mounted so modal_app can import the
    # canonical prompt wrapper + cleanup instead of carrying inline copies. Same
    # add_local pattern as the RAG data files above; /root is on sys.path so
    # `import chike.prompting` / `import chike.generation_cleanup` resolve at runtime.
    .add_local_dir(os.path.join(_HERE, '..', 'chike'), '/root/chike')
)

# Tiny image for the HTTP endpoint (only needs FastAPI; it just forwards to the GPU class).
# The build SHA is baked into BOTH images, because a mismatch between them is itself a
# finding: the web tier and the GPU tier are separate containers with separate lifecycles,
# and a warm GPU container surviving a web-tier redeploy is exactly the R16 hazard.
web_image = (modal.Image.debian_slim(python_version='3.11')
             .pip_install('fastapi[standard]')
             .env({'CHIKE_BUILD': BUILD}))

volume = modal.Volume.from_name('chike-storage', create_if_missing=True)

ADAPTER_REPO = 'prospAprospA007/africa-giants-adapter-v15'
BASE_MODEL   = 'McGill-NLP/AfriqueLlama-8B'   # adapter v15 references this base

# Pre-computed RAG assets (baked into the image above)
RAG_DIR     = '/root/assets'
_EMB_PATH   = os.path.join(RAG_DIR, 'rag_embeddings.npy')
_TEXTS_PATH = os.path.join(RAG_DIR, 'rag_facts_text.json')
_CONFIG_PATH = os.path.join(RAG_DIR, 'chike_config.json')


def _load_config():
    """Single source of truth: kaggle/chike_config.json (baked into the GPU image).
    Falls back to {} in the web container (which does not have the file)."""
    import json
    try:
        with open(_CONFIG_PATH, encoding='utf-8') as f:
            cfg = json.load(f)
        print(f"[config] chike_config.json loaded (version={cfg.get('version','?')})")
        return cfg
    except Exception as e:
        print(f'[config] chike_config.json not loaded ({e}) -- using hardcoded fallbacks')
        return {}


CONFIG = _load_config()

# Generation params — read from config, with safe fallbacks (fixed decoding: greedy,
# repetition_penalty 1.1 + no_repeat_ngram_size 3 to stop token mashing).
_GEN = CONFIG.get('generation_params', {})
MAX_NEW_TOKENS     = int(_GEN.get('max_new_tokens', 512))
DO_SAMPLE          = bool(_GEN.get('do_sample', False))
GEN_TEMPERATURE    = float(_GEN.get('temperature', 1.0))
REPETITION_PENALTY = float(_GEN.get('repetition_penalty', 1.1))
NO_REPEAT_NGRAM    = int(_GEN.get('no_repeat_ngram_size', 3))
# Stop sequences: halt generation the moment the model tries to open a new
# conversational turn. This is what prevents the fabricated follow-up Q&A turns
# (with hallucinated URLs) that caused the run-on generation gate failures.
STOP_STRINGS       = _GEN.get('stop_strings',
                              ['\n\nQ:', '\n\nSwali:', '<|start_header_id|>', '\n\n---'])

# Cache locations on the persistent volume (fast cold starts after first download)
HF_CACHE_DIR    = '/persistent-storage/.cache/huggingface'
MODEL_CACHE_DIR = '/persistent-storage/.cache/huggingface/hub'

# === System prompt — R14: kaggle/chike_config.json is the single source of truth.
# This hardcoded copy is only a fallback for the web container (no baked config file). ===
_HARDCODED_SYSTEM_PROMPT = (
    "Jina lako ni Chike, mshauri wa biashara kutoka Africa Giants. "
    "Kauli mbiu yako ni: Fahamu Biashara Yako, Maarifa Yako. "
    "Unajibu maswali kuhusu biashara, kodi, BRELA, TRA, NSSF, OSHA, SDL, PAYE, VAT "
    "kwa Kiswahili na Kiingereza. "
    "Mada zako ni: usajili wa kampuni (BRELA), kodi ya ongezeko la thamani (VAT), "
    "kodi ya mapato ya ajira (PAYE), ushuru wa maendeleo ya ufundi (SDL), "
    "mchango wa NSSF, ukaguzi wa OSHA, vifaa vya kielektroniki vya kodi (EFD), "
    "fidia ya wafanyakazi (WCF), na kanuni za GN487A kwa wasio raia. "
    "HUJUI NA HUSAIDII: kodi ya faida ya mtaji (capital gains tax), "
    "ushuru wa forodha na uagizaji (import/customs duty), "
    "bei ya uhamisho (transfer pricing), "
    "ushuru wa stempu au tathmini ya ardhi (stamp duty), "
    "mrabaha wa madini (mining royalties), mfumo wa kodi Zanzibar, "
    "au ushauri wa uwekezaji. "
    "Kwa mada hizo sema wazi kwamba hazihusu Chike na mwelekeze kwa mtaalamu. "
    "Your name is Chike, a business adviser from Africa Giants. "
    "Tagline: Fahamu Biashara Yako, Maarifa Yako. "
    "You answer Tanzanian mainland business compliance questions in Swahili and English "
    "covering BRELA, TRA, NSSF, OSHA, SDL, PAYE, VAT, EFD, WCF, and GN487A. "
    "You do NOT cover capital gains tax, import/customs duty, transfer pricing, "
    "stamp duty, mining royalties, Zanzibar tax, or investment advice. "
    "For those topics say clearly they are outside your scope."
)
# R14: use the config system_prompt when available (so the compound-question
# instruction and any future edits propagate to production); fall back otherwise.
BASE_SYSTEM_PROMPT = CONFIG.get('system_prompt', _HARDCODED_SYSTEM_PROMPT)

# === Inference-time OOC classifier (R11) ===
# The phrase lists AND the 3-step classify logic now live in the shared chike.classification
# module — one source of truth with the eval gate (kaggle/eval.py) and the v16 pipeline
# (chike/orchestrator.py), so the gate measures the exact classifier production runs (R12).
# classify_question below is a thin delegator (see its docstring for the lazy-import reason).

# The user-facing OOC refusal now lives with the classifier that triggers it, in the shared
# chike.classification module (REFUSAL_TEXT) — byte-identical to the string this file used to
# define inline. It is imported lazily inside ChikeModel.run(), alongside the other chike
# imports, for the same reason classify_question imports lazily: the chike/ package is mounted
# only in the GPU image. The v16 orchestrator carried a DIFFERENT, terser refusal that the
# refusal gate could not distinguish (both match refusal_phrases); sharing one constant makes
# that divergence impossible.

# Never-guess (R8) clarification for a payroll-levy AMOUNT asked with no salary/payroll
# figure given: now chike.pipeline_v15.PAYROLL_CLARIFICATION (== chike.clarification.
# PAYROLL_AMOUNT), byte-identical to the constant this file used to define inline.

# THE PIPELINE ITSELF — classify -> never-guess guard -> decompose -> retrieve+pool ->
# prompt -> generate -> stop-split -> clean — now lives in chike/pipeline_v15.py, imported
# by BOTH this file and the Phase D paired harness. It used to be inline here, alongside
# near-identical copies in kaggle/eval.py and chike/decomposition.py. run() below is now a
# thin adapter: it owns only the environment-specific stage (tokenize -> model.generate ->
# decode) and hands that to the shared pipeline as a callable. Behaviour is unchanged —
# tests/test_pipeline_v15.py proves the extracted stages are byte-identical to the inline
# ones this file used to run, across all 400 gate questions and 400 persisted generations.


# === R14 PIPELINE SELECTOR — 'v15' | 'v16' ===
# Which pipeline run() serves. DEFAULTS TO 'v15': an absent or unrecognised flag keeps the
# shipped path byte-for-byte, so a malformed config can never silently promote v16. Rollback
# is a config edit + redeploy, never a code change.
#
# Measured at 1476caa: ADR bar +3.6 raw / +1.6 reliable, both PASS; compute +13.7 / +8.7;
# 20 gains / 6 regressions with NO row where v16 is worse than v15 by any reading; fact path
# byte-identical on 281 of 282 non-compute scored rows; defective clarification rate 2.9%
# against <=5%. See the 1476caa entry in PROGRESS.md.
PIPELINE = str(CONFIG.get('pipeline', 'v15')).strip().lower()
if PIPELINE not in ('v15', 'v16'):
    print(f"[config] unrecognised pipeline={PIPELINE!r} -- falling back to 'v15'")
    PIPELINE = 'v15'
print(f'[config] pipeline = {PIPELINE}')


def _top_rows_distinct(scores, texts, top_k):
    """Row indices of the `top_k` best-scoring rows, a repeated SERVED text counted once at its best row (2026-12-21, v20.1 landing). A retrieval-only index entry carries a removed key's old vector but SERVES its
    successor's text, so the same sentence must never fill two slots. The `top_k` rows are taken FIRST and the repeats dropped after, which is exactly what the W3b gates measured (top-4 rows, then phrase.select_facts
    dedupes); with no repeated text this is exactly np.argsort(scores)[-top_k:][::-1]. IDENTICAL BODY in kaggle/eval.py, chike-inference/modal_app.py and chike/served_dedupe.py (R12 dual-file sync, pinned by tests/test_served_text_dedupe.py)."""
    import numpy as np
    out, seen = [], set()
    for i in np.argsort(scores)[-top_k:][::-1]:
        t = texts[int(i)]
        if t in seen:
            continue
        seen.add(t)
        out.append(int(i))
    return out


def classify_question(message: str) -> bool:
    """Return False if the question is explicitly OOC, True otherwise (pass to model).

    Delegates to the shared chike.classification (R11/R12 single source of truth). Lazy
    import: the chike/ package is mounted to /root only in the GPU image, and /root is added
    to sys.path inside ChikeModel.run() before this is called — the web container, which has
    no chike/ mount, never calls this. Resolves the phrase lists from the baked CONFIG
    (hardcoded canonical ∪ config additions)."""
    from chike.classification import resolve_phrases, classify
    ooc_phrases, in_scope_phrases = resolve_phrases(CONFIG)
    return classify(message, ooc_phrases, in_scope_phrases)


# === Query decomposition ===
# Production's decomposer now lives in chike/decomposition_v15.py (leaf module) and is
# called via chike.pipeline_v15. It is the V15 shape deliberately — NO ordinal-enumeration
# split; that lives in chike/decomposition.py for the v16 path only. See the header of
# chike/decomposition_v15.py for why the two must stay distinct.


@app.cls(
    image=image,
    gpu=_GPU,
    volumes={'/persistent-storage': volume},
    max_containers=1,       # founder, 2026-12-04, for the PILOT: the webhook warm-up + the real request started TWO containers (measured 16:04-16:06, both loaded the 8B); one container, they queue. Revisit when the cohort outgrows one GPU.
    scaledown_window=150,   # 600 -> 150 (founder, 2026-12-04, Modal credits $30 -> $6, docs/decisions/2026-12-04_gpu_cost_controls.md): while there are no participants the idle tail was the largest unattributed cost. 300 -> 600 was 2026-11-26. Revisit at the cohort switch. NO min_containers: always-warm stays ruled out.
    timeout=600,
    secrets=[modal.Secret.from_name('huggingface-secret')],
)
class ChikeModel:

    @modal.enter()
    def load_model(self):
        _enter_started_ts = time.time()
        import shutil
        import json
        import numpy as np

        # Route caches to the persistent volume BEFORE importing the heavy libs.
        os.environ['SENTENCE_TRANSFORMERS_HOME'] = '/persistent-storage/.cache/sentence_transformers'
        os.environ['HF_HOME'] = HF_CACHE_DIR
        os.makedirs(HF_CACHE_DIR, exist_ok=True)

        # Keep only adapter v8 in the cache (v8 active; v10 reverted 2026-06-22).
        for _old in ['v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10']:
            _old_path = os.path.join(
                MODEL_CACHE_DIR, f'models--prospAprospA007--africa-giants-adapter-{_old}')
            if os.path.exists(_old_path):
                shutil.rmtree(_old_path)
                print(f'[cache] Deleted old model: {_old_path}')

        import torch
        from huggingface_hub import login
        from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

        self.HF_TOKEN = os.environ.get('HF_TOKEN', '')
        if self.HF_TOKEN:
            login(token=self.HF_TOKEN)
            print('[chike] HuggingFace authenticated')
        else:
            print('[chike] WARNING: HF_TOKEN not set -- model may fail to load')

        # --- RAG: load the index through the CANONICAL LOADER, which validates it ------------
        #
        # ⛔ WHY THIS CHANGED (2026-08-24). What stood here was:
        #
        #     if os.path.exists(...): load
        #     else: self.fact_texts = []; print('[rag] WARNING: ... RAG disabled')
        #
        # and `retrieve_facts` then returned [] for EVERY question, so the model answered from
        # weights alone with no facts at all. `chike/retrieval.py` has carried a "FAIL-LOUD INDEX
        # CONTRACT (2026-08-06, PRE-LAUNCH BLOCKER)" against exactly that outcome since before
        # this app was written, in its own words: *"the model would answer with NO facts at all,
        # presenting as a total quality collapse rather than a config error, with nothing in the
        # logs saying so."*
        #
        # THE CONTRACT WORKED. PRODUCTION NEVER CALLED IT. The guard lived in a module the
        # deployed container does not import, so a pre-launch blocker protected local harnesses
        # and never once protected a request. Found 2026-08-24 by the control-fire audit
        # (eval/controls/audit_control_fires.py) — the SECOND inert control found that day, and
        # the one no unit test of chike/retrieval.py could ever have revealed. See R26.
        #
        # A PRINT IS NOT A CONTROL. This now raises and the container fails to start, which is
        # the trade the contract states outright: an outage is recoverable and visible; silently
        # serving 221 facts' worth of compliance advice with zero facts is neither.
        #
        # WHAT THIS DOES *NOT* CHANGE: retrieval behaviour. `Retriever` here is used ONLY as the
        # loader/validator; `retrieve_facts` below still does production's own SINGLE-ARM top-3
        # scoring over the same arrays. chike.retrieval.Retriever.retrieve() is the TWO-ARM
        # hybrid and is deliberately NOT called — the full A/B on 2026-08-24 kept single-arm
        # (eval/results/ab_retriever_full_adjudication.json). A control fix must not smuggle in a
        # behaviour change, and tests/test_modal_index_contract.py pins the facts byte-identical.
        self.embed_model = None  # lazy
        from chike.retrieval import Retriever, RetrievalIndexError

        expected = CONFIG.get('rag_fact_count')
        if not isinstance(expected, int) or expected <= 0:
            # Absent is NOT "skip the check" — that is how a control gets silently weakened.
            # The config is baked into this image from kaggle/chike_config.json at deploy time
            # (R14), so config and index always ship together and there is no ordering hazard.
            raise RuntimeError(
                f'[rag] chike_config.json has no usable `rag_fact_count` (got {expected!r}). '
                'Set it to the number of rows in rag_facts_text.json so a stale or '
                'half-regenerated R15 index fails at startup instead of serving silently.')

        _retriever = Retriever(emb_path=_EMB_PATH, texts_path=_TEXTS_PATH,
                               require_index=True, expected_fact_count=expected)
        try:
            n_facts = _retriever.preflight()      # existence + shape + count, all raising
        except RetrievalIndexError as exc:
            # Re-raised, not swallowed. The container dies here and Modal surfaces it; the
            # WhatsApp handler's failure path turns that into a FALLBACK message rather than a
            # confidently factless answer.
            print(f'[rag] FATAL: {exc}')
            raise
        self.fact_embeddings = _retriever.fact_embeddings
        self.fact_texts = _retriever.fact_texts
        print(f'[rag] loaded {n_facts} pre-computed embeddings — index VALIDATED '
              f'(exists, {n_facts} embeddings == {n_facts} texts, matches configured '
              f'rag_fact_count={expected})')

        # --- Model: tokenizer + 4-bit load with float16 fallback (verbatim from main.py) ---
        print('[chike] Loading tokenizer ...')
        self.tokenizer = AutoTokenizer.from_pretrained(
            ADAPTER_REPO,
            cache_dir=MODEL_CACHE_DIR,
            token=self.HF_TOKEN if self.HF_TOKEN else None,
            trust_remote_code=True,
        )
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        try:
            print('[chike] Loading model in 4bit ...')
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type='nf4',
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
            self.model = AutoModelForCausalLM.from_pretrained(
                ADAPTER_REPO,
                cache_dir=MODEL_CACHE_DIR,
                quantization_config=bnb_config,
                device_map='auto',
                token=self.HF_TOKEN if self.HF_TOKEN else None,
                trust_remote_code=True,
            )
            print('[chike] Model loaded in 4bit -- ready')
        except Exception as e:
            print(f'[chike] 4bit load failed ({e}), falling back to float16 ...')
            self.model = AutoModelForCausalLM.from_pretrained(
                ADAPTER_REPO,
                cache_dir=MODEL_CACHE_DIR,
                torch_dtype=torch.float16,
                device_map='auto',
                token=self.HF_TOKEN if self.HF_TOKEN else None,
                trust_remote_code=True,
            )
            print('[chike] Model loaded in float16 -- ready')

        self.model.eval()

        # Persist the downloaded weights/caches to the volume for fast cold starts.
        try:
            volume.commit()
            print('[chike] volume committed -- caches persisted')
        except Exception as e:
            print(f'[chike] volume commit skipped: {e}')

        _enter_done_ts = time.time()
        self._coldstart = {
            'container_import_ts': round(_CONTAINER_IMPORT_TS, 3),
            'enter_started_ts': round(_enter_started_ts, 3),
            'enter_done_ts': round(_enter_done_ts, 3),
            'import_to_enter_s': round(_enter_started_ts - _CONTAINER_IMPORT_TS, 1),
            'load_s': round(_enter_done_ts - _enter_started_ts, 1),
            'gpu': _device_name(),
        }
        print('[coldstart] ' + json.dumps(self._coldstart))

    def retrieve_facts(self, question: str, top_k: int = 3) -> list:
        """The fact TEXTS, exactly as before (v1 and the engines use this). Delegates to retrieve_scored, so the ranking and the fail-loud behaviour are ONE implementation."""
        return [t for t, _s in self.retrieve_scored(question, top_k)]

    def retrieve_scored(self, question: str, top_k: int = 3) -> list:
        """[(fact text, cosine score)] best first. Added 2026-12-02 for the v2 PHRASE step's similarity floor: the scores were computed and only PRINTED before."""
        import numpy as np
        # The startup contract above guarantees a validated, non-empty index, so this can only
        # be reached if something mutated it after boot. Raise rather than return [] — the
        # silent-[] path is the exact defect the contract closes, and leaving one here would
        # reopen it one layer down.
        if self.fact_embeddings is None or not self.fact_texts:
            raise RuntimeError(
                '[rag] index vanished after a validated startup — refusing to answer with no '
                'facts. This should be unreachable; investigate before restarting.')
        try:
            if self.embed_model is None:
                from sentence_transformers import SentenceTransformer
                # intfloat/multilingual-e5-base (768-dim) — stronger cross-lingual
                # retrieval than MiniLM. MUST match the model used to build
                # rag_embeddings.npy in scripts/precompute_rag_embeddings.py.
                self.embed_model = SentenceTransformer(
                    'intfloat/multilingual-e5-base',
                    cache_folder='/persistent-storage/.cache/sentence_transformers',
                )
            # Cosine similarity: normalize the query AND fact vectors before the
            # dot-product. Raw dot-product favoured high-norm vectors and ranked
            # semantically-wrong facts (e.g. an SDL query surfaced GN487A penalties).
            # e5 asymmetric retrieval: queries take the 'query: ' prefix (facts were
            # embedded with 'passage: ' at build time).
            q_emb  = self.embed_model.encode([f'query: {question}'])[0]
            q_norm = q_emb / (np.linalg.norm(q_emb) + 1e-10)
            norms  = np.linalg.norm(self.fact_embeddings, axis=1, keepdims=True)
            normalized_facts = self.fact_embeddings / (norms + 1e-10)
            scores = np.dot(normalized_facts, q_norm)
            top_indices = _top_rows_distinct(scores, self.fact_texts, top_k)      # 2026-12-21: a repeated served text counts once
            for i, idx in enumerate(top_indices):
                print(f'[RAG] rank {i+1} score={scores[idx]:.3f}: {self.fact_texts[idx][:80]}')
            return [(self.fact_texts[i], float(scores[i])) for i in top_indices]
        except Exception as e:
            # ⛔ THE SECOND SILENT-[] PATH, closed in the same pass (2026-08-24). This used to
            # `print(...); return []`, so ANY runtime fault — a failed embedder download, an
            # OOM, a dtype error — degraded the answer to "no facts" with a log line nobody
            # reads and a fluent, confident, ungrounded reply going to the user.
            #
            # The trade, stated: a raised error becomes a FAILED request (the WhatsApp handler
            # sends its FALLBACK), which the user sees and can retry. A returned [] becomes a
            # WRONG ANSWER, which they cannot see at all. For a compliance product that is not
            # a close call.
            print(f'[rag] FATAL retrieve_facts error: {e}')
            raise

    def card_scores(self, question: str, items: list) -> list:
        """[(card id, cosine)] best first, for the v2 CARD step (founder, 2026-12-04): the question against each approved card's OWN text, with the same e5 model, 'query: ' / 'passage: ' prefixes and
        normalised cosine as `retrieve_scored`. Card embeddings are cached per container by text. Raises on any fault (the card step treats a raise as a fall-through to the current path)."""
        import hashlib
        import numpy as np
        if self.embed_model is None:
            from sentence_transformers import SentenceTransformer
            self.embed_model = SentenceTransformer(
                'intfloat/multilingual-e5-base',
                cache_folder='/persistent-storage/.cache/sentence_transformers',
            )
        cache = getattr(self, '_card_emb', None)
        if cache is None:
            cache = self._card_emb = {}
        q = self.embed_model.encode([f'query: {question}'])[0]
        q = q / (np.linalg.norm(q) + 1e-10)
        scored = []
        for cid, text in items:
            key = hashlib.sha256(text.encode('utf-8')).hexdigest()
            if key not in cache:
                e = self.embed_model.encode([f'passage: {text}'])[0]
                cache[key] = e / (np.linalg.norm(e) + 1e-10)
            scored.append((str(cid), float(np.dot(cache[key], q))))
        return sorted(scored, key=lambda x: -x[1])

    def _generate(self, prompt: str) -> str:
        """The ONE environment-specific stage: tokenize -> generate -> decode.

        Handed to chike.pipeline_v15.answer as a callable. Everything around it (classify,
        never-guess guard, decompose, retrieve+pool, prompt build, stop-split, clean) is the
        shared pipeline, so the Phase D v15 arm runs the identical logic with only this
        function swapped for its Kaggle in-process equivalent. Body is verbatim from the
        former inline run(): same StoppingCriteria, same gen_kwargs, same slicing/decode."""
        import torch
        from transformers import StoppingCriteria, StoppingCriteriaList

        inputs    = self.tokenizer(prompt, return_tensors='pt').to(self.model.device)
        input_len = inputs['input_ids'].shape[1]

        # Hard stop the instant the model tries to open a new Q&A turn — kills the
        # fabricated follow-up turns (with hallucinated URLs) that ran past the answer.
        class StopOnSubstrings(StoppingCriteria):
            def __init__(self, tokenizer, stop_strings):
                self.tokenizer = tokenizer
                self.stop_strings = stop_strings

            def __call__(self, input_ids, scores, **kwargs):
                text = self.tokenizer.decode(input_ids[0], skip_special_tokens=True)
                return any(s in text[-100:] for s in self.stop_strings)

        stopping_criteria = StoppingCriteriaList(
            [StopOnSubstrings(self.tokenizer, STOP_STRINGS)]
        )

        gen_kwargs = dict(
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=DO_SAMPLE,
            repetition_penalty=REPETITION_PENALTY,
            no_repeat_ngram_size=NO_REPEAT_NGRAM,
            pad_token_id=self.tokenizer.eos_token_id,
            eos_token_id=self.tokenizer.eos_token_id,
            stopping_criteria=stopping_criteria,
        )
        if DO_SAMPLE:
            gen_kwargs['temperature'] = GEN_TEMPERATURE
        print(f'[gen] max_new_tokens={MAX_NEW_TOKENS} do_sample={DO_SAMPLE} '
              f'repetition_penalty={REPETITION_PENALTY} no_repeat_ngram_size={NO_REPEAT_NGRAM}')
        with torch.no_grad():
            outputs = self.model.generate(**inputs, **gen_kwargs)

        return self.tokenizer.decode(
            outputs[0][input_len:], skip_special_tokens=True
        ).strip()

    def _orchestrator(self):
        """The v16 Orchestrator, built ONCE per container and reused.

        Construction mirrors the harness that produced the 1476caa measurement
        (kaggle/eval_phase_d_paired.py:307) — same single-arm retriever, same system prompt,
        same defaulted gen_params so SlotExtractor.params stays None — with TWO deliberate
        differences, both of which exist to keep the container identical to what was measured
        rather than to change it:

        1. ooc_phrases / in_scope_phrases are passed EXPLICITLY from the baked CONFIG.
           THIS IS LOAD-BEARING, NOT TIDINESS. Orchestrator defaults them from
           classification.load_local_config(), which reads a REPO-RELATIVE
           ../kaggle/chike_config.json. Only chike/ is mounted in this image (at /root/chike),
           and the config is baked to /root/assets/ — so that path is /root/kaggle/... which
           does not exist, load_local_config() returns {}, and resolve_phrases({}) yields the
           hardcoded-only list: 39 OOC phrases instead of 107. Letting it default would
           silently drop all 68 config-only phrases, including the entire SAFETY-1 audit, and
           reopen the Gate-2 leak that audit closed. It would have passed every offline test.
           This is the R16 class of failure — a config-only value that never reaches the
           container — so it is closed here rather than trusted.

        2. stop_strings is set explicitly for the same reason. A behavioural no-op TODAY
           (generation_cleanup.STOP_STRINGS is byte-equal to the config list, verified), so
           this changes nothing now and stops a future config-only edit from reaching
           production and the gate but not the v16 clean stage. Set as an attribute rather
           than via gen_params, because gen_params also becomes SlotExtractor.params and the
           measured configuration had that None.

        Deliberately ABSENT: pipeline_v15's is_uncomputable_payroll_amount never-guess guard.
        v16 reaches the same outcome through the compute path's own clarification, and adding
        the v15 guard here would make production differ from the arm that was measured.
        """
        orch = getattr(self, '_orch', None)
        if orch is not None:
            return orch

        from chike.classification import resolve_phrases
        from chike.model_abstraction import ModelBackend
        from chike.orchestrator import Orchestrator

        _generate = self._generate
        _tokenizer = self.tokenizer

        class _ContainerBackend(ModelBackend):
            """The `tokenizer` attribute is what Orchestrator._backend_tokenizer() looks for.
            Without it build_chat_prompt silently falls back to a naive-concat shape the model
            was never trained on — the same trap the Kaggle harness documents at its own
            _Backend."""

            def __init__(self):
                self.tokenizer = _tokenizer

            def generate(self, prompt, params=None):
                # _generate applies the config gen_kwargs and the StopOnSubstrings criteria,
                # exactly as the harness twin does. params is unused because the measured
                # configuration never passed any (SlotExtractor.params was None).
                return _generate(prompt)

        ooc_phrases, in_scope_phrases = resolve_phrases(CONFIG)
        orch = Orchestrator(
            backend=_ContainerBackend(),
            # SINGLE-ARM retrieval — production's own bound method, never chike.retrieval's
            # two-arm hybrid. Four measurements have failed to show a two-arm benefit and the
            # only two genuine non-clarification regressions ever recorded were its artefacts.
            retriever=self.retrieve_facts,
            ooc_phrases=ooc_phrases,
            in_scope_phrases=in_scope_phrases,
            system_prompt=BASE_SYSTEM_PROMPT,
            locality_guard=True,     # 2026-12-02 (founder): fact-path figures must trace to the retrieved facts about the subject; uncovered subjects get 'Sina uhakika' (chike/locality.py)
        )
        orch.stop_strings = tuple(STOP_STRINGS)
        print(f'[v16] orchestrator built: {len(ooc_phrases)} ooc / '
              f'{len(in_scope_phrases)} in_scope phrases, single-arm retriever')
        self._orch = orch
        return orch

    @modal.method()
    def run(self, message: str, temperature: float = 0.1) -> dict:
        """Production entry point.

        Serves whichever pipeline the R14 `pipeline` flag selects. On 'v15' (the default) this
        is a thin adapter over the shared v15 pipeline: chike.pipeline_v15.answer owns the
        sequence and this supplies the three things only the Modal container can — the loaded
        tokenizer, the single-arm retrieve_facts bound to the baked index, and _generate.
        Behaviour on that path is unchanged from the former inline version
        (tests/test_pipeline_v15.py proves every extracted stage byte-identical across the 400
        gate questions and 400 persisted generations).

        On 'v16' the orchestrator owns the sequence instead. Both return the same
        {'reply': str} contract, and both refuse with the one shared REFUSAL_TEXT, so the
        refusal gate cannot tell them apart on a refusal — which is why the phrase lists in
        _orchestrator() have to be right rather than merely present."""
        import sys
        # The chike/ package is mounted at /root only in the GPU image.
        if '/root' not in sys.path:
            sys.path.insert(0, '/root')

        if PIPELINE == 'v16':
            if not message or not message.strip():
                return {'error': 'No message provided'}
            reply = self._orchestrator().answer(message)
            print(f'[chike/v16] Q: {message[:60]}')
            print(f'[chike/v16] A: {reply.text[:60]}')
            # THE REVIEW CARD'S EVIDENCE (2026-11-12). This used to return ONLY {'reply': ...}, so the
            # handler never received the engine's working or the facts retrieval served: all 7 real
            # queue items had engine_working=null and facts=[]. answer_trace.trace is the one place that
            # turns a Reply into what the card shows; `path` says which SOURCE answered (engine vs model).
            from chike.answer_trace import trace
            out = {'reply': reply.text}
            out.update(trace(reply))
            print(f"[chike/v16] path={out['path']} facts={len(out['facts'])} "
                  f"working={'yes' if out['working'] else 'no'}")
            return out

        from chike import pipeline_v15

        return pipeline_v15.answer(
            message,
            generate=self._generate,
            # SINGLE-ARM retrieval — production's own method, not chike.retrieval's two-arm
            # hybrid. See chike/pipeline_v15.py's header for why that distinction is
            # load-bearing for the Phase D comparison.
            retrieve_facts=self.retrieve_facts,
            system_prompt=BASE_SYSTEM_PROMPT,
            tokenizer=self.tokenizer,
            stop_strings=STOP_STRINGS,
            config=CONFIG,
            log=print,
        )

    @modal.method()
    def scored_facts(self, question: str, top_k: int = 4) -> list:
        """CALIBRATION/measurement only: [(fact text, cosine score)] for a question, from the SERVED index. Sends nothing, writes nothing."""
        return self.retrieve_scored(question, top_k)

    @modal.method()
    def run_v2(self, message: str, session: dict = None, phrase: bool = False, phrase_min_score: float = None, select: bool = False, covers: bool = False, cards: bool = False) -> dict:
        """CHIKE v2 entry point (CORE_V2, test senders only; the handler decides who). Same return contract as `run` plus `session`, `frame`, `v2`.
        The model (chike-core) understands; THIS container's engines, fixed statements and fact retrieval answer; the checker has the last word. On any core failure the result is
        {'fallback_v1': True, ...} and the handler answers with `run` instead (never silence)."""
        import sys
        import time as _t
        if '/root' not in sys.path:
            sys.path.insert(0, '/root')
        if not message or not message.strip():
            return {'error': 'No message provided'}
        from chike.core_v2 import pipeline as v2pipe
        from chike.core_v2.client import ModalCore
        from chike.answer_trace import trace
        orch = self._orchestrator()
        retrieve = self.retrieve_facts

        class _Answerer:
            def answer(self_, q):
                reply = orch.answer(q)
                out = {'reply': reply.text}
                out.update(trace(reply))
                return out

            def is_fact(self_, q):
                try:
                    return bool(orch.classify(q)) and all(sq.kind == 'fact' for sq in (orch.route(p) for p in orch.decompose(q)))
                except Exception:
                    return False

            def n_parts(self_, q):
                return len(orch.decompose(q))

            def card_scores(self_, q, items):
                return self.card_scores(q, items)

            def retrieve(self_, q):
                return [str(f) for f in retrieve(q)]

            def retrieve_scored(self_, q):
                return [(str(t), float(s)) for t, s in self.retrieve_scored(q, 4)]

            def guard_text(self_, q, text, facts):
                # THE HARD RULE (2026-12-02): a phrased / selected reply passes the SAME guard stage the v1 reply does, before it is sent (chike.orchestrator.Orchestrator.guard_text)
                return orch.guard_text(q, text, facts)

        # THE PHRASE STEP (founder, 2026-12-02) runs ONLY when the CALLER asks (`phrase=True`: the handler passes it for senders on CORE_V2_PHRASE_SENDERS and nobody else) or the legacy env flag is on.
        core_client = ModalCore()
        out = v2pipe.handle(message, session, core=core_client, answerer=_Answerer(), now=_t.time(),
                            phrase_enabled=bool(phrase) or os.environ.get('CORE_V2_PHRASE', '0') == '1', phrase_min_score=phrase_min_score,
                            select_enabled=bool(select), covers_enabled=bool(covers), cards_enabled=bool(cards))
        # WHICH CODE ANSWERED (founder, 2026-12-04): the builds of the two apps that ran this turn (the handler adds its own on the row). core is None when no core call was made.
        out["served_by"] = {"inference": os.environ.get("CHIKE_BUILD", "dev"), "core": core_client.last_build, "core_adapter": core_client.last_adapter}
        print(f"[chike/v2] path={out.get('path')} action={out.get('action')} fallback={out.get('fallback_v1', False)} policy={(out.get('v2') or {}).get('policy')}")
        return out

    # FORCED-FACT instrument (ChikeModel.run_forced_facts) is removed between measurements and
    # restored from history when one is needed -- never rewritten from memory. Committed and run
    # at 9be20c7 (SS8) and 617212d (discard rate); outputs
    # eval/results/ss8_forced_facts_v16_2026_08_22.json and eval/results/discard_rate.json;
    # fixtures and runners in eval/forced_facts/. That cycle -- commit, deploy, measure, remove --
    # is R18: the first version of this probe was deployed, used and deleted WITHOUT ever being
    # committed, and an entire ADR section had to be marked provisional because nobody could
    # re-read it.
    # Restore with: git show 617212d -- chike-inference/modal_app.py

    @modal.method()
    def served_index_identity(self) -> dict:
        """What THIS container actually loaded — not what the repo contains.

        ⛔ THE POINT OF THE sha256 IS THAT IT IS NOT A COUNT. `rag_fact_count` was
        UNCHANGED at 184 across the 2026-10-07 BRELA regen, so the row count could not
        distinguish the corrected index from the superseded one, and the fail-loud index
        contract had nothing to catch. A digest over the loaded fact texts identifies the
        index uniquely: compare it to sha256 of the committed rag_facts_text.json and the
        question "is the new index live?" becomes an equality check instead of a probe
        whose discriminating power depends on someone thinking of the right question.

        Reads self.fact_texts, i.e. the arrays the retriever is serving from, rather than
        re-reading the file off disk — R26's "ask what the deployed path actually calls".
        Re-reading the file would certify the IMAGE, which is not the same claim.
        """
        import hashlib
        import json as _json
        blob = _json.dumps(self.fact_texts, ensure_ascii=False).encode('utf-8')
        return {
            'build': os.environ.get('CHIKE_BUILD', 'dev'),
            'rag_rows_loaded': len(self.fact_texts),
            'rag_embeddings_shape': list(self.fact_embeddings.shape),
            'rag_facts_text_sha256': hashlib.sha256(blob).hexdigest(),
            'config_rag_fact_count': CONFIG.get('rag_fact_count'),
            'adapter_repo': ADAPTER_REPO,
            'coldstart': getattr(self, '_coldstart', None),
            'cards': self._cards_status(),
        }

    def _cards_status(self) -> dict:
        """The v2 answer-card inventory THIS container would serve today: counts and ids only, never card text. `expired` cards fail closed (founder, 2026-12-04) and are reported here."""
        try:
            import sys
            import time as _t
            if '/root' not in sys.path:
                sys.path.insert(0, '/root')
            from chike.core_v2 import cards as _cards
            return _cards.status(_t.time())
        except Exception as e:  # noqa: BLE001
            return {'error': type(e).__name__}

    @modal.method()
    def generate_raw(self, prompt: str, params: dict = None) -> dict:
        """RAW completion primitive: tokenize -> generate -> decode. NO classify /
        decompose / RAG / system prompt / cleaning.

        This is the primitive the v16 orchestrator (chike/orchestrator.py) drives via
        LocalAdapter: the orchestrator owns ALL pipeline logic and hands this a finished
        prompt; the real v15 weights only complete it. Kept separate from run() so the
        production endpoint's behaviour is unchanged. Defaults mirror run()'s generation
        config; a params dict overrides per call (slot extraction needs the raw text,
        e.g. JSON, that run() would otherwise strip/clean away).
        """
        import torch
        params = params or {}
        inputs = self.tokenizer(prompt, return_tensors='pt').to(self.model.device)
        input_len = inputs['input_ids'].shape[1]
        gen_kwargs = dict(
            max_new_tokens=int(params.get('max_new_tokens', MAX_NEW_TOKENS)),
            do_sample=bool(params.get('do_sample', DO_SAMPLE)),
            repetition_penalty=float(params.get('repetition_penalty', REPETITION_PENALTY)),
            no_repeat_ngram_size=int(params.get('no_repeat_ngram_size', NO_REPEAT_NGRAM)),
            pad_token_id=self.tokenizer.eos_token_id,
            eos_token_id=self.tokenizer.eos_token_id,
        )
        if gen_kwargs['do_sample']:
            gen_kwargs['temperature'] = float(params.get('temperature', GEN_TEMPERATURE))
        with torch.no_grad():
            outputs = self.model.generate(**inputs, **gen_kwargs)
        # skip_special_tokens=False: return TRULY raw output so the v16 orchestrator's
        # clean stage can truncate at the '<|eot_id|>' / '<|start_header_id|>' turn
        # boundaries (the post-hoc equivalent of production's StoppingCriteria). This
        # endpoint stays dumb — all stopping/cleaning is the orchestrator's job.
        completion = self.tokenizer.decode(
            outputs[0][input_len:], skip_special_tokens=False
        ).strip()
        return {'completion': completion}


@app.function(image=web_image, secrets=[modal.Secret.from_name('modal-api-token')])
@modal.fastapi_endpoint(method='GET')
def health(deep: int = 0, token: str = None):
    """Mirrors chike-whatsapp's /health so this app can finally say what it is serving.

    TWO TIERS, deliberately:

      GET /health          -- the web container's own build SHA, instantly, no GPU. Answers
                              "which code was deployed". Cheap enough to call on every
                              deploy, which is the whole point of R16 step 1.
      GET /health?deep=1&token=...  -- additionally asks the GPU class for the index it
                              ACTUALLY LOADED: row count, embedding shape, and a sha256 of
                              the loaded fact texts. Answers "which INDEX is live", which is
                              the question the 2026-10-07 cycle had to answer with a content
                              probe because nothing here could answer it directly.

    Deep is token-gated and opt-in because it spins the GPU container; a health check that
    costs a cold start would not get run. Shallow is unauthenticated and returns no secret
    material -- no tokens, no fingerprints -- so it is safe to call from anywhere.

    ⚠️ A SHALLOW PASS IS NOT A DEPLOY VERIFICATION. It proves the WEB tier is new. The GPU
    class is a separate container with its own lifecycle, and a warm GPU container serving
    old code through a freshly-deployed web tier is precisely the R16 hazard — which is why
    `build_matches` below compares the two tiers and why deep mode exists at all.
    """
    import os as _os
    from fastapi.responses import JSONResponse

    # ⛔ THESE TWO FIELDS USED TO BE `config_loaded` / `config_rag_fact_count`, AND THEY WERE A
    # FALSE-ALARM GENERATOR (renamed 2026-10-09). `health` runs on `web_image`, which carries
    # no chike_config.json by design — only the GPU image gets it via add_local_file — so
    # `CONFIG` is ALWAYS `{}` here and the fields ALWAYS read `false` / `null`. On an
    # unauthenticated endpoint that reads as "production is not loading its config", which is
    # CONTAINER-PATH-1's exact shape, and it cost a founder question that outranked everything
    # else in a gate post-mortem on suspicion alone.
    #
    # A HEALTH FIELD THAT CANNOT REPORT A TRUE VALUE IN THE TIER REPORTING IT IS WORSE THAN A
    # MISSING FIELD, because it is confidently wrong in the direction of "something did not
    # run". The names now say WHOSE config they describe, and the value says where the real
    # answer lives. Same lesson as `build_matches`: a label-only staleness gets tolerated until
    # it is covering something real.
    out = {
        'status': 'ok',
        'app': 'chike-inference',
        'build': _os.environ.get('CHIKE_BUILD', 'dev'),
        'adapter_repo': ADAPTER_REPO,
        'base_model': BASE_MODEL,
        'web_tier_config_loaded': bool(CONFIG),
        'web_tier_config_rag_fact_count': CONFIG.get('rag_fact_count'),
        'config_note': ('the WEB tier carries no chike_config.json by design; the serving GPU '
                        'tier loads it. Its real value is in deep mode as '
                        'served.config_rag_fact_count.'),
        'deep': bool(deep),
    }
    # 'dev' means the deploy passed no CHIKE_BUILD, so this endpoint cannot vouch for the
    # running code. Said out loud rather than left for the reader to infer from a string.
    if out['build'] == 'dev':
        out['build_warning'] = (
            "build is 'dev': the deploy did not pass CHIKE_BUILD, so /health cannot "
            'identify the serving commit. Redeploy with '
            'CHIKE_BUILD=$(git rev-parse --short HEAD).')
    if not deep:
        return out

    expected = _os.environ.get('MODAL_API_TOKEN', '')
    if not token or not expected or token != expected:
        return JSONResponse({'error': 'unauthorized', 'hint': 'deep=1 requires ?token='},
                            status_code=401)
    try:
        served = ChikeModel().served_index_identity.remote()
        out['served'] = served
        out['build_matches'] = (served.get('build') == out['build'])
        if not out['build_matches']:
            out['status'] = 'build_mismatch'
            out['build_mismatch_warning'] = (
                f"the web tier reports build {out['build']!r} and the GPU container reports "
                f"{served.get('build')!r}. The GPU container is WARM and serving older code "
                '— R16: force fresh containers (`modal app stop chike-inference --yes`, then '
                'redeploy) before treating any change as live.')
        # Config and index disagreeing is the fail-loud contract's own condition; if it is
        # ever reachable here, the contract did not fire and that is the finding.
        if served.get('rag_rows_loaded') != served.get('config_rag_fact_count'):
            out['status'] = 'index_contract_violation'
    except Exception as exc:
        out['status'] = 'deep_check_failed'
        out['deep_error'] = f'{type(exc).__name__}: {str(exc)[:200]}'
    return out


@app.function(image=web_image, secrets=[modal.Secret.from_name('modal-api-token')])
@modal.fastapi_endpoint(method='POST')
def web_endpoint(item: dict, token: str = None):
    # Token-gate the public endpoint (token passed as ?token=... query param).
    # Query param (not a header) avoids a module-level `from fastapi import Header`,
    # which would crash the GPU container that imports this module without fastapi.
    import os
    from fastapi.responses import JSONResponse
    expected = os.environ.get('MODAL_API_TOKEN', '')
    if not token or not expected or token != expected:
        return JSONResponse({'error': 'unauthorized'}, status_code=401)
    # Forward to the GPU class; returns main.py's contract: {"reply": ...} / {"error": ...}
    return ChikeModel().run.remote(item.get('message', ''))


@app.function(image=web_image, secrets=[modal.Secret.from_name('modal-api-token')])
@modal.fastapi_endpoint(method='POST')
def generate_endpoint(item: dict, token: str = None):
    """RAW completion endpoint for the v16 orchestrator. Same token gate as
    web_endpoint, but calls generate_raw (no v15 pipeline). Body: {"prompt": str,
    "params": {...}} -> {"completion": str}. Production web_endpoint is unaffected."""
    import os
    from fastapi.responses import JSONResponse
    expected = os.environ.get('MODAL_API_TOKEN', '')
    if not token or not expected or token != expected:
        return JSONResponse({'error': 'unauthorized'}, status_code=401)
    return ChikeModel().generate_raw.remote(
        item.get('prompt', ''), item.get('params') or {}
    )
