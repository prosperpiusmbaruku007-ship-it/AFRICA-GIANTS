# -*- coding: utf-8 -*-
"""Run ONE resume-trainer scenario in a CLEAN interpreter and print a JSON result as the last line. Used by tests/test_qwen17_resume_trainer.py.

WHY A SUBPROCESS: importing transformers.Trainer pulls in `datasets` and pyarrow; on Windows that import ACCESS-VIOLATES (segfault, exit 139) when the pytest process has already loaded other native libraries in the
wrong order (it killed the 2026-12-08 pre-push chunk 3). A fresh interpreter has the one import order that works, and the scenario's torch.load patching cannot leak into other tests.

    python tests/_resume_trainer_probe.py stock|lean|fresh"""
import json
import os
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))


def tiny_trainer(tmp, W, optimizer_cls, max_steps, resume_flag=True):
    import torch
    from transformers import TrainingArguments

    class Tiny(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.l = torch.nn.Linear(4, 4)

        def forward(self, x=None, labels=None):
            return {"loss": ((self.l(x) - labels) ** 2).mean()}

    class DS(torch.utils.data.Dataset):
        def __len__(self):
            return 16

        def __getitem__(self, i):
            g = torch.Generator().manual_seed(i)
            return {"x": torch.randn(4, generator=g), "labels": torch.randn(4, generator=g)}
    torch.manual_seed(0)
    model = Tiny()
    opt = optimizer_cls(model.parameters(), lr=1e-2)
    args = TrainingArguments(output_dir=str(tmp), per_device_train_batch_size=2, max_steps=max_steps, save_steps=2, use_cpu=True, report_to="none", logging_steps=1, save_strategy="steps",
                             remove_unused_columns=False, lr_scheduler_type="cosine", learning_rate=1e-2, save_total_limit=3)
    W.CFG["resume_optimizer"] = resume_flag
    return W.make_trainer_class()(model=model, args=args, train_dataset=DS(), optimizers=(opt, None)), model, opt


def scenario(name):
    import torch
    import train_worker as W
    tmp = tempfile.mkdtemp()
    if name == "stock":
        tr, _m, _o = tiny_trainer(tmp, W, torch.optim.AdamW, 2)
        tr.train()
        ck = os.path.join(tmp, "checkpoint-2")
        has_opt = os.path.isfile(os.path.join(ck, "optimizer.pt"))
        tr2, _m2, _o2 = tiny_trainer(tmp, W, torch.optim.AdamW, 4)
        tr2.train(resume_from_checkpoint=ck)
        return {"has_optimizer_file": has_opt, "global_step": tr2.state.global_step, "optimizer_state_restored": any(len(v) for v in tr2.optimizer.state.values())}
    if name == "lean":
        class FakeBnb(torch.optim.AdamW):                       # the bitsandbytes signature: load_state_dict(sd, move_to_device=True)
            is_paged = True
            page_mng = type("M", (), {"paged_tensors": []})()
            seen = {}

            def load_state_dict(self, state_dict, move_to_device=True):
                FakeBnb.seen["move_to_device"] = move_to_device
                return super().load_state_dict(state_dict)
        tr, _m, _o = tiny_trainer(tmp, W, FakeBnb, 2)
        tr.train()
        ck = os.path.join(tmp, "checkpoint-2")
        maps, placed = [], []
        real_load = torch.load
        torch.load = lambda *a, **k: (maps.append(k.get("map_location")), real_load(*a, **k))[1]
        real_place = W.place_optimizer_state
        W.place_optimizer_state = lambda opt, **k: placed.append(True) or real_place(opt, **k)
        tr2, _m2, _o2 = tiny_trainer(tmp, W, FakeBnb, 4)
        tr2.train(resume_from_checkpoint=ck)
        return {"move_to_device": FakeBnb.seen.get("move_to_device"), "cpu_maps": sum(1 for m in maps if m == "cpu"), "placed": bool(placed), "global_step": tr2.state.global_step}
    if name == "fresh":
        tr, _m, _o = tiny_trainer(tmp, W, torch.optim.AdamW, 2)
        tr.train()
        ck = os.path.join(tmp, "checkpoint-2")
        saved = tr.lr_scheduler.state_dict()["last_epoch"]
        tr2, _m2, o2 = tiny_trainer(tmp, W, torch.optim.AdamW, 3, resume_flag=False)
        before = len(o2.state)
        tr2.train(resume_from_checkpoint=ck)
        return {"global_step": tr2.state.global_step, "saved_last_epoch": saved, "last_epoch_after": tr2.lr_scheduler.state_dict()["last_epoch"], "optimizer_state_before_resume": before}
    raise SystemExit("unknown scenario " + name)


if __name__ == "__main__":
    print("PROBE_RESULT " + json.dumps(scenario(sys.argv[1])))
