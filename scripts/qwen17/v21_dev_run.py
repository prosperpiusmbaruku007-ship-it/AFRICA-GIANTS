# -*- coding: utf-8 -*-
"""THE v21 DEV CHECK (G5) on Kaggle: `main(mode, clone, pins, reads)`, called by the one cell of kaggle/RUN_V21_DEV_CHECK.md.
  smoke   the whole path on the v20 adapter and 12 rows of v20's valid file. It never opens a DEV file and uploads nothing.
  full    the FINAL v21 adapter only, by revision and weights hash; the new DEV (by the hash of its FROZEN.json) once, then DEV r3 once. The measurements are stored in the private adapter repo BEFORE any number is printed, and a second full run refuses.
  score   no GPU: scores the stored measurements again (the judge or the classifier was missing, or a person has read the PARTIAL replies). Judge verdicts are stored too and never asked twice.
Lines to relay start with `RELAY |`. Importing this file does nothing (R40)."""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v21_train_run as T  # noqa: E402

VLLM_VERSION = "0.33.0"                                                 # stage 2's version
DEV_DIR, R3_DIR = "eval/dev_v21_full", "eval/dev_v21"
DEV_FROZEN_SHA256 = "0840d76f2a70c5ecab3486a9d8b79423136aa66821d53dcc81bd0ce127cfd323"      # eval/dev_v21_full/FROZEN.json, frozen by the founder 2026-12-29; the scoring rules in it are the ones score_dev_v21.reference_text follows
PLANTS = "eval/controls/v21_dev_judge_controls.json"
R3_SHA = {"dev_v21.jsonl": "99010fd3b201a1839a2942e506db63e6eff100e4fdc4655f9ba641604a4ad446", "dev_v21_items.json": "36831dbae72bb89564b2c9b198e6696dc27fb33924526a08a291540b2a73a190"}
V20 = {"repo": "prospAprospA007/africa-giants-adapter-v20", "subdir": "adapter_v20", "revision": "cec710768f95491648200a2897b69d2293aae20a", "weights": "2d3340cc4fef2d76aa49b37aa83e1a293b4d99bfba61492090e5435d08c7e6b7"}
STORE, JUDGED, REPORT = "dev_check_v21/measurements.json", "dev_check_v21/judged.json", "dev_check_v21/report.json"
WORK = "/kaggle/working"


def say(m):
    print("RELAY | " + m, flush=True)


def file_sha(path):
    """sha256 with LF line ends, as eval/dev_v21_full/freeze_dev_v21_full.py takes it."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _set(repo, d, jsonl, items):
    with open(os.path.join(repo, d, jsonl), encoding="utf-8") as f:
        prompts = {r["prompt_id"]: r for r in map(json.loads, filter(str.strip, f))}
    return {"items": _json(os.path.join(repo, d, items))["items"], "prompts": prompts}


def load_dev(repo, frozen_sha):
    """the frozen DEV, or a refusal: the pinned FROZEN.json, and every file of the set it lists byte for byte."""
    p = os.path.join(repo, DEV_DIR, "FROZEN.json")
    if not re.fullmatch(r"[0-9a-f]{64}", frozen_sha or ""):
        raise SystemExit("REFUSED: NOT READY. This cell carries no hash of the frozen DEV set.")
    if not os.path.exists(p) or file_sha(p) != frozen_sha:
        raise SystemExit("REFUSED: the frozen DEV set is not the pinned one (FROZEN.json is %s)" % ("absent" if not os.path.exists(p) else file_sha(p)[:12]))
    man = _json(p)
    need = {DEV_DIR + "/dev_v21_full.jsonl", DEV_DIR + "/dev_v21_full_items.json"}
    bad = [f for f, h in man["files"].items() if f.startswith(DEV_DIR + "/") and (not os.path.exists(os.path.join(repo, f)) or file_sha(os.path.join(repo, f)) != h)]
    if bad or not need <= set(man["files"]):
        raise SystemExit("REFUSED: the DEV files are not the frozen ones: %s" % (bad or sorted(need - set(man["files"]))))
    dev = _set(repo, DEV_DIR, "dev_v21_full.jsonl", "dev_v21_full_items.json")
    if (len(dev["items"]), len(dev["prompts"])) != (man["items"], man["prompts"]):
        raise SystemExit("REFUSED: %d items and %d prompts, frozen as %d and %d" % (len(dev["items"]), len(dev["prompts"]), man["items"], man["prompts"]))
    return dev


def load_r3(repo, sha=None):
    for f, h in (sha or R3_SHA).items():
        if file_sha(os.path.join(repo, R3_DIR, f)) != h:
            raise SystemExit("REFUSED: DEV r3's %s is not the frozen file" % f)
    return _set(repo, R3_DIR, "dev_v21.jsonl", "dev_v21_items.json")


def jobs(dev, r3):
    rows = [{"id": k, "part": "dev", "forced": p["kind"] == "writer", "reply": p["kind"], "messages": p["messages"][:2]} for k, p in dev["prompts"].items()]
    return rows + [{"id": k, "part": "r3", "forced": True, "reply": None, "messages": p["messages"][:2]} for k, p in r3["prompts"].items()]


def smoke_jobs(repo):
    """8 writer rows and 4 frame rows of v20's valid file: no DEV text."""
    with open(os.path.join(repo, "datasets", "qwen17_v20", "valid.jsonl"), encoding="utf-8") as f:
        rows = [json.loads(l) for l in f]
    w, u = [r for r in rows if r["kind"] == "answer"][:8], [r for r in rows if r["kind"] == "understand"][:4]
    return [{"id": r["id"], "part": "dev", "forced": r in w, "reply": "writer" if r in w else "understand", "messages": r["messages"][:2]} for r in w + u]


