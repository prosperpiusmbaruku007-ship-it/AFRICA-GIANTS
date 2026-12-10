import os
import shutil
import json

# Must be set before sentence_transformers is imported (lazy, in _get_embed_model)
os.environ['SENTENCE_TRANSFORMERS_HOME'] = '/persistent-storage/.cache/sentence_transformers'

# Route HF cache to persistent storage for fast cold starts.
# v8 is the active adapter; v10 reverted pending better training data (2026-06-22).
HF_CACHE_DIR    = '/persistent-storage/.cache/huggingface'
MODEL_CACHE_DIR = '/persistent-storage/.cache/huggingface/hub'
os.environ['HF_HOME'] = HF_CACHE_DIR
os.makedirs(HF_CACHE_DIR, exist_ok=True)

# Delete all adapter caches except v8
for _old in ['v3', 'v4', 'v5', 'v6', 'v7', 'v9', 'v10']:
    _old_path = f'/persistent-storage/.cache/huggingface/hub/models--prospAprospA007--africa-giants-adapter-{_old}'
    if os.path.exists(_old_path):
        shutil.rmtree(_old_path)
        print(f'[cache] Deleted old model: {_old_path}')

import torch
import numpy as np
from huggingface_hub import login
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

ADAPTER_REPO = "prospAprospA007/africa-giants-adapter-v8"
HF_TOKEN     = os.environ.get("HF_TOKEN", "")

if HF_TOKEN:
    login(token=HF_TOKEN)
    print("[chike] HuggingFace authenticated")
else:
    print("[chike] WARNING: HF_TOKEN not set -- model may fail to load")


# === RAG: load pre-computed embeddings from repo (no startup embedding computation) ===
# Facts are embedded locally via scripts/precompute_rag_embeddings.py and committed.
# Only the query embedding runs at inference time (lazy, cached after first call).

_BASE       = os.path.dirname(os.path.abspath(__file__))
_EMB_PATH   = os.path.join(_BASE, 'rag_embeddings.npy')
_TEXTS_PATH = os.path.join(_BASE, 'rag_facts_text.json')

fact_embeddings = None
fact_texts      = []
_embed_model    = None


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        from sentence_transformers import SentenceTransformer
        _embed_model = SentenceTransformer(
            'paraphrase-multilingual-MiniLM-L12-v2',
            cache_folder='/persistent-storage/.cache/sentence_transformers',
        )
    return _embed_model


def load_rag_index():
    global fact_embeddings, fact_texts
    if os.path.exists(_EMB_PATH) and os.path.exists(_TEXTS_PATH):
        fact_embeddings = np.load(_EMB_PATH)
        with open(_TEXTS_PATH, encoding='utf-8') as f:
            fact_texts = json.load(f)
        print(f'[rag] loaded {len(fact_texts)} pre-computed embeddings from repo')
    else:
        print('[rag] WARNING: rag_embeddings.npy not found -- RAG disabled')
        print('[rag] Run: python scripts/precompute_rag_embeddings.py')


def retrieve_facts(question: str, top_k: int = 3) -> list:
    if fact_embeddings is None or not fact_texts:
        return []
    try:
        model  = _get_embed_model()
        q_emb  = model.encode([question])
        scores = np.dot(fact_embeddings, q_emb.T).flatten()
        top_indices = np.argsort(scores)[-top_k:][::-1]
        return [fact_texts[i] for i in top_indices]
    except Exception as e:
        print(f"[rag] retrieve_facts error: {e}")
        return []


load_rag_index()


# === System prompt ===

