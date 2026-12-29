# -*- coding: utf-8 -*-
"""THE v21 TRAINING WORKER (one process per GPU, launched by scripts/qwen17/v21_train_run.py). The model, the encoding, the reply-only loss, the arguments and the memory-lean resume are the ones that ran v17-v20: they are IMPORTED from
train_worker.py, which is not edited. This file holds only what is new: the three signed stop rules, the reported CLEAN slice, the epoch-1 copy, the write paths, and the final upload."""
import argparse
import hashlib
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch  # noqa: E402
import train_worker as B  # noqa: E402
import v21_train_run as R  # noqa: E402

CFG = B.CFG                                                              # the base helpers read their settings from this dict


def say(*a):
    if B.rank_info()[0] == 0:
        print("RELAY |", *a, flush=True)


def make_callback(hub):
    from transformers import TrainerCallback

    class V21Callback(TrainerCallback):
        def __init__(self):
            self.trainer = self.clean = self.stop = self.nonfinite = self.epoch1_step = None
            self.times, self.last, self.mirror_failures = [], None, 0

        def rules(self, state, control):
            if self.stop is None:
                self.stop = R.stop_decision(state.log_history, self.nonfinite)
                if self.stop:
                    say("STOP RULE (%(rule)s) at step %(step)s: %(why)s. Saving and stopping; nothing is published as final." % self.stop)
            if self.stop:
                control.should_save = control.should_training_stop = True

        def on_step_end(self, args, state, control, **kw):
            now, world = time.time(), B.rank_info()[2]
            if self.last is not None:
                self.times.append(now - self.last)
            self.last = now
            if B.any_rank(bool(self.trainer.bad_loss), world):           # every rank takes the same decision at the same step
                self.nonfinite = state.global_step
            self.rules(state, control)
            if len(self.times) == 20:
                s = sum(self.times) / 20
                say("speed: %.1f s per step | %d steps in all | about %.1f h of training left" % (s, state.max_steps, s * (state.max_steps - state.global_step) / 3600))
            hours = (now - CFG["session_start"]) / 3600.0
            if B.any_rank(hours > CFG["session_limit_hours"], world) or state.global_step == CFG["pause_at_step"]:
                say("SESSION LIMIT at step %d of %d: saving and stopping. Run the same cell in a new session." % (state.global_step, state.max_steps))
                control.should_save = control.should_training_stop = True
            if state.global_step >= state.max_steps:
                control.should_evaluate = True                           # the plan's eval "at the end"

        def on_epoch_end(self, args, state, control, **kw):
            if abs(state.epoch - 1.0) < 5e-4:                            # not a session that stopped part-way: this hook also runs then
                self.epoch1_step, control.should_save = state.global_step, True

        def on_log(self, args, state, control, logs=None, **kw):
            self.rules(state, control)

        def on_evaluate(self, args, state, control, metrics=None, **kw):
            if not metrics or "eval_loss" not in metrics or not self.clean:
                return
            m = self.trainer.evaluate(eval_dataset=self.clean, metric_key_prefix="clean121")          # re-enters this hook with its own prefix; never read by a rule
            low = min(h["eval_loss"] for h in state.log_history if "eval_loss" in h)
            say("eval at step %d: eval_loss %.5f (minimum so far %.5f) | CLEAN slice %.5f, v20's figure %.4f, REPORTED only" % (state.global_step, metrics["eval_loss"], low, m["clean121_loss"], R.CLEAN_REPORTED))

        def on_save(self, args, state, control, **kw):
            if not state.is_world_process_zero:
                return
            path = os.path.join(args.output_dir, "checkpoint-%d" % state.global_step)
            json.dump(R.run_card(CFG), open(os.path.join(path, "run_card.json"), "w"), indent=1)
            dest = R.STOPPED if self.stop else R.LATEST                  # a stopped run never overwrites the last healthy checkpoint
            try:
                hub.put_dir(path, dest, "step %d" % state.global_step)
                say("mirrored step %d to %s/%s" % (state.global_step, hub.repo, hub.dest(dest)))
                if self.epoch1_step == state.global_step and not self.stop:
                    hub.put_dir(path, R.EPOCH1, "epoch 1, step %d: never read on DEV" % state.global_step, only=("adapter_model.safetensors", "adapter_config.json"))
                    say("epoch-1 checkpoint (step %d) mirrored; it is never read on DEV" % state.global_step)
            except Exception as e:                                       # noqa: BLE001  (the local checkpoint is still there; training goes on)
                self.mirror_failures += 1
                say("MIRROR FAILED at step %d (%s): training continues; tell the founder" % (state.global_step, type(e).__name__))
    return V21Callback()


def make_trainer_class():
    class V21Trainer(B.make_trainer_class()):
        bad_loss = False

        def training_step(self, *a, **kw):
            loss = super().training_step(*a, **kw)
            if not bool(torch.isfinite(loss.detach()).all()):
                self.bad_loss = True
            return loss
    return V21Trainer