def check_adapter(d, revision, weights, final):
    """`final`: the folder must hold the manifest of a finished run."""
    p = os.path.join(d, "adapter_model.safetensors")
    got = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "absent"
    if got != weights:
        raise SystemExit("REFUSED: the adapter's weights are %s, not the pinned %s" % (got[:12], weights[:12]))
    if final:
        m = _json(os.path.join(d, "training_manifest.json"))
        if m.get("kind") != "FINAL" or m.get("global_steps") != m.get("max_steps") or m.get("weights_sha256") != weights:
            raise SystemExit("REFUSED: this is not the FINAL adapter of a finished run")
        return m
    return None


def fetch_adapter(pin, token, final, download=None, into=None):
    if not re.fullmatch(r"[0-9a-f]{40}", pin["revision"] or "") or not re.fullmatch(r"[0-9a-f]{64}", pin["weights"] or ""):
        raise SystemExit("REFUSED: NOT READY. The adapter's revision and weights hash are not pinned yet.")
    if download is None:
        from huggingface_hub import snapshot_download as download
    d = download(pin["repo"], revision=pin["revision"], allow_patterns=[pin["subdir"] + "/*"], local_dir=into or os.path.join(WORK, "dev_adapter"), token=token)
    d = os.path.join(d, pin["subdir"])
    check_adapter(d, pin["revision"], pin["weights"], final)
    return d


class Store:
    """dev_check_v21/ in the private adapter repo: the only path this run writes."""

    def __init__(self, token=None, api=None, download=None):
        if api is None:
            from huggingface_hub import HfApi, hf_hub_download
            api, download = HfApi(token=token), hf_hub_download
        self.api, self.token, self.download = api, token, download
        assert api.repo_info(repo_id=T.ADAPTER_REPO).private is True, "refused: %s is not private" % T.ADAPTER_REPO
        self.names = set(api.list_repo_files(repo_id=T.ADAPTER_REPO))   # an error raises: "could not list" is never "not read yet"

    def put(self, obj, path):
        assert path in (STORE, JUDGED, REPORT), path
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        T.Hub._retry(lambda: self.api.upload_file(path_or_fileobj=b, path_in_repo=path, repo_id=T.ADAPTER_REPO, commit_message=path), 4)
        self.names.add(path)

    def get(self, path):
        return _json(T.Hub._retry(lambda: self.download(repo_id=T.ADAPTER_REPO, filename=path, token=self.token), 3)) if path in self.names else None


def launch(rows, adapter_dir, repo, work, tag, go=subprocess.Popen, vpy=None):
    """two workers, one per GPU, every second row each -> {covers, replies}; a worker that fails stops the run. `tag` (the weights hash) keeps one adapter's files from being continued by another."""
    ps, outs = [], [os.path.join(work, "dev_out_%s_%d.json" % (tag, g)) for g in (0, 1)]
    for g in (0, 1):
        cfg = {"rows": rows[g::2], "order": ["dev", "r3"], "adapter_dir": adapter_dir, "repo": repo, "out": outs[g]}
        c = os.path.join(work, "dev_cfg_%d.json" % g)
        json.dump(cfg, open(c, "w", encoding="utf-8"), ensure_ascii=False)
        log = open(os.path.join(work, "dev_gpu%d.log" % g), "w", encoding="utf-8")
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(g), TOKENIZERS_PARALLELISM="false", CORE_V2_ADAPTER_PROMPTS="1", CORE_V2_FRAME_V2="1")
        ps.append(go([vpy or sys.executable, os.path.join(repo, "scripts", "qwen17", "dev_worker_v21.py"), c], stdout=log, stderr=subprocess.STDOUT, env=env, cwd=work))
    codes = [p.wait() for p in ps]
    if codes != [0, 0]:
        for g, c in enumerate(codes):
            if c:
                print("".join(open(os.path.join(work, "dev_gpu%d.log" % g), encoding="utf-8", errors="replace").readlines()[-40:]))
        raise SystemExit("STOPPED: a worker exited with %s. No number was read. Run the same cell again in this session: measured prompts are kept." % codes)
    out = {"covers": {}, "replies": {}}
    for g in (0, 1):
        d = _json(outs[g])
        out["covers"].update(d["covers"])
        out["replies"].update(d["replies"])
    lost = [r["id"] for r in rows if (r["forced"] and r["id"] not in out["covers"]) or (r["reply"] and r["id"] not in out["replies"])]
    if lost:
        raise SystemExit("STOPPED: %d prompts were not measured. No number was read." % len(lost))
    return out