BASE_SYSTEM_PROMPT = (
    "Jina lako ni Chike, mshauri wa biashara kutoka Africa Giants. "
    "Kauli mbiu yako ni: Fahamu Biashara Yako, Maarifa Yako. "
    "Unajibu maswali kuhusu biashara, kodi, BRELA, TRA, NSSF, "
    "OSHA, SDL, PAYE, VAT kwa Kiswahili na Kiingereza. "
    "Kama swali liko nje ya mada yako sema wazi kwamba halijui "
    "na mwelekeze kwa TRA au mshauri aliyehitimu. "
    "Your name is Chike, a business adviser from Africa Giants. "
    "Tagline: Fahamu Biashara Yako, Maarifa Yako. "
    "You answer Tanzanian business, tax, and compliance questions "
    "in Swahili and English. "
    "If a question is outside your knowledge say so clearly "
    "and direct the user to TRA or a qualified adviser."
)

_model     = None
_tokenizer = None


def get_model():
    global _model, _tokenizer
    if _model is None:
        print("[chike] Loading tokenizer ...")
        _tokenizer = AutoTokenizer.from_pretrained(
            ADAPTER_REPO,
            cache_dir=MODEL_CACHE_DIR,
            token=HF_TOKEN if HF_TOKEN else None,
            trust_remote_code=True,
        )
        if _tokenizer.pad_token is None:
            _tokenizer.pad_token = _tokenizer.eos_token

        try:
            print("[chike] Loading model in 4bit ...")
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
            _model = AutoModelForCausalLM.from_pretrained(
                ADAPTER_REPO,
                cache_dir=MODEL_CACHE_DIR,
                quantization_config=bnb_config,
                device_map="auto",
                token=HF_TOKEN if HF_TOKEN else None,
                trust_remote_code=True,
            )
            print("[chike] Model loaded in 4bit -- ready")
        except Exception as e:
            print(f"[chike] 4bit load failed ({e}), falling back to float16 ...")
            _model = AutoModelForCausalLM.from_pretrained(
                ADAPTER_REPO,
                cache_dir=MODEL_CACHE_DIR,
                torch_dtype=torch.float16,
                device_map="auto",
                token=HF_TOKEN if HF_TOKEN else None,
                trust_remote_code=True,
            )
            print("[chike] Model loaded in float16 -- ready")

        _model.eval()
    return _model, _tokenizer


def run(message: str, temperature: float = 0.1):
    if not message or not message.strip():
        return {"error": "No message provided"}

    model, tokenizer = get_model()

    relevant_facts = retrieve_facts(message)
    if relevant_facts:
        facts_block = "\n".join(f"- {f}" for f in relevant_facts)
        enriched_system = (
            BASE_SYSTEM_PROMPT
            + "\n\nUKWELI ULIOTHIBITISHWA KWA SWALI HILI:\n"
            + facts_block
            + "\n\nTumia ukweli huu. Usibuni takwimu ambazo hazipo hapa."
        )
        print(f"[rag] injected {len(relevant_facts)} facts for: {message[:50]}")
    else:
        enriched_system = BASE_SYSTEM_PROMPT

    messages = [
        {"role": "system", "content": enriched_system},
        {"role": "user",   "content": message.strip()},
    ]

    try:
        prompt = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,   # ignored by a template that does not use it (byte-identical for Llama); keeps a Qwen3 tokenizer from opening a <think> block
        )
    except Exception:
        prompt = (
            f"<|begin_of_text|>"
            f"<|start_header_id|>system<|end_header_id|>\n\n"
            f"{enriched_system}<|eot_id|>"
            f"<|start_header_id|>user<|end_header_id|>\n\n"
            f"{message.strip()}<|eot_id|>"
            f"<|start_header_id|>assistant<|end_header_id|>\n\n"
        )

    inputs    = tokenizer(prompt, return_tensors="pt").to(model.device)
    input_len = inputs["input_ids"].shape[1]

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=300,
            temperature=temperature,
            do_sample=True,
            repetition_penalty=1.3,
            no_repeat_ngram_size=4,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )

    new_tokens = outputs[0][input_len:]
    reply = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

    for stop in ["<|start_header_id|>", "User:", "Mtumiaji:"]:
        if stop in reply:
            reply = reply.split(stop)[0].strip()

    print(f"[chike] Q: {message[:60]}")
    print(f"[chike] A: {reply[:60]}")

    return {"reply": reply}
