# -*- coding: utf-8 -*-
"""Qwen3 TOKEN COUNTS WITHOUT HUGGING FACE (2026-12-29). The cloud sandbox cannot reach huggingface.co, and no model may be downloaded there. The Qwen vocabulary itself is public in Alibaba's own SDK on PyPI:
    pip download --no-deps dashscope==1.20.0   ->  dashscope/resources/qwen.tiktoken   ->  ~/.cache/qwen_vocab/qwen.tiktoken   (or name the file in QWEN_VOCAB); pip install tiktoken
`token_len()` returns row -> tokens as the training worker renders it (Qwen3 chat template, thinking off, reply + <|im_end|>), the same number as `make_kaggle_bundle.qwen_token_len`.
IT PROVES ITSELF BEFORE IT IS USED: the vocabulary file is pinned by sha256, and the counter must reproduce the total that the real Qwen3 tokenizer measured on the committed v19 train file (docs/kaggle_topup_v19_steps_2026_12_17.md); any
difference raises. A counter that is nearly right is not a counter."""
import base64
import hashlib
import io
import json
import os
import unicodedata

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
VOCAB_SHA256 = "b2b1b8dfb5cc5f024bafc373121c6aba3f66f9a5a0269e243470a1de16a33186"
RECORDED = {"file": "datasets/qwen17_v19/train.jsonl", "rows": 6413, "total": 3292641, "longest": 1039}          # measured with the Hugging Face Qwen3-14B tokenizer, 2026-12-17
SPLIT = r"""(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"""
SPECIAL = {"<|endoftext|>": 151643, "<|im_start|>": 151644, "<|im_end|>": 151645, "<think>": 151667, "</think>": 151668}


def vocab_path():
    return os.environ.get("QWEN_VOCAB") or os.path.join(os.path.expanduser("~"), ".cache", "qwen_vocab", "qwen.tiktoken")


def render(messages):
    """the Qwen3 chat template for messages that end with the reply, thinking off."""
    return "".join("<|im_start|>%s\n%s<|im_end|>\n" % (m["role"], m["content"]) for m in messages[:-1]) + "<|im_start|>assistant\n<think>\n\n</think>\n\n" + messages[-1]["content"] + "<|im_end|>\n"


def check(f, recorded=RECORDED):
    with io.open(os.path.join(REPO, *recorded["file"].split("/")), encoding="utf-8") as fh:
        n = [f(json.loads(x)) for x in fh if x.strip()]
    got = {"file": recorded["file"], "rows": len(n), "total": sum(n), "longest": max(n)}
    if got != recorded:
        raise ValueError("this counter does not reproduce the recorded Qwen3 count: %s against %s" % (got, recorded))


def token_len(path=None):
    b = open(path or vocab_path(), "rb").read()
    if hashlib.sha256(b).hexdigest() != VOCAB_SHA256:
        raise ValueError("not the pinned Qwen vocabulary file")
    import tiktoken
    enc = tiktoken.Encoding("qwen3", pat_str=SPLIT, mergeable_ranks={base64.b64decode(t): int(r) for t, r in (x.split() for x in b.splitlines() if x)}, special_tokens=SPECIAL)

    def f(row):
        return len(enc.encode(unicodedata.normalize("NFC", render(row["messages"])), allowed_special="all"))
    check(f)
    return f
