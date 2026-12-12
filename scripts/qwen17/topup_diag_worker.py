# -*- coding: utf-8 -*-
"""TOP-UP STOP DIAGNOSIS WORKER (founder 2026-12-12; rule: docs/decisions/2026-12-12_topup_stop_diagnosis_rule.md): per-row reply-token loss of ONE adapter on the 150 stop-slice rows and 300 new v18 valid rows.
ONE adapter per process (one per GPU). The loss is computed EXACTLY as the trainer's evaluation does (Qwen3 chat template, thinking off, prompt masked, the lm_head applied to reply positions only, mean over a row's reply tokens, rows over MAX_SEQ or with a
tokenisation boundary dropped and reported), on the NF4 base with fp16 compute that the training used. Writes out_dir/diag_<label>.json after every 25 rows and RESUMES from it (R16: a dropped link costs rows, not the run); a resume carries losses, never a verdict.
Config JSON (argv[1]): label, adapter_dir, repo_dir, out_dir, gpu_index. Importing this module does nothing (R40) and never imports torch at module level."""
import json
import math
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BASE = "Qwen/Qwen3-14B"
MAX_SEQ = 2560
SAVE_EVERY = 25


def render(tok, messages):
    prompt = tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    return prompt, prompt + messages[-1]["content"] + "<|im_end|>\n"


def encode(tok, messages):
    """The worker's Encoder.encode, verbatim in effect: (input_ids, labels) or None when a tokenisation boundary moved (tests/test_topup_diag.py compares it with train_worker.Encoder)."""
    prompt, full = render(tok, messages)
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    f_ids = tok(full, add_special_tokens=False)["input_ids"]
    if f_ids[:len(p_ids)] != p_ids:
        return None
    return f_ids, [-100] * len(p_ids) + f_ids[len(p_ids):]


def main(cfg):
    out = os.path.join(cfg["out_dir"], "diag_%s.json" % cfg["label"])
    os.makedirs(cfg["out_dir"], exist_ok=True)
    sys.path.insert(0, os.path.join(cfg["repo_dir"], "scripts", "qwen17"))
    import topup_stop_apply_rule as T
    res = {"label": cfg["label"], "ran": False, "base": BASE, "adapter_dir": cfg["adapter_dir"], "rows": {}, "dropped": {}}
    if os.path.exists(out):                                                             # RESUME: losses only; nothing concluded is carried
        try:
            old = json.load(open(out, encoding="utf-8"))
            res["rows"] = {k: v for k, v in (old.get("rows") or {}).items() if isinstance(v.get("loss"), float) and math.isfinite(v["loss"])}
            print("resumed %d rows from %s" % (len(res["rows"]), out), flush=True)
        except Exception:                                                               # noqa: BLE001
            pass

    def save():
        json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try:
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        sl, new = T.select_rows(cfg["repo_dir"])
        jobs = [("slice", r) for r in sl] + [("new", r) for r in new]
        tok = AutoTokenizer.from_pretrained(BASE)
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        t0 = time.time()
        dev = 0                                                                         # CUDA_VISIBLE_DEVICES pins the physical GPU
        bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=bnb, torch_dtype=torch.float16, device_map={"": dev}, attn_implementation="sdpa")
        model = PeftModel.from_pretrained(model, cfg["adapter_dir"]).eval()
        res["load_s"] = round(time.time() - t0)
        inner = model.base_model.model
        res["n"], res["ran"] = len(jobs), True
        t1 = time.time()
        with torch.no_grad():
            for k, (which, r) in enumerate(jobs):
                if r["id"] in res["rows"]:
                    continue
                e = encode(tok, r["messages"])
                if e is None or len(e[0]) > MAX_SEQ:
                    res["dropped"][r["id"]] = "boundary" if e is None else "too_long"
                    continue
                ids = torch.tensor([e[0]], device=dev)
                hidden = inner.model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False).last_hidden_state
                shift = torch.tensor([e[1]], device=dev)[:, 1:]
                keep = shift != -100
                logits = inner.lm_head(hidden[:, :-1][keep]).float()
                loss = torch.nn.functional.cross_entropy(logits, shift[keep]).item()      # mean over the row's reply tokens: the trainer's eval with batch size 1
                res["rows"][r["id"]] = {"loss": float(loss), "set": which, "reply_tokens": int(keep.sum().item())}
                if (k + 1) % SAVE_EVERY == 0:
                    res["elapsed_s"] = round(time.time() - t1)
                    res["done"] = len(res["rows"])
                    save()
                    print("%s: %d/%d rows, %ss" % (cfg["label"], len(res["rows"]), len(jobs), res["elapsed_s"]), flush=True)
        res["elapsed_s"], res["done"] = round(time.time() - t1), len(res["rows"])
    except Exception as ex:                                                             # noqa: BLE001  the exact reason is the report
        res["ran"], res["reason"] = False, "%s: %s" % (type(ex).__name__, str(ex)[:600])
        res["traceback_tail"] = traceback.format_exc()[-1500:]
    save()
    return 0 if res.get("ran") else 1


if __name__ == "__main__":
    sys.exit(main(json.load(open(sys.argv[1], encoding="utf-8"))))