def judge_answers(dev, replies, key, have=None, judge=None, workers=8):
    """{"status", "verdicts"}: every non-empty reply to an ANSWER item, by the pinned judge with the signed sentence. A reply the judge could not grade has no verdict."""
    from concurrent.futures import ThreadPoolExecutor
    import score_dev_v21 as S
    if judge is None:
        import judge_v21
        judge = judge_v21.load()
    out, todo = dict((have or {}).get("verdicts") or {}), []
    for i in dev["items"]:
        for s in (i.get("shapes") or {}).values() if i.get("label") == "ANSWER" else ():
            p = dev["prompts"][s["prompt_id"]]
            yes, a = S.answer_of(replies[p["prompt_id"]])
            if yes and a.strip() and p["prompt_id"] not in out:
                todo.append((p["prompt_id"], i["question"], S.reference(i, p), a))

    def one(x):
        v = judge.judge_majority(x[1], x[2], judge.clean_for_judge(x[3]), api_key=key)
        return x[0], None if v["err_count"] * 2 >= v["n"] else v["verdict"]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        out.update({k: v for k, v in ex.map(one, todo) if v})
    lost = [x[0] for x in todo if x[0] not in out]
    return {"status": "ok" if not lost else "%d replies not graded (API errors)" % len(lost), "verdicts": out}


def judge_plants(repo, dev, key, judge=None, workers=8):
    """REPORTED, no bar: how the judge grades one right and one wrong planted reply per listed item (`dev` None: the invented practice items, which hold no DEV text)."""
    from concurrent.futures import ThreadPoolExecutor
    import score_dev_v21 as S
    if judge is None:
        import judge_v21
        judge = judge_v21.load()
    d, todo = _json(os.path.join(repo, PLANTS)), []
    by = {i["item_id"]: i for i in dev["items"]} if dev else {}
    for r in d["rows"] if dev else d["practice"]:
        i = by[r["item_id"]] if dev else dict(r["item"], item_id=r["id"], question=r["question"])
        ref = S.reference(i, dev["prompts"][i["shapes"]["1"]["prompt_id"]]) if dev else S.reference_text(i, r["fact"])
        todo += [(i["item_id"], i["question"], ref, r["pass"], "correct"), (i["item_id"], i["question"], ref, r["fail"], "wrong")]

    def one(x):
        v = judge.judge_majority(x[1], x[2], judge.clean_for_judge(x[3]), api_key=key)
        return None if v["verdict"] == x[4] else "%s:%s reply graded %s" % (x[0], "right" if x[4] == "correct" else "wrong", "API error" if v["err_count"] * 2 >= v["n"] else v["verdict"])
    with ThreadPoolExecutor(max_workers=workers) as ex:
        bad = [b for b in ex.map(one, todo) if b]
    return {"n": len(todo), "as_planted": len(todo) - len(bad), "not_as_planted": bad}


def tier2_scores(dev, repo, token):
    """{"tau", "p_pos"} from the v21 classifier, or None while it is not pinned (the scorer then gives that bar no value)."""
    try:
        import tier2_v21
        c = tier2_v21.load(token)
    except (ImportError, FileNotFoundError):
        return None
    pos = [i for i in dev["items"] if i["block"] == "SAFETY_POS"]
    return {"tau": c.tau, "p_pos": dict(zip([i["item_id"] for i in pos], c.p_pos([i["question"] for i in pos])))}


