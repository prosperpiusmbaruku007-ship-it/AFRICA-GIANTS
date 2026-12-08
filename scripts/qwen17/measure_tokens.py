# -*- coding: utf-8 -*-
"""Token breakdown of datasets/qwen17/train.jsonl per row kind (founder 2026-12-08, Part 2 item 5). Run: python scripts/qwen17/measure_tokens.py [train.jsonl] -> datasets/qwen17/token_breakdown.json
Segments (tokenised separately, with the Qwen3 tokenizer): system prompt | facts block (answer rows) or history (understand rows) | user message (the question) | assistant reply | template overhead (the rest of the rendered row).
The split of the user turn follows the markers the builder writes ("Swali:", "UKWELI ULIOTHIBITISHWA", "Toa JSON", "Mazungumzo ya awali:", "Ujumbe mpya wa mtumiaji:")."""
import io
import json
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))


def split_user(kind, u):
    """-> (context_part, question_part, tail_part) strings."""
    if kind == "answer":
        m = re.match(r"(?s)Swali:\s*(.*?)\n\nUKWELI ULIOTHIBITISHWA[^\n]*\n(.*?)\n\n(Toa JSON\.?)\s*$", u)
        if m:
            return m.group(2), m.group(1), m.group(3)
    else:
        m = re.match(r"(?s)Mazungumzo ya awali:\s*(.*?)\n\nUjumbe mpya wa mtumiaji:\s*(.*?)\n\n(Toa JSON[^\n]*)\s*$", u)
        if m:
            return m.group(1), m.group(2), m.group(3)
    return "", u, ""


def measure(path, tok, limit=None, system_override=None):
    """system_override: {kind: system prompt text} replaces the row's system prompt IN MEMORY (nothing is written), to price a proposed prompt."""
    acc = defaultdict(lambda: defaultdict(float))
    cnt = defaultdict(int)
    sys_prompts = defaultdict(set)
    n = 0
    for line in io.open(path, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        k = r["kind"]
        msgs = r["messages"]
        if system_override and k in system_override:
            msgs = [dict(msgs[0], content=system_override[k])] + msgs[1:]
        s, u, a = msgs[0]["content"], msgs[1]["content"], msgs[2]["content"]
        ctx, q, tail = split_user(k, u)
        L = lambda t: len(tok(t, add_special_tokens=False)["input_ids"]) if t else 0       # noqa: E731
        full = tok.apply_chat_template(msgs, tokenize=False, enable_thinking=False)
        total = L(full)
        parts = {"system": L(s), "facts_or_history": L(ctx), "question": L(q), "user_wrapper": L(tail) + L(u) - L(ctx) - L(q) - L(tail) if not ctx else 0, "reply": L(a)}
        parts["user_total"] = L(u)
        parts["total"] = total
        parts["overhead_and_wrapper"] = total - parts["system"] - parts["user_total"] - parts["reply"]
        for kk, v in parts.items():
            acc[k][kk] += v
        cnt[k] += 1
        sys_prompts[k].add(s)
        n += 1
        if limit and n >= limit:
            break
    out = {}
    for k in acc:
        out[k] = {kk: round(v / cnt[k], 1) for kk, v in acc[k].items()}
        out[k]["rows"] = cnt[k]
        out[k]["distinct_system_prompts"] = len(sys_prompts[k])
    allr = sum(cnt.values())
    out["ALL"] = {kk: round(sum(acc[k][kk] for k in acc) / allr, 1) for kk in next(iter(acc.values()))}
    out["ALL"]["rows"] = allr
    out["_total_tokens"] = int(sum(acc[k]["total"] for k in acc))
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-14B")
    path = argv[0] if argv else os.path.join(REPO, "datasets", "qwen17", "train.jsonl")
    out = measure(path, tok)
    dst = os.path.join(REPO, "datasets", "qwen17", "token_breakdown.json")
    io.open(dst, "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1))
    for k, v in out.items():
        print(k, v)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
