# -*- coding: utf-8 -*-
"""THE v22 TRAINING WORKER (one process per GPU). The v21 worker, unedited, plus what v22 adds: eval_loss for each new shape (datasets/qwen17_v22/valid_shapes.jsonl), REPORTED ONLY: no stop rule reads it.
Launched by scripts/qwen17/v22_train_smoke.py. Its hub is a folder on the notebook's own disk: this file holds no upload. The full v22 run gets its own driver once the dataset is frozen."""
import argparse
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch  # noqa: E402
import train_worker as B  # noqa: E402
import train_worker_v21 as W  # noqa: E402
import v22_train_smoke as S  # noqa: E402

CFG, R, say = B.CFG, W.R, W.say


def by_shape(rows):
    out = {}
    for r in rows:
        out.setdefault(r["v22_slice"], []).append(r)
    return out


VALID_ROWS = "v22_valid_rows_rank%d.jsonl"                               # {step, eval_loss, rows: the loss of each valid row this process evaluated, in order}


def row_moves(before, after, least=1e-4):
    """(rows whose own loss went up, down, the largest change) between two evals of the same rows."""
    d = [b - a for a, b in zip(before, after, strict=True)]
    return sum(x > least for x in d), sum(x < -least for x in d), max(map(abs, d), default=0.0)


def make_callback(hub):
    class V22Callback(type(W.make_callback(hub))):
        shapes = None                                                    # {slice: ListDataset}

        def valid_rows(self, step, loss, rows):
            """the average can stand still while its rows move, so the rows are kept and compared with the eval before."""
            p = os.path.join(CFG["out_dir"], VALID_ROWS % B.rank_info()[0])
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    old = json.loads(f.readlines()[-1])
                if old["step"] < step and len(old["rows"]) == len(rows):
                    up, down, top = row_moves(old["rows"], rows)
                    say("valid rows since step %d: of the %d on this GPU %d went up, %d down, largest change %.4f%s" % (old["step"], len(rows), up, down, top, "" if up + down else " | NONE MOVED: the eval is not reading the adapter. Tell the founder"))
            with open(p, "a", encoding="utf-8") as f:
                f.write(json.dumps({"step": step, "eval_loss": loss, "rows": rows}) + "\n")

        def on_evaluate(self, args, state, control, metrics=None, **kw):
            if metrics and "eval_loss" in metrics:
                self.valid_rows(state.global_step, metrics["eval_loss"], list(self.trainer.row_losses))      # before the nested evaluations below
            super().on_evaluate(args, state, control, metrics=metrics, **kw)
            if not metrics or "eval_loss" not in metrics or not self.shapes:
                return                                                   # the evaluations below re-enter this hook with their own prefix
            t, got = time.time(), {}
            for s, d in self.shapes.items():
                got[s] = self.trainer.evaluate(eval_dataset=d, metric_key_prefix="shape_" + s)["shape_%s_loss" % s]
            say("shapes at step %d, REPORTED only: %s | %.0f s" % (state.global_step, " | ".join("%s %.5f (%d)" % (s, v, len(self.shapes[s])) for s, v in got.items()), time.time() - t))
            if state.is_world_process_zero:
                with open(os.path.join(CFG["out_dir"], S.SHAPE_LOG), "a", encoding="utf-8") as f:
                    f.write(json.dumps({"step": state.global_step, "eval_loss": metrics["eval_loss"], "loss": got, "rows": {s: len(d) for s, d in self.shapes.items()}, "seconds": round(time.time() - t, 1)}) + "\n")
    return V22Callback()