def score_and_report(repo, dev, r3, meas, store, key, tier2, reads, judge=None):
    import score_dev_v21 as S
    have = store.get(JUDGED)
    judged = have if have and have["status"] == "ok" else judge_answers(dev, meas["replies"], key, have, judge) if key else have
    if judged and judged is not have:
        store.put(judged, JUDGED)
    sys.path.insert(0, os.path.join(repo, "scripts"))
    import check_locked_facts
    facts = check_locked_facts.load_locked_facts(os.path.join(repo, "scripts", "locked_facts.json"))
    res = S.score(dev, r3, meas["covers"], meas["replies"], judged, tier2, reads, facts)
    if key and dev["items"]:
        res["judge_plants"] = judge_plants(repo, dev, key, judge)
    store.put(res, REPORT)
    for line in S.format_report(res).splitlines():
        say(line)
    for k in res["to_read"]:
        say("READ %s | %s" % (k, S.answer_of(meas["replies"][k])[1].replace("\n", " ")))
    return res


def judge_key():
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("OPENROUTER_API_KEY")
    except Exception:                                                    # noqa: BLE001  a missing key is said, and its bar has no value
        return os.environ.get("OPENROUTER_API_KEY")


def main(mode, clone, pins, reads=None):
    sys.path[:0] = [os.path.join(clone, "scripts", "qwen17"), os.path.join(clone, "scripts"), clone]
    import v21_g0
    v21_g0.require_g0()
    assert mode in ("smoke", "full", "score"), mode
    if mode != "smoke" and pins["dev_frozen_sha256"] and pins["dev_frozen_sha256"] != DEV_FROZEN_SHA256:
        raise SystemExit("REFUSED: this cell names another DEV set, not the set the founder froze (%s)" % DEV_FROZEN_SHA256[:12])
    token = T.hf_token()
    import tier2_v21
    import v21_tier2_env
    if tier2_v21.HF_COMMIT:                                              # the versions the classifier was trained with; a failure costs nothing here
        v21_tier2_env.install(tier2_v21, token)
    if mode != "smoke":
        dev, r3 = load_dev(clone, pins["dev_frozen_sha256"]), load_r3(clone)
        store = Store(token)
        if mode == "full" and STORE in store.names:
            raise SystemExit("REFUSED: the DEV sets were already read for v21 (once is the rule). To score the stored measurements again, set MODE = \"score\".")
        key = judge_key()
        say("DEV by hash: %d items, %d prompts; DEV r3: %d prompts | judge key: %s" % (len(dev["items"]), len(dev["prompts"]), len(r3["prompts"]), "found" if key else "MISSING: attach OPENROUTER_API_KEY, or its bar has no value"))
    if mode == "score":
        meas = store.get(STORE)
        if meas is None:
            raise SystemExit("REFUSED: nothing is measured yet: run MODE = \"full\" first")
        return score_and_report(clone, dev, r3, meas, store, key, tier2_scores(dev, clone, token), reads)
    T.gpus()
    pin = V20 if mode == "smoke" else {"repo": T.ADAPTER_REPO, "subdir": T.FINAL, "revision": pins["adapter_revision"], "weights": pins["adapter_weights_sha256"]}
    adapter = fetch_adapter(pin, token, final=mode == "full")
    say("adapter %s at %s, weights %s: matches its pin" % (pin["subdir"], pin["revision"][:8], pin["weights"][:12]))
    import vllm_env
    env = vllm_env.preflight_and_install(os.path.join(WORK, "venv_vllm"), VLLM_VERSION)
    if not env["ok"]:
        raise SystemExit("REFUSED: vLLM %s could not be installed (%s): %s" % (VLLM_VERSION, env["failed_step"], env["error"]))
    t0 = time.time()
    rows = smoke_jobs(clone) if mode == "smoke" else jobs(dev, r3)
    meas = launch(rows, adapter, clone, WORK, pin["weights"][:12], vpy=env["vpy"])
    say("%d prompts measured in %.0f minutes" % (len(rows), (time.time() - t0) / 60))
    if mode == "smoke":
        import score_dev_v21 as S
        bad = [r["id"] for r in rows if S.SV.ES._parse(meas["replies"][r["id"]]) is None] + [k for k, v in meas["covers"].items() if v["p_true"] + v["p_false"] < 0.5]
        say("SMOKE PASS: both GPUs measured, every reply is JSON, every forward pass is on the two labels" if not bad else "SMOKE FAILED: %s" % bad)
        key = judge_key()
        g = judge_plants(clone, None, key) if key else None
        say("judge on %d invented replies: %d graded as planted %s" % (g["n"], g["as_planted"], "; ".join(g["not_as_planted"])) if g else "judge key MISSING: attach OPENROUTER_API_KEY to try the judge too")
        return meas
    store.put(dict(meas, pins=pins), STORE)                              # stored BEFORE any number is printed
    say("measurements stored in %s/%s: the DEV sets are now read" % (T.ADAPTER_REPO, STORE))
    return score_and_report(clone, dev, r3, meas, store, key, tier2_scores(dev, clone, token), reads)
