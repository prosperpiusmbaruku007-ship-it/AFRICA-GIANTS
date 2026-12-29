# -*- coding: utf-8 -*-
"""One scenario of the v21 training worker with a REAL transformers Trainer on CPU, a tiny model and a hub that is a folder; prints a JSON result as the last line. Run by tests/test_v21_train.py in a clean interpreter
(why a subprocess: tests/_resume_trainer_probe.py).    python tests/_v21_train_probe.py SCENARIO WORKDIR"""
import json
import os
import shutil
import sys
import types

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))


class FakeApi:
    def __init__(self, d):
        self.d, self.log = d, []

    def create_repo(self, repo, private, exist_ok):
        assert private and exist_ok
        os.makedirs(os.path.join(self.d, repo), exist_ok=True)

    def repo_info(self, repo_id):
        return types.SimpleNamespace(private=True)

    def list_repo_files(self, repo_id):
        r = os.path.join(self.d, repo_id)
        return sorted(os.path.relpath(os.path.join(a, f), r).replace(os.sep, "/") for a, _b, c in os.walk(r) for f in c)

    def upload_folder(self, folder_path, repo_id, path_in_repo, delete_patterns, commit_message, allow_patterns=None):
        self.log.append([path_in_repo, commit_message])
        t = os.path.join(self.d, repo_id, path_in_repo)
        shutil.rmtree(t, ignore_errors=True)
        os.makedirs(t)
        for f in os.listdir(folder_path):
            if allow_patterns is None or f in allow_patterns:
                shutil.copy(os.path.join(folder_path, f), os.path.join(t, f))
        return types.SimpleNamespace(oid="c" * 40)

    def upload_file(self, path_or_fileobj, path_in_repo, repo_id, commit_message):
        self.log.append([path_in_repo, commit_message])
        t = os.path.join(self.d, repo_id, path_in_repo)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        open(t, "wb").write(path_or_fileobj)

    def download(self, repo_id, allow_patterns, local_dir, token):
        shutil.copytree(os.path.join(self.d, repo_id), local_dir, dirs_exist_ok=True)
        return local_dir


class Tok:
    """a word tokenizer with the two calls the encoder makes."""
    pad_token_id, pad_token = 0, "<pad>"

    def apply_chat_template(self, m, tokenize=False, add_generation_prompt=False, enable_thinking=False):
        s = "".join("<|im_start|> %s\n%s<|im_end|>\n" % (x["role"], x["content"]) for x in m)
        return s + ("<|im_start|> assistant\n" if add_generation_prompt else "")

    def __call__(self, text, add_special_tokens=False):
        import zlib
        return {"input_ids": [1 + zlib.crc32(w.encode("utf-8")) % 90 for w in text.replace("<", " <").replace(">", "> ").split()]}

    def save_pretrained(self, d):
        open(os.path.join(d, "tokenizer.json"), "w").write("{}")


def world(work, **over):
    """-> (R, W, api, hub, cfg): 64 rows, 4 steps per epoch, 2 epochs."""
    import train_worker_v21 as W
    import v21_train_run as R
    row = lambda i, n=6: {"id": "r%03d" % i, "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": " ".join("swali%d" % (i + k) for k in range(n))}, {"role": "assistant", "content": "jibu %d hapa" % i}]}
    rows = [row(i) for i in range(64)]
    if over.pop("one_long_row", False):
        rows[7] = row(7, 5000)
    data = R.write_data(os.path.join(work, "data"), rows, [row(i) for i in range(100, 110)], [row(i) for i in range(200, 204)])
    api = FakeApi(os.path.join(work, "hub"))
    mode = over.pop("mode", "full")
    hub = R.Hub(mode, "" if mode == "full" else "smoke_x/", api=api, download=api.download).open()
    cfg = R.config(mode, "p" * 40, data, "d" * 64, hub.root, work, __import__("time").time())
    cfg.update(save_every=4, eval_every=2, eval_rows=4, **over)
    return R, W, api, hub, cfg


