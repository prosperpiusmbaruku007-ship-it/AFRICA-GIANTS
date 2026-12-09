# -*- coding: utf-8 -*-
"""THE CHECKPOINT-CHOICE RULE, executed (docs/decisions/2026-12-09_checkpoint_choice_rule.md, written before any epoch-2 eval was seen).
    python scripts/qwen17/choose_checkpoint.py            # reads the Hub history of the private v17 repo, prints the choice and the two notebook settings
The rule: among the mirrored checkpoints that have an eval_loss AT THEIR OWN STEP, the best is the lowest eval_loss (a tie goes to the later step). The adapter is the FINAL one if its eval_loss is within 0.005 of that best (or is the best), else the best checkpoint.
The answer is a 40-hex Hugging Face commit sha, which the stage-1 and stage-2 notebooks take as ADAPTER_REVISION."""
import json
import re
import sys

REPO_ID = "prospAprospA007/africa-giants-adapter-v17"
TOLERANCE = 0.005          # signed 2026-12-09; changing it needs a new dated note, never an edit of this one


def choose(mirrors, final):
    """mirrors: [{'step', 'sha', 'eval_loss'}] each with an eval_loss logged at that very step. final: {'sha', 'step', 'eval_loss', 'proxy_step' (None, or the earlier eval step used because none was logged at the final step)}.
    Returns the chosen {'kind', 'sha', 'subdir', ...}. Raises on anything it cannot evaluate: cannot evaluate is not a choice."""
    if not final or final.get("eval_loss") is None or not re.fullmatch(r"[0-9a-f]{40}", final.get("sha") or ""):
        raise ValueError("the final adapter has no eval_loss or no 40-hex commit sha: nothing is chosen")
    rows = [m for m in mirrors if m.get("eval_loss") is not None and re.fullmatch(r"[0-9a-f]{40}", m.get("sha") or "")]
    if not rows:
        raise ValueError("no mirrored checkpoint has an eval_loss at its own step: nothing is chosen")
    best = min(rows, key=lambda m: (m["eval_loss"], -m["step"]))
    use_final = final["eval_loss"] <= best["eval_loss"] + TOLERANCE + 1e-12
    out = {"best_checkpoint": best, "final": final, "tolerance": TOLERANCE, "final_minus_best": round(final["eval_loss"] - best["eval_loss"], 6)}
    if use_final:
        out.update(kind="final", sha=final["sha"], subdir="", step=final["step"], eval_loss=final["eval_loss"])
    else:
        out.update(kind="checkpoint", sha=best["sha"], subdir="checkpoints/latest", step=best["step"], eval_loss=best["eval_loss"])
    return out


def _evals(state):
    return {h["step"]: h["eval_loss"] for h in state.get("log_history", []) if "eval_loss" in h and "step" in h}


def from_hub(repo_id=REPO_ID, token=None):
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi(token=token)
    commits = api.list_repo_commits(repo_id)                       # newest first; every mirror is its own commit

    def state_at(sha):
        return json.load(open(hf_hub_download(repo_id, "checkpoints/latest/trainer_state.json", revision=sha, token=token), encoding="utf-8"))
    mirrors, final = [], None
    for c in commits:
        m = re.fullmatch(r"checkpoint checkpoint-(\d+)", c.title)
        if m:
            step = int(m.group(1))
            ev = _evals(state_at(c.commit_id))
            mirrors.append({"step": step, "sha": c.commit_id, "eval_loss": ev.get(step)})
        elif c.title.startswith("qwen17 adapter") and final is None:
            final = {"sha": c.commit_id}
    if final is None:
        raise ValueError("no final-adapter commit ('qwen17 adapter, dataset sha256 ...') in the repo history: training has not finished")
    last = max(mirrors, key=lambda m: m["step"])                   # the final checkpoint's own mirror carries the last evals
    ev = _evals(state_at(last["sha"]))
    final["step"] = last["step"]
    if last["step"] in ev:
        final.update(eval_loss=ev[last["step"]], proxy_step=None)
    else:
        ps = max(ev)                                                # no eval at the final step: the last eval before it stands in, and the output says so
        final.update(eval_loss=ev[ps], proxy_step=ps)
    return mirrors, final


if __name__ == "__main__":
    mirrors, final = from_hub()
    res = choose([m for m in mirrors if m["step"] != final["step"]], final)
    print(json.dumps(res, indent=1))
    print('\nADAPTER_REVISION = "%s"\nADAPTER_SUBDIR   = "%s"' % (res["sha"], res["subdir"]))
    sys.exit(0)
