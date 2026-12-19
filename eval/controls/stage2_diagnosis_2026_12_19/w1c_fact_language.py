# -*- coding: utf-8 -*-
"""W1c (language of the SHOWN FACTS). Hypothesis (founder, 2026-12-20): the writer garbles when it must translate an ENGLISH served fact into Swahili.
PRE-REGISTERED in docs/decisions/2026-12-20_round_v20_plan.md section 11 and fixed in this docstring BEFORE any number existed (committed before the first run).

(a) CLASSIFICATION OF A FACT TEXT, fixed rule. Tokens = lower-cased letter runs of 2+ letters. en = number of tokens in EN_FUNC (a fixed list of English function words), sw = number in SW_FUNC (a fixed list of Swahili function words);
    sw_share = sw / (en + sw). Swahili if sw_share >= 0.75, English if sw_share <= 0.25, otherwise mixed. A text with en + sw == 0 is UNCLASSIFIED: it is reported by count and key, and it counts as NOT English/mixed in (b) (a choice that works against the hypothesis).
    Applied to all 373 served index rows (counts and the key list of English/mixed rows are written out).
(b) POPULATION: replies WRITTEN BY THE WRITER (the Qwen adapter's phrased answer), from the stage-2 v19 run, EXCLUDING the 27 W1 writer rows (and therefore the 11 flagged rows, which are among them):
      valid_split    : the `answer` of every valid-split ANSWER row whose prediction says covers = true with a non-empty answer; the shown facts are the numbered facts in that row's own prompt.
      gate400        : rows whose recorded path is exactly `fact:v2` (the phrase step's accepted answer); the shown facts are the production selector's output for the question (a retrieval replay: Kaggle CPU cell, hard stop on the baseline reproduction).
      holdout_v1/v2, conversation_v1/v2 : NO reply in these suites was written by the writer (their fact paths are `fact` = the v1 answer under the covers gate, and `fact:v2:covers:unsure`); the counts are reported, the population is empty.
    Per reply: any_en_or_mixed = at least one shown fact is English or mixed. OOV words per reply = the w1b_oov count over the SAME 4,699-type vocabulary (secondary: train answers + approved statements + spec + served index text) and the SAME exclusions.
    Per group (all shown facts Swahili/unclassified vs any English/mixed shown fact): replies, mean OOV rate per reply, share of replies with >= 2 OOV words.
(c) DECISION RULE (founder): if the share with >= 2 OOV words is AT LEAST 2x higher in the any-English/mixed group AND that group has >= 30 replies, then "rewrite the English/mixed served rows as approved Swahili statements" becomes a v20 workstream (W3b), authored by the clean fact session, founder-approved, one batched regen. Otherwise the hypothesis is rejected and recorded.
    The rule is evaluated per population (valid split; gate400) and the two are not pooled. A zero share in the Swahili group with a non-zero share in the other group is reported with the counts, never as an infinite ratio.
LIMITS written now: the OOV screen is weak (it marks real inflections; W1b found it cannot separate garbled from merely different Swahili); the valid split is training-distribution rows and its shown facts are the dataset builder's, not retrieval's; replies with English words copied from an English fact are NOT OOV here because the served index text is part of the vocabulary.
Counts and ids only; no reply text is written."""
import collections, json, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
OUT = os.path.join(D, "w1c_fact_language_out.json")
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z")

EN_FUNC = frozenset("""the of and to is in for on with by not are that this be as at or from it an which under per must shall may within after before each any all was were has have if than then their they its no only but when where who will can does do you your we our
 also into other such both either between same more less these those been being would should could about over upon whose whom there here""".split())
SW_FUNC = frozenset("""na ya wa kwa ni la za cha vya katika au si hii huo hizo ile hiyo kuwa pia ila lakini kama huu hizi zile ndani sana tu je ndio bila hadi kila yake wake wao yao kwenye ambao ambayo ambaye hayo hapo hawa wale nini gani ngapi lini wapi bado hata kabla baada tangu kuhusu wakati mpaka zaidi chini juu pamoja ikiwa iwapo
 hakuna kuna mara yote wote lazima anaweza unaweza inaweza mimi wewe yeye sisi nyinyi wao huyo hao hili hilo lile lao letu lako langu""".split())
_TOK = re.compile(r"[^\W\d_]{2,}", re.U)