def run(W, hub, cfg, loss=None, evals=None):
    import torch
    from transformers import TrainingArguments

    class Tiny(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.e, self.n = torch.nn.Embedding(100, 4), 0

        def forward(self, input_ids=None, attention_mask=None, labels=None, num_items_in_batch=None):
            out = self.e(input_ids).pow(2).mean()
            if self.training:
                self.n += 1
                out = out * 0 + loss(self.n, out) if loss else out
            elif evals:
                out = out * 0 + evals()
            return {"loss": out}

        def save_pretrained(self, d, **kw):
            os.makedirs(d, exist_ok=True)
            from safetensors.torch import save_file
            save_file({k: v.contiguous() for k, v in self.state_dict().items()}, os.path.join(d, "adapter_model.safetensors"))
            json.dump({}, open(os.path.join(d, "adapter_config.json"), "w"))

    def args(world, n_train=0):
        c = W.CFG
        return TrainingArguments(output_dir=c["ckpt_dir"], per_device_train_batch_size=1, per_device_eval_batch_size=1, gradient_accumulation_steps=16, num_train_epochs=c["epochs"], save_steps=c["save_every"], eval_steps=c["eval_every"],
                                 eval_strategy="steps", save_strategy="steps", save_total_limit=2, logging_steps=c.get("log_every", 1), use_cpu=True, report_to="none", remove_unused_columns=False, prediction_loss_only=True, learning_rate=1e-2)
    W.CFG.clear()
    W.CFG.update(cfg)
    torch.manual_seed(0)
    base = W.make_trainer_class

    def cls():
        class T(base()):                                                 # a PEFT checkpoint holds adapter_model.safetensors; the tiny model writes the same name and is loaded back from it
            def _save(self, output_dir=None, state_dict=None):
                self.model.save_pretrained(output_dir or self.args.output_dir)

            def _load_from_checkpoint(self, ck, model=None):
                from safetensors.torch import load_file
                self.model.load_state_dict(load_file(os.path.join(ck, "adapter_model.safetensors")))
        return T
    W.make_trainer_class = cls
    try:
        return W.train(Tok(), hub, build_model=lambda local: Tiny(), make_args=args)
    finally:
        W.make_trainer_class = base


def scenario(name, work):
    over = {"one_long_row": {"one_long_row": True}, "smoke_worst_case": {"mode": "smoke"}}.get(name, {})
    R, W, api, hub, cfg = world(work, **over)
    if name in ("one_long_row", "smoke_worst_case"):
        cfg.update(max_seq=500, smoke_longest=400)
        tr, _cb = run(W, hub, cfg)
        lens = [len(x["input_ids"]) for x in tr.train_dataset.items]
        return {"files": hub.files(), "rows": len(lens), "max": max(lens), "n_max": lens.count(max(lens)), "manifest": json.load(open(os.path.join(work, "adapter_final_v21", "training_manifest.json")))}
    if name == "resume":
        run(W, hub, dict(cfg, pause_at_step=5))
        first = hub.files()
        shutil.rmtree(cfg["ckpt_dir"])
        ck = R.find_resume(hub, R.run_card(cfg), os.path.join(work, "resume"))
        step = R.step_of(ck)
        tr, cb = run(W, hub, dict(cfg, resume_path=ck))
        h = tr.state.log_history
        return {"first": first, "resumed_at": step, "steps_done": len(cb.times) + 1, "end": tr.state.global_step, "files": hub.files(), "log": api.log, "optimizer": any(len(v) for v in tr.optimizer.state.values()),
                "eval_steps": [x["step"] for x in h if "eval_loss" in x], "clean_steps": [x["step"] for x in h if "clean121_loss" in x], "manifest": json.load(open(os.path.join(work, "adapter_final_v21", "training_manifest.json")))}
    nan = float("nan")
    R.STOP.update({"eval_after_step": 3, "train_loss_by_step": 2})       # the same rules on an 8-step run
    seq = iter(range(10 ** 6))
    how = {"nan_hidden_from_the_log": dict(loss=lambda n, o: o * 0 + (nan if n == 37 else 0.5)),        # one micro-batch of step 3; logging every 4 steps
           "eval_rises": dict(loss=lambda n, o: o * 0 + 0.5, evals=lambda: [0.4, 0.3, 0.4, 0.4][next(seq) // 8]),      # evals at 2, 4, 6, 8: 4 slice rows + 4 CLEAN rows each
           "clean_only_rises": dict(loss=lambda n, o: o * 0 + 0.5, evals=lambda: 0.4 if next(seq) % 8 < 4 else 9.9),
           "train_loss_high": dict(loss=lambda n, o: o * 0 + 1.2)}[name]
    if name.startswith("nan"):
        cfg["log_every"] = 4
    tr, cb = run(W, hub, cfg, **how)
    out = {"step": tr.state.global_step, "stop": cb.stop, "files": hub.files(), "log": api.log, "refused": None}
    if R.MARKER in hub.files():
        out["marker"] = json.load(open(os.path.join(work, "hub", hub.repo, R.MARKER)))
        try:
            R.find_resume(hub, R.run_card(cfg), os.path.join(work, "resume"))
        except SystemExit as e:
            out["refused"] = str(e)
    return out


if __name__ == "__main__":
    print("PROBE_RESULT " + json.dumps(scenario(sys.argv[1], sys.argv[2])))
