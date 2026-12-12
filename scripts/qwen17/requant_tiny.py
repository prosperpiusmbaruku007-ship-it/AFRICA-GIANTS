# -*- coding: utf-8 -*-
"""Helpers for the requant PIPELINE CHECK's tiny end-to-end stage (Qwen3-0.6B, 2026-12-12). Evaluates nothing: it only shows each step of the real pipeline runs on the Kaggle GPUs.
    make-adapter <base_dir> <out_dir>      a small DUMMY LoRA (r 8, alpha 16, all seven projections, non-zero random B so the merge changes the weights) saved in peft's format; needs torch + transformers + peft
    calibration  <tokenizer_dir> <out.json> <n>   n short Swahili chat texts rendered with the chat template (assistant turn included, thinking off)
    generate     <model_dir> <out.json>     load the QUANTIZED checkpoint in vLLM (run in the vllm venv) and generate one short reply
Importing this module does nothing (R40)."""
import json
import sys

TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
QA = [("Kodi ya PAYE ni nini?", "PAYE ni kodi inayokatwa kwenye mshahara wa mfanyakazi."), ("Nifanye nini kusajili biashara?", "Tembelea BRELA kusajili jina la biashara."),
      ("SDL ni asilimia ngapi?", "SDL ni asilimia 3.5 ya mishahara kwa waajiri wenye wafanyakazi 10 au zaidi."), ("NSSF ni ya hiari?", "Hapana, NSSF ni ya lazima kwa waajiriwa wa sekta binafsi."),
      ("EFD ni nini?", "EFD ni mashine ya kielektroniki ya kutoa risiti za kodi."), ("Leseni ya biashara inadumu muda gani?", "Leseni ya biashara ni halali kwa miezi kumi na mbili tangu kutolewa.")]


def make_adapter(base_dir, out_dir):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM
    m = AutoModelForCausalLM.from_pretrained(base_dir, torch_dtype=torch.bfloat16)
    pm = get_peft_model(m, LoraConfig(r=8, lora_alpha=16, target_modules=TARGETS, lora_dropout=0.0, bias="none", task_type="CAUSAL_LM"))
    g = torch.Generator().manual_seed(0)
    n = 0
    for name, p in pm.named_parameters():
        if "lora_B" in name:
            p.data = (torch.randn(p.shape, generator=g) * 0.01).to(p.dtype)
            n += 1
    pm.save_pretrained(out_dir)
    return n


def calibration(tok_dir, out_json, n):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(tok_dir)
    texts = []
    for i in range(int(n)):
        q, a = QA[i % len(QA)]
        texts.append(tok.apply_chat_template([{"role": "user", "content": q + " (%d)" % i}, {"role": "assistant", "content": a}], tokenize=False, enable_thinking=False))
    json.dump(texts, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    return len(texts)


def generate(model_dir, out_json):
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_dir, dtype="float16", max_model_len=1024, gpu_memory_utilization=0.5, enforce_eager=True)
    o = llm.chat([[{"role": "user", "content": "Habari, SDL ni nini?"}]], SamplingParams(temperature=0.0, max_tokens=24), use_tqdm=False, chat_template_kwargs={"enable_thinking": False})
    c = o[0].outputs[0]
    json.dump({"text": c.text, "n_tokens": len(c.token_ids)}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    return len(c.token_ids)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["make-adapter"]:
        print("lora_B tensors randomised:", make_adapter(a[1], a[2]))
    elif a[:1] == ["calibration"]:
        print("texts:", calibration(a[1], a[2], a[3]))
    elif a[:1] == ["generate"]:
        print("tokens generated:", generate(a[1], a[2]))
    else:
        print(__doc__)
        sys.exit(2)