def fact_class(text):
    """-> 'swahili' | 'english' | 'mixed' | 'unclassified'. PURE; the fixed rule of the module docstring."""
    toks = [t.lower() for t in _TOK.findall(text or "")]
    en, sw = sum(t in EN_FUNC for t in toks), sum(t in SW_FUNC for t in toks)
    if en + sw == 0:
        return "unclassified"
    share = sw / (en + sw)
    return "swahili" if share >= 0.75 else "english" if share <= 0.25 else "mixed"


def index_classes():
    sys.path.insert(0, REPO)
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts, keys, _ = build_fact_texts()
    cls = {k: fact_class(t) for k, t in zip(keys, texts)}
    return keys, texts, cls


def oov_count(reply, vocab):
    from w1b_oov import counted_tokens
    toks = counted_tokens(reply)
    bad = sum(1 for t in toks if t not in vocab)
    return bad, len(toks)


def compare(items):
    """items: list of (any_en_or_mixed: bool, oov_words: int, counted_words: int). -> per-group stats and the pre-registered decision. PURE."""
    def stats(sel):
        sel = [x for x in sel if x[2] > 0]
        n = len(sel)
        return {"replies": n, "mean_oov_rate": round(sum(x[1] / x[2] for x in sel) / n, 4) if n else None, "share_ge2_oov": round(sum(x[1] >= 2 for x in sel) / n, 4) if n else None, "n_ge2_oov": sum(x[1] >= 2 for x in sel)}
    sw, en = stats([x for x in items if not x[0]]), stats([x for x in items if x[0]])
    ratio = None if not sw["share_ge2_oov"] else round(en["share_ge2_oov"] / sw["share_ge2_oov"], 3) if en["share_ge2_oov"] is not None else None
    higher2x = (en["share_ge2_oov"] is not None and sw["share_ge2_oov"] is not None and (en["share_ge2_oov"] >= 2 * sw["share_ge2_oov"]) and en["share_ge2_oov"] > 0)
    fires = bool(higher2x and en["replies"] >= 30)
    return {"all_shown_swahili_or_unclassified": sw, "any_english_or_mixed": en, "ratio_share_ge2": ratio, "english_group_replies_ge_30": en["replies"] >= 30, "workstream_W3b_fires": fires}


def parse_prompt_facts(user_content):
    m = re.search(r"UKWELI ULIOTHIBITISHWA[^\n]*\n(.*?)\n\s*Toa JSON", user_content or "", re.S)
    if not m:
        return []
    return [re.sub(r"^\d+\.\s*", "", ln).strip() for ln in m.group(1).split("\n") if re.match(r"^\d+\.\s", ln)]