def make_trainer_class():
    class V22Trainer(W.make_trainer_class()):
        def training_step(self, *a, **kw):
            loss = super().training_step(*a, **kw)
            at = CFG.get("plant_nonfinite_at")                           # the smoke's planted fault, on the LAST rank only: every rank must still stop together
            if at and self.state.global_step == at - 1 and B.rank_info()[0] == B.rank_info()[2] - 1:
                self.bad_loss = True
                return loss * float("nan")
            return loss

        def evaluate(self, *a, **kw):
            self.row_losses = []
            return super().evaluate(*a, **kw)

        def prediction_step(self, *a, **kw):
            out = super().prediction_step(*a, **kw)
            self.row_losses.append(float(out[0]))                        # one row per batch
            return out
    return V22Trainer


def measure_pool(enc):
    """SMOKE: every row of the current v22 pool is tokenised (never trained), so a row over the limit shows before the freeze."""
    rows = B.read_rows(S.POOL)
    items, dropped = enc.encode_all(rows, "current v22 pool")
    rep = {"rows": len(rows), "dropped": dropped, "longest_tokens": max(len(x["input_ids"]) for x in items)}
    say("pool: %d current rows tokenised, not trained | longest %d tokens | dropped: %s" % (rep["rows"], rep["longest_tokens"], dropped))
    if B.rank_info()[0] == 0:
        json.dump(rep, open(os.path.join(CFG["out_dir"], S.POOL_REPORT), "w"))


def train(tok, hub, build_model=None, make_args=None):
    rank, local, world = B.rank_info()
    enc = B.Encoder(tok)
    rows, valid, clean, shapes = (B.read_rows(n) for n in ("train.jsonl", "valid.jsonl", "clean121.jsonl", S.SHAPES))
    enc.self_check(rows)
    if CFG["resume_path"] is None:
        measure_pool(enc)
    items, dropped = enc.encode_all(rows, "train")
    fixed = {n: enc.encode_all(r, n) for n, r in {"valid slice": valid[:CFG["eval_rows"]], "CLEAN slice": clean, **by_shape(shapes)}.items()}
    assert not any(any(d.values()) for _x, d in fixed.values()), "a row of a fixed slice was dropped: the slice would not be the fixed one"
    assert len(items) >= 0.98 * len(rows), "more than 2 percent of the rows were dropped"
    items = W.worst_case(items)
    random.Random(CFG["seed"]).shuffle(items)
    model = (build_model or B.build_model)(local)
    args = (make_args or B.make_args)(world, n_train=len(items))
    object.__setattr__(args, "logging_nan_inf_filter", False)
    cb = make_callback(hub)
    trainer = make_trainer_class()(model=model, args=args, train_dataset=B.ListDataset(items), eval_dataset=B.ListDataset(fixed.pop("valid slice")[0]), data_collator=B.make_collate(tok.pad_token_id), callbacks=[cb])
    cb.trainer, cb.clean = trainer, B.ListDataset(fixed.pop("CLEAN slice")[0])
    cb.shapes = {s: B.ListDataset(x) for s, (x, _d) in fixed.items()}
    trainer.train(resume_from_checkpoint=CFG["resume_path"])
    if torch.cuda.is_available():
        g = 1024 ** 3
        json.dump({"rank": rank, "peak_reserved_gb": torch.cuda.max_memory_reserved(local) / g, "gpu_gb": torch.cuda.get_device_properties(local).total_memory / g},
                  open(os.path.join(CFG["out_dir"], "v22_memory_%s_rank%d.json" % (CFG["launch"], rank)), "w"))
        say("GPU memory peak: %.2f GB reserved" % (torch.cuda.max_memory_reserved(local) / g))
    W.finish(trainer, cb, hub, {"train_rows": len(items), "dropped": dropped, "processes": world}, tok)
    B.barrier()
    return trainer, cb


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    CFG.update(json.load(open(ap.parse_args(argv).config, encoding="utf-8")))
    import v21_g0
    v21_g0.require_g0()
    torch.cuda.set_device(B.rank_info()[1])
    torch.manual_seed(CFG["seed"])
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(CFG["base_model"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    train(tok, S.LocalHub(CFG["hub_dir"], CFG["hub_run"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
