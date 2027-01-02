# -*- coding: utf-8 -*-
"""DOES THE VALID EVAL READ THE ADAPTER? THE SHORT KAGGLE CHECK (founder, 2027-01-01; steps: kaggle/RUN_V22_EVAL_CHECK.md). Nothing is trained and nothing is uploaded.
The v22 worker's own model, encoder, trainer and evaluate() on two fixed sets: the 150 valid rows of the full run, and the 8 rows of the smoke. Four states of ONE model: v21's final adapter, v21's epoch-1 adapter, no adapter, v21's final adapter again.
It passes only if the final adapter gives back the eval_loss v21 recorded, the three states differ, most rows move one by one, and the repeat gives the same numbers.
Importing this module does nothing (R40)."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v21_train_run as R  # noqa: E402

OUT = "v22_eval_check.json"
STATES = ("final", "epoch1", "no adapter", "final again")
SETS = ("valid150", "smoke8")
NEAR, SAME, MOVED = 0.0005, 1e-6, 1e-4                                   # v21 logged five places; a repeat on one GPU is the same arithmetic; a row that moved


def v21():
    with open(os.path.join(REPO, "eval", "results", "v21_training_result.json"), encoding="utf-8") as f:
        return json.load(f)


# ---- the checks (pure) ---------------------------------------------------------------------------------------------------------------------------------------------------------
def moved(a, b):
    return sum(abs(x - y) > MOVED for x, y in zip(a, b)) if a and len(a) == len(b) else -1


def checks(res, recorded):
    """`res`: {set: {state: {"loss", "rows"}}}"""
    out = {}
    v = res["valid150"]
    out["v21's final adapter gives its recorded eval_loss %.5f" % recorded] = abs(v["final"]["loss"] - recorded) < NEAR
    for s in SETS:
        x = {k: res[s][k] for k in STATES}
        loss = [x[k]["loss"] for k in STATES[:3]]
        out["%s: three adapter states, three losses" % s] = min(abs(loss[0] - loss[1]), abs(loss[1] - loss[2]), abs(loss[0] - loss[2])) > SAME * 10
        out["%s: more than half of the rows moved from epoch 1 to the end" % s] = 2 * moved(x["epoch1"]["rows"], x["final"]["rows"]) > len(x["final"]["rows"])
        out["%s: the repeat gives the same numbers" % s] = len(x["final"]["rows"]) == len(x["final again"]["rows"]) > 0 and max(abs(a - b) for a, b in zip(x["final"]["rows"], x["final again"]["rows"])) < SAME
        out["%s: the loss is the average of its rows" % s] = abs(sum(x["final"]["rows"]) / len(x["final"]["rows"]) - x["final"]["loss"]) < 1e-4
    return out


# ---- the worker (one process per GPU) --------------------------------------------------------------------------------------------------------------------------------------------
def load_state(model, folder):
    """the adapter's tensors into the model; every key must be accounted for."""
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file
    res = set_peft_model_state_dict(model, load_file(os.path.join(folder, "adapter_model.safetensors")))
    missing = [k for k in (getattr(res, "missing_keys", None) or []) if "lora_" in k]
    assert not missing and not getattr(res, "unexpected_keys", None), "the adapter does not fit the model"