def valid_split(vocab, exclude=frozenset(), gold=False):
    V = [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8")]
    P = json.load(open(os.path.join(RUN, "eval_out_gpu0", "valid_predictions_vllm_awq.json"), encoding="utf-8"))["predictions"]
    items, skipped = [], collections.Counter()
    for r in V:
        if r["kind"] != "answer" or r["id"] in exclude:
            continue
        pr = P.get(r["id"])
        try:
            o = json.loads(pr) if isinstance(pr, str) else pr
        except Exception:
            skipped["unparseable_prediction"] += 1; continue
        if not isinstance(o, dict) or o.get("covers") is not True or not str(o.get("answer") or "").strip():
            skipped["not_a_writer_answer"] += 1; continue
        msgs = r["messages"] if isinstance(r["messages"], list) else []
        user = next((m["content"] for m in msgs if m.get("role") == "user"), "")
        facts = parse_prompt_facts(user)
        if not facts:
            skipped["no_facts_in_prompt"] += 1; continue
        any_en = any(fact_class(f) in ("english", "mixed") for f in facts)
        text = o["answer"]
        if gold:                                   # POST-HOC CONTROL (not part of the pre-registered rule): the dataset's own target answer for the SAME rows, to separate vocabulary/topic differences between the groups from the writer
            last = next((m for m in reversed(msgs) if m.get("role") == "assistant"), None)
            try:
                text = json.loads(last["content"]).get("answer", "")
            except Exception:
                text = ""
        bad, n = oov_count(text, vocab)
        items.append((any_en, bad, n))
    return items, dict(skipped)


def suites_with_no_writer_reply():
    """Counts, per hold-out / conversation suite, of fact-path turns by the recorded path tag; none is `fact:v2` (the writer's accepted answer)."""
    A0, A1 = os.path.join(RUN, "eval_out_gpu0", "harness_artifacts"), os.path.join(RUN, "eval_out_gpu1", "harness_artifacts")
    out = {}
    for name, f, key in (("holdout_v1", os.path.join(A0, "holdout_v1_v2_qwen17_v19_vllm_awq.json"), None), ("holdout_v2", os.path.join(A0, "holdout_v2_v2_qwen17_v19_vllm_awq.json"), None),
                         ("conversation_v1", os.path.join(A1, "core_cp4_suite_qwen17_v19_vllm_awq.json"), "v2_results"), ("conversation_v2", os.path.join(A1, "core_cp4_suite_v2suite_qwen17_v19_vllm_awq.json"), "v2_results")):
        d = json.load(open(f, encoding="utf-8"))
        rows = d[key] if key else [r for v in d.values() if isinstance(v, list) for r in v if isinstance(r, dict) and "turns" in r]
        c = collections.Counter(str(t.get("path")) for r in rows for t in r["turns"] if str(t.get("path")).startswith("fact"))
        out[name] = {"fact_path_turns_by_tag": dict(c), "writer_written_turns_(path_exactly_fact:v2)": c.get("fact:v2", 0)}
    return out


def main_local():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, D)
    import w1b_oov as O
    keys, texts, cls = index_classes()
    counts = collections.Counter(cls.values())
    vocab = O.build_vocab(True)
    w27 = set(json.load(open(os.path.join(D, "s19_writer_subtypes_hand.json"), encoding="utf-8"))["labels"])
    items, skipped = valid_split(vocab, exclude=w27)
    res = {"_what": "W1c, local part: the index classification (a) and the valid-split population (b)/(c). The gate400 part is the Kaggle cell (gate400 shown facts need a retrieval replay).",
           "vocab_size": len(vocab), "index_rows": len(keys), "index_class_counts": dict(counts),
           "english_keys": sorted(k for k, c in cls.items() if c == "english"), "mixed_keys": sorted(k for k, c in cls.items() if c == "mixed"), "unclassified_keys": sorted(k for k, c in cls.items() if c == "unclassified"),
           "valid_split": {"excluded_w1_ids": len(w27), "skipped": skipped, **compare(items)}, "valid_split_POST_HOC_gold_control_not_part_of_the_rule": compare(valid_split(vocab, exclude=w27, gold=True)[0]), "suites_with_no_writer_reply": suites_with_no_writer_reply()}
    json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
    print("index:", dict(counts)); print("valid_split:", json.dumps(res["valid_split"])); print("no-writer suites:", {k: v["writer_written_turns_(path_exactly_fact:v2)"] for k, v in res["suites_with_no_writer_reply"].items()})
    return res


