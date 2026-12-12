# -*- coding: utf-8 -*-
"""GPU facts for the requant notebooks (2026-12-12). Why this exists: requant2 ran ~6.8 h inside `quantize` with no exit line (expected 1-3 h). Advisor's suspicion (UNCONFIRMED): the llmc venv installs torch>=2.10 from PyPI whose CUDA build needs a newer
driver than Kaggle's, so llmcompressor silently compresses on the CPU ("No accelerator available!"). This module (a) picks the torch wheel backend (cu126 / cu128 / cu130) that the DRIVER can run, (b) is the check that runs INSIDE a venv with the GPUs visible
(`python requant_gpu.py --check`: torch version, torch.version.cuda, cuda available, device is a T4, an fp16 matmul on cuda:0), (c) recognises the "No accelerator" line in a quantizer log.
Pure standard library at import (R40); torch is imported only inside `check`."""
import json
import re
import subprocess
import sys

# torch wheel backends published for torch 2.10-2.14, newest first, with the CUDA release each bundles
BACKENDS = (("cu130", (13, 0)), ("cu128", (12, 8)), ("cu126", (12, 6)))
MIN_DRIVER_CUDA = (12, 0)       # a driver older than CUDA 12.0 cannot run any of these wheels
TORCH_SPEC = "torch>=2.10,<=2.14.1"
CPU_LINE = re.compile(r"no accelerator|no cuda|cuda is not available|falling back to cpu|running on cpu", re.I)


def parse_driver_cuda(smi_text):
    """(major, minor) from the header of plain `nvidia-smi` ("CUDA Version: 12.4"), or None."""
    m = re.search(r"CUDA Version:\s*(\d+)\.(\d+)", smi_text or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def pick_backend(driver_cuda):
    """The newest torch wheel backend whose bundled CUDA the driver supports natively; a 12.x driver older than the newest 12.x wheel runs a cu126 wheel through CUDA minor-version compatibility (any 12.x driver from 12.0).
    Returns (backend, note) or (None, reason)."""
    if not driver_cuda:
        return None, "the driver's CUDA version could not be read from nvidia-smi"
    if tuple(driver_cuda) < MIN_DRIVER_CUDA:
        return None, "driver CUDA %d.%d is older than 12.0: no torch>=2.10 wheel can run" % tuple(driver_cuda)
    for name, ver in BACKENDS:
        if tuple(driver_cuda) >= ver:
            return name, "driver CUDA %d.%d runs the %s wheel natively" % (driver_cuda[0], driver_cuda[1], name)
    return "cu126", "driver CUDA %d.%d is older than the cu126 wheel: running it through CUDA 12.x minor-version compatibility" % tuple(driver_cuda)


def torch_install_args(backend):
    """The uv arguments that pin the torch build: `uv pip install --torch-backend cuXXX torch>=2.10,<=2.14.1`."""
    return ["--torch-backend", backend, TORCH_SPEC]


def log_shows_cpu(text):
    """The lines of a quantizer log that say it is not using an accelerator (empty = none seen)."""
    return [l.strip()[:200] for l in (text or "").replace("\r", "\n").split("\n") if CPU_LINE.search(l)]


def evaluate_check(d, want_name="T4", want_gpus=1):
    """Problems (empty = fine) in the dict `check` returns. Pure."""
    bad = []
    if not d.get("torch"):
        return ["torch could not be imported: %s" % d.get("error", "?")]
    if not d.get("cuda_available"):
        bad.append("torch.cuda.is_available() is False (torch %s built for CUDA %s, driver CUDA %s): the quantizer would run on the CPU" % (d.get("torch"), d.get("torch_cuda"), d.get("driver_cuda")))
    devs = d.get("devices") or []
    if len(devs) < want_gpus:
        bad.append("torch sees %d GPU(s), need %d" % (len(devs), want_gpus))
    if devs and not all(want_name in n for n in devs):
        bad.append("device names %s do not all contain %r" % (devs, want_name))
    if not d.get("matmul_ok"):
        bad.append("the fp16 matmul on cuda:0 did not run (%s)" % d.get("matmul_error", "no result"))
    return bad


def check():
    """Runs INSIDE a venv with the GPUs visible. Never raises: the verdict is in the returned dict."""
    out = {"python": sys.version.split()[0]}
    try:
        smi = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
        dc = parse_driver_cuda(smi)
        out["driver_cuda"] = "%d.%d" % dc if dc else None
        q = subprocess.run(["nvidia-smi", "--query-gpu=driver_version,name", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip().splitlines()
        out["nvidia_smi"] = q
        import torch
        out["torch"], out["torch_cuda"], out["cuda_available"] = torch.__version__, torch.version.cuda, bool(torch.cuda.is_available())
        out["devices"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())] if out["cuda_available"] else []
        if out["cuda_available"]:
            try:
                a = torch.randn(512, 512, device="cuda:0", dtype=torch.float16)
                s = float((a @ a).float().abs().sum().item())
                torch.cuda.synchronize()
                out["matmul_ok"] = bool(s == s and s != float("inf"))
            except Exception as e:           # reported, not raised
                out["matmul_ok"], out["matmul_error"] = False, "%s: %s" % (type(e).__name__, str(e)[:200])
    except Exception as e:
        out["error"] = "%s: %s" % (type(e).__name__, str(e)[:300])
    out["problems"] = evaluate_check(out)
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        r = check()
        print(json.dumps(r, ensure_ascii=False))
        sys.exit(0 if not r["problems"] else 5)
    print(__doc__)
