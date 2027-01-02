# -*- coding: utf-8 -*-
"""The v22 eval check, whole, through its own driver and the v22 worker's trainer: a REAL transformers Trainer on CPU, the real valid rows, a tiny model with an "adapter" that can be switched off. Run by tests/test_v22_eval_check.py in a clean interpreter.
    python tests/_v22_eval_probe.py alive|dead WORKDIR        # dead: the model ignores its adapter, the fault the check exists to find"""
import contextlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "scripts", "qwen17")]
import _v21_train_probe as P  # noqa: E402


def main(kind, work):
    import torch
    from transformers import TrainingArguments
    import train_worker_v22 as V
    import v22_eval_check as E

    class Tiny(torch.nn.Module):
        def __init__(self):
            super().__init__()
            torch.manual_seed(1)
            self.e, self.lora, self.on = torch.nn.Embedding(100, 4), torch.nn.Parameter(torch.zeros(4)), True

        def forward(self, input_ids=None, attention_mask=None, labels=None, num_items_in_batch=None):
            return {"loss": (self.e(input_ids) + (self.lora if self.on and kind == "alive" else 0)).pow(2).mean()}

        @contextlib.contextmanager
        def disable_adapter(self):
            self.on = False
            yield
            self.on = True

    def load(model, folder):
        model.lora.data.fill_({"final": 0.5, "epoch1": 0.3}[os.path.basename(folder)])

    def args(world, n_train=0):
        return TrainingArguments(output_dir=os.path.join(work, "ck"), per_device_train_batch_size=1, per_device_eval_batch_size=1, report_to=[], use_cpu=True, remove_unused_columns=False, seed=1, label_names=["labels"], prediction_loss_only=True)

    def go(cfg, token):
        V.CFG.clear()
        V.CFG.update(cfg)
        os.chdir(cfg["out_dir"])
        E.measure(P.Tok(), build_model=lambda local: Tiny(), make_args=args, load=load)
    os.environ.update(WORLD_SIZE="1")
    here, out = os.getcwd(), io.StringIO()
    with contextlib.redirect_stdout(out):
        rep = E.run("p" * 40, work, time.time(), None, False, {"final": "x/final", "epoch1": "x/epoch1"}, go=go)
    os.chdir(here)
    return {"report": {k: v for k, v in rep.items() if k != "measured"}, "n": {s: len(rep["measured"][s]["final"]["rows"]) for s in rep["measured"]}, "left": sorted(os.listdir(work)), "out": out.getvalue()}


if __name__ == "__main__":
    print("PROBE_RESULT " + json.dumps(main(*sys.argv[1:])))