def measure(tok, build_model=None, make_args=None, load=load_state):
    import contextlib
    import train_worker_v22 as V
    B, cfg = V.B, V.CFG
    _rank, local, world = B.rank_info()
    enc, data = B.Encoder(tok), {}
    for s in SETS:
        rows = B.read_rows(s + ".jsonl")
        enc.self_check(rows)
        items, dropped = enc.encode_all(rows, s)
        assert not any(dropped.values()), "a row was dropped"
        data[s] = items
    model = (build_model or B.build_model)(local)
    args = (make_args or B.make_args)(world, n_train=16)
    tr = V.make_trainer_class()(model=model, args=args, eval_dataset=B.ListDataset(data[SETS[0]]), data_collator=B.make_collate(tok.pad_token_id))
    out = {s: {} for s in SETS}
    for state in STATES:
        if state != "no adapter":
            load(tr.model, cfg["adapters"]["epoch1" if state == "epoch1" else "final"])
        with tr.model.disable_adapter() if state == "no adapter" else contextlib.nullcontext():
            for s in SETS:
                loss = tr.evaluate(eval_dataset=B.ListDataset(data[s]), metric_key_prefix="check")["check_loss"]
                parts = [tr.row_losses]
                if world > 1:
                    import torch.distributed as dist
                    parts = [None] * world
                    dist.all_gather_object(parts, tr.row_losses)
                out[s][state] = {"loss": loss, "rows": [x for p in zip(*parts) for x in p]}      # back in file order: GPU 0 has rows 0, 2, 4...
                V.say("%-12s %-9s eval_loss %.7f over %d rows" % (state, s, loss, len(out[s][state]["rows"])))
    if B.rank_info()[0] == 0:
        with open(os.path.join(cfg["out_dir"], "v22_eval_measured.json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
    B.barrier()
    return out


def worker(path):
    import torch
    import train_worker_v22 as V
    with open(path, encoding="utf-8") as f:
        V.CFG.update(json.load(f))
    torch.cuda.set_device(V.B.rank_info()[1])
    torch.manual_seed(V.CFG["seed"])
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(V.CFG["base_model"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    measure(tok)


# ---- the driver --------------------------------------------------------------------------------------------------------------------------------------------------------------------
def write_data(out):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    va = R._rows(os.path.join(R.V20_DIR, "valid.jsonl"))
    by = {r["id"]: r for r in va}
    for s, rows in zip(SETS, (va[:R.RECIPE["eval_rows"]], [by[i] for i in R.slices()["smoke_valid"]["ids"]])):
        with open(os.path.join(out, s + ".jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    return out


def adapters(token, into, download=None):
    """v21's final and epoch-1 adapters at the recorded revision; the final one must have the recorded hash."""
    import hashlib
    if download is None:
        from huggingface_hub import snapshot_download as download
    rec, want = v21(), {"final": R.FINAL, "epoch1": R.EPOCH1}
    d = download(rec["adapter_repo"], revision=rec["adapter_revision"], allow_patterns=[p + "/adapter_*" for p in want.values()], local_dir=into, token=token)
    out = {k: os.path.join(d, *p.split("/")) for k, p in want.items()}
    with open(os.path.join(out["final"], "adapter_model.safetensors"), "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != rec["adapter_weights_sha256"]:
            raise SystemExit("REFUSED: the downloaded adapter is not v21's final one")
    if not os.path.exists(os.path.join(out["epoch1"], "adapter_model.safetensors")):
        raise SystemExit("REFUSED: the epoch-1 adapter is not at this revision")
    return out


def launch(cfg, token):
    path = os.path.join(cfg["out_dir"], "v22_eval_config.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f)
    env = dict(os.environ, HF_TOKEN=token, NCCL_IB_DISABLE="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    rc = subprocess.run([sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node=2", os.path.abspath(__file__), "--worker", path], env=env, cwd=cfg["out_dir"]).returncode
    if rc:
        raise SystemExit("STOPPED: the worker exited with code %d. Send the last 40 lines." % rc)


def run(pin, work, start, token, bf16, where, go=launch):
    data = write_data(os.path.join(work, "v22_eval_data"))
    cfg = dict(R.config("full", pin, data, "", "", work, start, bf16), ckpt_dir=os.path.join(work, "ckpt_v22_eval"), adapters=where)
    go(cfg, token)
    with open(os.path.join(work, "v22_eval_measured.json"), encoding="utf-8") as f:
        res = json.load(f)
    got = checks(res, v21()["eval_loss"]["final"])
    for k, v in got.items():
        print("RELAY | v22 eval check: %-72s %s" % (k, "ok" if v else "FAILED"))
    rep = {"what": "does the valid eval read the adapter; nothing trained, nothing uploaded", "pin": pin, "pass": all(got.values()), "checks": got, "measured": res, "minutes": round((time.time() - start) / 60.0, 1)}
    with open(os.path.join(work, OUT), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rep) + "\n")
    for p in [data, cfg["ckpt_dir"], os.path.join(work, "v22_eval_measured.json"), os.path.join(work, "v22_eval_config.json")]:
        shutil.rmtree(p) if os.path.isdir(p) else os.path.exists(p) and os.remove(p)
    print("RELAY | v22 EVAL CHECK %s | %.0f minutes | nothing trained, nothing uploaded" % ("PASS" if rep["pass"] else "FAIL", rep["minutes"]))
    return rep


def main(clone, pin, work="/kaggle/working"):
    import v21_g0
    v21_g0.require_g0()
    assert os.path.realpath(clone) == os.path.realpath(REPO), "this module was not imported from the pinned clone"
    start = time.time()
    R.ensure_packages()
    g = R.gpus()
    print("RELAY | v22 EVAL CHECK | commit %s | GPUs %s" % (pin[:12], ", ".join("%s %.1f GB" % x[:2] for x in g)))
    token = R.hf_token()
    rep = run(pin, work, start, token, all(x[2] >= 8 for x in g), adapters(token, "/tmp/v21_adapters"))
    if not rep["pass"]:
        raise SystemExit("v22 EVAL CHECK FAIL: send the RELAY lines and %s" % OUT)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", required=True)
    worker(ap.parse_args().worker)