def worst_case(enc, n=2):
    """SMOKE only: n rows of exactly smoke_longest tokens, made at the token level from the longest row, so the memory peak covers more than any real row so far (v17-v20: 1,078 tokens)."""
    e = max(enc, key=lambda x: len(x["input_ids"]))
    reply = sum(x != -100 for x in e["labels"])
    size, body = CFG["smoke_longest"], e["input_ids"][:-reply]
    ids = (body * (size // len(body) + 1))[:size - reply] + e["input_ids"][-reply:]
    row = {"input_ids": ids, "labels": [-100] * (size - reply) + ids[-reply:], "attention_mask": [1] * size}
    return [row] * n + enc[n:]


def finish(trainer, cb, hub, stats, tok):
    st = trainer.state
    if cb.times:
        say("average speed of this session: %.1f s per step over %d steps" % (sum(cb.times) / len(cb.times), len(cb.times)))
    if not trainer.is_world_process_zero():
        return
    if cb.stop:
        note = "a signed stop rule fired: this run is NOT final and nothing reruns automatically; the founder decides"
        hub.put_json(dict(cb.stop, global_step=st.global_step, of=st.max_steps, dataset_sha256=CFG["dataset_sha256"], checkpoint=hub.dest(R.STOPPED), mirror_failures=cb.mirror_failures, note=note,
                          log_tail=st.log_history[-30:]), R.MARKER, "STOPPED by rule %s at step %s" % (cb.stop["rule"], cb.stop["step"]), tries=6)
        say("STOPPED by rule (%s) at step %d. Marker uploaded. DO NOT RERUN: tell the founder." % (cb.stop["rule"], st.global_step))
    elif st.global_step >= st.max_steps:
        final = os.path.join(CFG["out_dir"], "adapter_final_v21")
        trainer.model.save_pretrained(final)
        tok.save_pretrained(final)
        weights = hashlib.sha256(open(os.path.join(final, "adapter_model.safetensors"), "rb").read()).hexdigest()
        ev = {k: [[h["step"], h[k]] for h in st.log_history if k in h] for k in ("eval_loss", "clean121_loss")}
        json.dump(dict(R.run_card(CFG), kind="FINAL", global_steps=st.global_step, max_steps=st.max_steps, weights_sha256=weights, commit=CFG["pin"], evals=ev, mirror_failures=cb.mirror_failures, **stats),
                  open(os.path.join(final, "training_manifest.json"), "w"), indent=1)
        c = hub.put_dir(final, R.FINAL, "v21 final adapter, dataset %s" % CFG["dataset_sha256"][:12], tries=6)
        say("FINISHED: the final adapter is in %s/%s | revision %s | weights sha256 %s" % (hub.repo, hub.dest(R.FINAL), getattr(c, "oid", "?"), weights))
    else:
        say("NOT FINISHED: step %d of %d. Run the same cell in a new session; it resumes." % (st.global_step, st.max_steps))


def train(tok, hub, build_model=None, make_args=None):
    rank, local, world = B.rank_info()
    enc = B.Encoder(tok)
    rows, valid, clean = (B.read_rows(n) for n in ("train.jsonl", "valid.jsonl", "clean121.jsonl"))
    enc.self_check(rows)
    items, dropped = enc.encode_all(rows, "train")
    ev, cl = enc.encode_all(valid[:CFG["eval_rows"]], "valid slice"), enc.encode_all(clean, "CLEAN slice")
    assert not any(ev[1].values()) and not any(cl[1].values()), "a row of a fixed slice was dropped: the slice would not be the fixed one"
    say("train rows: %d kept of %d | dropped: %d longer than %d tokens, %d tokenisation boundary" % (len(items), len(rows), dropped["too_long"], CFG["max_seq"], dropped["boundary"]))
    assert len(items) >= 0.98 * len(rows), "more than 2 percent of the rows were dropped: fix the data, do not train on the rest silently"
    longest = max(len(x["input_ids"]) for x in items)
    say("longest row: %d tokens | the smoke proved memory at %d%s" % (longest, CFG["smoke_longest"], ": THIS DATASET IS LONGER, watch for an out-of-memory stop" if longest > CFG["smoke_longest"] else ""))
    if CFG["mode"] == "smoke":
        items = worst_case(items)
    random.Random(CFG["seed"]).shuffle(items)
    model = (build_model or B.build_model)(local)
    args = (make_args or B.make_args)(world, n_train=len(items))
    object.__setattr__(args, "logging_nan_inf_filter", False)            # the default replaces a NaN in the log by an average
    cb = make_callback(hub)
    trainer = make_trainer_class()(model=model, args=args, train_dataset=B.ListDataset(items), eval_dataset=B.ListDataset(ev[0]), data_collator=B.make_collate(tok.pad_token_id), callbacks=[cb])
    cb.trainer, cb.clean = trainer, B.ListDataset(cl[0])
    trainer.train(resume_from_checkpoint=CFG["resume_path"])
    if torch.cuda.is_available():
        g = 1024 ** 3
        json.dump({"rank": rank, "peak_allocated_gb": torch.cuda.max_memory_allocated(local) / g, "peak_reserved_gb": torch.cuda.max_memory_reserved(local) / g, "gpu_gb": torch.cuda.get_device_properties(local).total_memory / g},
                  open(os.path.join(CFG["out_dir"], "v21_report_rank%d.json" % rank), "w"))
        say("GPU memory peak: %.2f GB allocated, %.2f GB reserved" % (torch.cuda.max_memory_allocated(local) / g, torch.cuda.max_memory_reserved(local) / g))
    finish(trainer, cb, hub, {"train_rows": len(items), "dropped": dropped, "processes": world}, tok)
    B.barrier()
    return trainer, cb


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    CFG.update(json.load(open(ap.parse_args(argv).config, encoding="utf-8")))
    import v21_g0
    v21_g0.require_g0()
    rank, local, _world = B.rank_info()
    torch.cuda.set_device(local)
    torch.manual_seed(CFG["seed"])
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(CFG["base_model"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    train(tok, R.Hub(CFG["mode"], CFG["root"], token=os.environ.get("HF_TOKEN")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
