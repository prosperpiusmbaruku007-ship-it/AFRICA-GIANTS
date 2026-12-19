# -*- coding: utf-8 -*-
"""W1b (writer language quality), part (a): out-of-vocabulary (OOV) word rate per reply on gate400, v19 vs v18 vs live.
Pre-registered in docs/decisions/2026-12-20_round_v20_plan.md section 9 BEFORE any number existed. Descriptive: the decision rule of W1b is on the founder's blind read (part b), not on this.

VOCABULARY, fixed in advance (founder, 2026-12-20): every word type found in (1) the ANSWER strings of datasets/qwen17_v19/train.jsonl (kind == "answer": the assistant JSON's `answer` field), (2) the approved-statement batches docs/answer_statements/batch_*.md,
(3) the behaviour spec docs/chike_behaviour_spec.md. Its size and sha256 (of the sorted, newline-joined word list) are written to the output.
SECONDARY vocabulary (reported beside, labelled): the same plus the served index text kaggle/rag_facts_text.json, because both writers were HANDED those texts; the primary vocabulary favours v19/v18 over live (the live writer was trained on a different corpus), the secondary reduces that bias. Neither contains any gate400 gold/answer text.
WORD: a maximal run of letters (and an inner apostrophe), lower-cased. NOT counted (excluded before the test): URLs/domains, any token containing a digit, any token that is capitalised or all-caps in the reply (names and acronyms), tokens of 1-2 letters, and the fixed English-loanword list below.
Per system: mean OOV rate per reply (OOV words / counted words, replies with 0 counted words are skipped), the share of replies with >= 1 OOV word, the number of replies. Reads rows' reply text and writes counts only (no reply text, no word list of the replies)."""
import hashlib, json, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
V19 = os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z", "eval_out_gpu1", "gate400_vllm_awq.json")
V18 = os.path.join(REPO, "eval", "results", "runs", "qwen17_v18_vllm_awq_20261215T034546Z", "eval_out_gpu1", "gate400_vllm_awq.json")
LIVE = os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w1b_oov_out.json")

LOANWORDS = frozenset("""return returns invoice invoices business payroll withholding threshold deadline online email whatsapp mobile money software hardware license licence company limited
 tax taxes vat paye sdl nssf wcf osha efd tin tra brela cma ppra account bank cash cheque check certificate form forms file filing system app web website internet portal login password
 supplier supplier customer clients client staff manager director shareholder shareholders partner partnership sole proprietor proprietorship fee fees penalty fine rate rates base basic net gross
 salary wage wages bonus allowance overtime contract notice leave severance employer employee employees workers worker order notice schedule section act regulation regulations gazette""".split())
_WORD = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.U)
_URL = re.compile(r"(?:https?://\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:go\.tz|or\.tz|co\.tz|ac\.tz|com|org|net|info|tz)\b\S*)", re.I)


def vocab_words(text):
    return {m.group(0).lower() for m in _WORD.finditer(text or "")}


def counted_tokens(text):
    """-> list of lower-cased word tokens that are TESTED for vocabulary membership (see the module docstring for what is excluded). PURE."""
    t = _URL.sub(" ", text or "")
    out = []
    for m in re.finditer(r"\S+", t):
        raw = m.group(0)
        if any(c.isdigit() for c in raw):
            continue
        for w in _WORD.finditer(raw):
            s = w.group(0)
            if len(s) <= 2 or s[0].isupper():          # names, acronyms, sentence-initial capitals are NOT tested (a lower bound on OOV, applied identically to every system)
                continue
            if s.lower() in LOANWORDS:
                continue
            out.append(s.lower())
    return out


def oov_stats(replies, vocab):
    rates, with_oov, n = [], 0, 0
    for r in replies:
        toks = counted_tokens(r)
        if not toks:
            continue
        bad = sum(1 for t in toks if t not in vocab)
        rates.append(bad / len(toks)); n += 1; with_oov += bad > 0
    return {"replies": n, "mean_oov_rate": round(sum(rates) / n, 4) if n else None, "share_replies_with_oov": round(with_oov / n, 4) if n else None}


def build_vocab(with_index=False):
    words = set()
    for line in open(os.path.join(REPO, "datasets", "qwen17_v19", "train.jsonl"), encoding="utf-8"):
        d = json.loads(line)
        if d.get("kind") != "answer":
            continue
        msgs = d.get("messages")
        if isinstance(msgs, str):
            continue
        last = next((m for m in reversed(msgs) if isinstance(m, dict) and m.get("role") == "assistant"), None)
        if not last:
            continue
        c = last.get("content")
        try:
            a = json.loads(c).get("answer", "")
        except Exception:
            a = c if isinstance(c, str) else ""
        words |= vocab_words(a)
    for f in sorted(os.listdir(os.path.join(REPO, "docs", "answer_statements"))):
        if f.startswith("batch_") and f.endswith(".md"):
            words |= vocab_words(open(os.path.join(REPO, "docs", "answer_statements", f), encoding="utf-8").read())
    words |= vocab_words(open(os.path.join(REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read())
    if with_index:
        for t in json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8")):
            words |= vocab_words(t)
    return words


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = {"_what": "W1b (a): OOV word rate per reply on gate400 (400 rows each), counts only. See the module docstring for the vocabulary and the exclusions."}
    systems = {"v19": [r.get("reply", "") for r in json.load(open(V19, encoding="utf-8"))["rows"].values()],
               "v18": [r.get("reply", "") for r in json.load(open(V18, encoding="utf-8"))["rows"].values()],
               "live": [r.get("generated", "") for r in json.load(open(LIVE, encoding="utf-8"))["rows"]]}
    for tag, with_index in (("primary", False), ("secondary_plus_served_index", True)):
        v = build_vocab(with_index)
        blob = "\n".join(sorted(v)).encode("utf-8")
        res[tag] = {"vocab_size": len(v), "vocab_sha256": hashlib.sha256(blob).hexdigest(), "systems": {k: oov_stats(r, v) for k, r in systems.items()}}
    res["loanword_list_size"] = len(LOANWORDS)
    res["loanword_list_sha256"] = hashlib.sha256("\n".join(sorted(LOANWORDS)).encode("utf-8")).hexdigest()
    res["limits"] = ("Capitalised words are not tested, so names and sentence-initial words are excluded for every system (a lower bound on OOV). The primary vocabulary comes from the corpus v19/v18 were trained on, which favours them over live; the secondary adds the index text both writers were handed. "
                     "A word absent from the vocabulary is not necessarily a garbled word (inflections of a real word are OOV), and a garbled word can coincide with a vocabulary word: this is a screening measure, and the fluency judgement is the founder's blind read.")
    json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
    for tag in ("primary", "secondary_plus_served_index"):
        print(tag, res[tag]["vocab_size"], res[tag]["vocab_sha256"][:12], res[tag]["systems"])
    return res


if __name__ == "__main__":
    main()