def main_gate400(strict=True):
    """The gate400 part of W1c (Kaggle CPU cell): the shown facts of each writer-written gate400 reply come from a retrieval replay with the production selector. HARD STOP (exit 3, nothing written, nothing uploaded) unless the baseline reproduces
    the recorded run on every row that kept a phrase diagnostic (best score to 0.002; stored n_facts exactly; the implied check of selector_grid_v19.implied_check where none was stored)."""
    import hashlib
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, os.getcwd()); sys.path.insert(0, D)
    import numpy as np
    import w1b_oov as O
    import selector_grid_v19 as G
    ts, es = G.sha256_file("kaggle/rag_facts_text.json"), G.sha256_file("kaggle/rag_embeddings.npy")
    print("index text sha256 %s... | embeddings sha256 %s..." % (ts[:8], es[:8]))
    if not ts.startswith(G.INDEX_PIN) or not es.startswith(G.EMB_PIN):
        raise SystemExit("REFUSED: the index in this checkout is not the pinned R15 v19 index; nothing was run")
    texts = json.load(open("kaggle/rag_facts_text.json", encoding="utf-8"))
    emb = np.load("kaggle/rag_embeddings.npy")
    assert emb.shape == (len(texts), 768) and len(texts) == 373
    from scripts.precompute_rag_embeddings import build_fact_texts
    bt, bk, _ = build_fact_texts()
    if list(bt) != list(texts):
        raise SystemExit("REFUSED: build_fact_texts() does not reproduce the pinned index text")
    keys = list(bk)
    cls = {k: fact_class(t) for k, t in zip(keys, texts)}
    from chike.core_v2 import phrase as PH
    from chike import locality as LOC
    nf = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    live = {r["id"]: r for r in json.load(open("eval/results/gate_production_0e11c3d.json", encoding="utf-8"))["rows"]}
    run = json.load(open("eval/results/runs/qwen17_v19_vllm_awq_20261219T064144Z/eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(G.EMBED_MODEL)
    ids = sorted(live)
    base = {}
    chk = collections.Counter()
    for i in ids:
        qe = model.encode(["query: " + live[i]["question_sw"]])[0]
        cos = [float(x) for x in np.dot(nf, qe / (np.linalg.norm(qe) + 1e-10))]
        base[i] = G.select_prod(cos, 3, 0.03, 0.80, PH)
        rp = ((run[i].get("v2") or {}).get("phrase")) if i in run else None
        if not (rp and "best_score" in rp):
            continue
        chk["checked"] += 1
        chk["best_score_match"] += abs(float(rp["best_score"]) - max(cos[j] for j in G.top_by(cos, 4))) <= 0.002
        if "n_facts" in rp:
            chk["exact_checked"] += 1
            chk["exact_match"] += rp["n_facts"] == len(base[i])
        else:
            chk["implied_checked"] += 1
            chk["implied_match"] += G.implied_check(rp, [texts[j] for j in base[i]], live[i]["question_sw"], LOC.coverage)
    ok = chk["checked"] > 0 and chk["best_score_match"] == chk["checked"] and chk["exact_match"] == chk["exact_checked"] and chk["implied_match"] == chk["implied_checked"]
    print("baseline reproduction: %s -> %s" % (dict(chk), "OK" if ok else "FAILED"))
    if strict and not ok:
        open("/kaggle/working/w1c_gate400_STOPPED.json" if os.path.isdir("/kaggle/working") else "w1c_gate400_STOPPED.json", "w", encoding="utf-8").write(json.dumps({"STOPPED": True, "reproduction": dict(chk)}))
        print("=" * 100)
        print("STOP: THE BASELINE DOES NOT REPRODUCE THE RECORDED RUN. Nothing was evaluated or uploaded.")
        print("=" * 100)
        raise SystemExit(3)
    vocab = O.build_vocab(True)
    hand = os.path.join(D, "s19_writer_subtypes_hand.json")
    w27 = set(json.load(open(hand, encoding="utf-8"))["labels"]) if os.path.exists(hand) else set()
    items, ids_used, tags = [], [], collections.Counter()
    for i in ids:
        if i in w27 or i not in run or str(run[i].get("path")) != "fact:v2":
            continue
        cl = [cls[keys[j]] for j in base[i]]
        any_en = any(c in ("english", "mixed") for c in cl)
        bad, n = oov_count(run[i].get("reply", ""), vocab)
        items.append((any_en, bad, n))
        ids_used.append(i)
        tags.update(cl)
    res = {"what": "W1c gate400 part (retrieval replay shown facts), counts only", "baseline_reproduction": dict(chk), "excluded_w1_ids": len(w27), "writer_written_replies": len(items), "shown_fact_classes": dict(tags),
           "gate400": compare(items), "any_english_or_mixed_ids": [i for i, it in zip(ids_used, items) if it[0]], "head": os.popen("git rev-parse HEAD").read().strip()}
    print(json.dumps(res["gate400"]))
    print("shown fact classes:", dict(tags), "| writer-written replies:", len(items))
    blob = json.dumps(res, ensure_ascii=False, indent=1)
    open("/kaggle/working/w1c_gate400.json" if os.path.isdir("/kaggle/working") else "w1c_gate400.json", "w", encoding="utf-8").write(blob)
    try:
        from kaggle_secrets import UserSecretsClient
        tok = UserSecretsClient().get_secret("AFRICA_GIANTS")
    except Exception:
        tok = ""
    print("[auth] token %s" % ("present" if tok else "MISSING"))
    if not tok:
        print("no Kaggle secret here: the JSON is written locally only, NOTHING uploaded")
        return res
    from huggingface_hub import HfApi, CommitOperationAdd
    api = HfApi(token=tok)
    api.create_repo(G.HUB_REPO, repo_type="dataset", private=True, exist_ok=True)
    info = api.create_commit(G.HUB_REPO, repo_type="dataset", operations=[CommitOperationAdd(path_in_repo="stage2_v19/w1c_gate400_2026_12_20.json", path_or_fileobj=blob.encode("utf-8"))], commit_message="W1c gate400 (ids, counts only)")
    print("uploaded stage2_v19/w1c_gate400_2026_12_20.json (%d bytes, sha256 %s...) in commit %s" % (len(blob.encode("utf-8")), hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12], str(info.oid)[:10]))
    return res


if __name__ == "__main__":
    main_local()
