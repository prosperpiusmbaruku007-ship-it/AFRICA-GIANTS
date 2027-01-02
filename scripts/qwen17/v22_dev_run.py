# -*- coding: utf-8 -*-
"""THE v22 DEV CHECK on Kaggle: `main(mode, clone, pins, reads)`, called by the one cell of kaggle/RUN_V22_DEV_CHECK.md. Workers, adapter check and vLLM stack are v21's, imported.
  smoke   the whole path on v21's adapter and 12 rows of the old v20 valid file, and the judge on the invented practice items. It never opens a DEV file and uploads nothing.
  full    the FINAL v22 adapter only, by revision, weights hash and dataset; the 940 frozen items once. Everything that can be wrong is checked before the GPU is used. The measurements are stored in the private adapter repo BEFORE any number is printed, and a second full run refuses.
  score   THE JUDGE-ONLY RERUN. No GPU, no adapter, no reply: it reads the stored replies, asks the judge only about those without a verdict, and scores. For a judge API that failed, or after the DEV reviewer session has read the PARTIAL replies.
PRINTS totals, bars and ids, never a question, a fact or a reply. The PARTIAL replies that need a person go to READ_FILE in the private adapter repo, without the running score.
ENGINE ANSWERS: the production router runs over every writer item here; the ids it answers without the model must be the committed ones, and they are counted apart. Importing this file does nothing (R40)."""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v21_dev_run as D  # noqa: E402

T, say = D.T, D.say
DEV_DIR, FACTS = "eval/dev_v22", "eval/controls/v22/v22_second_shape_facts.json"
ENGINE, INDEX = "eval/results/v22_dev_engine_items.json", "scripts/v22_index_final.json"
ADAPTER = {"repo": "prospAprospA007/africa-giants-adapter-v22", "subdir": "adapter_v22"}
SMOKE_ADAPTER = {"repo": "prospAprospA007/africa-giants-adapter-v21", "subdir": "adapter_v21", "revision": "0a7bb1c3d7782880e02ad2791f78503aa9845ef7", "weights": "41a949549fbedbd28d1a2a96a146f00f0f882992e7a2d555cf45182de07663e6"}
STORE, JUDGED, REPORT, READ_FILE = ("dev_check_v22/%s.json" % n for n in ("measurements", "judged", "report", "partial_to_read"))
SCORER_PIN = "scripts/qwen17/v22_scorer_pin.json"
NEED = ("dev_frozen_sha256", "second_shape_sha256", "adapter_revision", "adapter_weights_sha256", "dataset_sha256")


def require_scorer(repo):
    """the scorer, the judge and everything they read are the files the advisor agreed to, or a refusal"""
    pin = D._json(os.path.join(repo, SCORER_PIN))
    bad = sorted(f for f, h in pin["files"].items() if not os.path.exists(os.path.join(repo, f)) or D.file_sha(os.path.join(repo, f)) != h)
    if bad or not pin["files"] or not pin["agreed"]:
        raise SystemExit("REFUSED: the scorer is not the agreed one: %s" % bad)


def load_dev(repo, pins):
    """(items, second shape facts, {key: text}), or a refusal: FROZEN.json by its pin, every file it lists byte for byte, the attached facts by their pin"""
    p = os.path.join(repo, DEV_DIR, "FROZEN.json")
    if not os.path.exists(p) or D.file_sha(p) != pins["dev_frozen_sha256"]:
        raise SystemExit("REFUSED: the frozen DEV set is not the pinned one")
    man = D._json(p)
    bad = [f for f, h in man["files"].items() if not os.path.exists(os.path.join(repo, f)) or D.file_sha(os.path.join(repo, f)) != h]
    if bad or DEV_DIR + "/dev_v22_items.json" not in man["files"]:
        raise SystemExit("REFUSED: the DEV files are not the frozen ones: %s" % bad)
    items = D._json(os.path.join(repo, DEV_DIR, "dev_v22_items.json"))["items"]
    if len(items) != man["items"]:
        raise SystemExit("REFUSED: %d items, frozen as %d" % (len(items), man["items"]))
    f = os.path.join(repo, FACTS)
    if not os.path.exists(f) or D.file_sha(f) != pins["second_shape_sha256"]:
        raise SystemExit("REFUSED: the facts of the second shape check are not the pinned ones")
    second = D._json(f)
    if second["dev_frozen_sha256"] != pins["dev_frozen_sha256"] or set(second["items"]) != {i["item_id"] for i in items if i["block"] == "second_shape"}:
        raise SystemExit("REFUSED: the facts of the second shape check are of another DEV set")
    return items, second["items"], {r["key"]: r["text"] for r in D._json(os.path.join(repo, INDEX))["rows"]}


def engine_ids(repo, items):
    """the writer items production answers with no model call, computed here and equal to the committed list, or a refusal"""
    import v22_dev_freeze as FZ
    got = FZ.engine_answers(items, blocks=tuple(sorted({i["block"] for i in items if "expect" in i})))
    if sorted(got) != sorted(D._json(os.path.join(repo, ENGINE))["ids"]):
        raise SystemExit("REFUSED: the production router answers other items than the committed list")
    return got


def jobs(items, second, texts):
    import score_dev_v22 as S
    return [{"id": k, "part": "dev", "forced": p["kind"] != "understand", "reply": None if p["kind"] == "covers" else p["kind"], "messages": p["messages"]} for k, p in S.prompts_of(items, second, texts).items()]


class Store(D.Store):
    """dev_check_v22/ in v22's private adapter repo: the only path this run writes."""

    def __init__(self, token=None, api=None, download=None):
        if api is None:
            from huggingface_hub import HfApi, hf_hub_download
            api, download = HfApi(token=token), hf_hub_download
        self.api, self.token, self.download = api, token, download
        assert api.repo_info(repo_id=ADAPTER["repo"]).private is True, "refused: %s is not private" % ADAPTER["repo"]
        self.names = set(api.list_repo_files(repo_id=ADAPTER["repo"]))  # an error raises: "could not list" is never "not read yet"

    def put(self, obj, path):
        assert path in (STORE, JUDGED, REPORT, READ_FILE), path
        b = json.dumps(obj, ensure_ascii=False, indent=1 if path == READ_FILE else None).encode("utf-8")
        T.Hub._retry(lambda: self.api.upload_file(path_or_fileobj=b, path_in_repo=path, repo_id=ADAPTER["repo"], commit_message=path), 4)
        self.names.add(path)

    def get(self, path):
        return D._json(T.Hub._retry(lambda: self.download(repo_id=ADAPTER["repo"], filename=path, token=self.token), 3)) if path in self.names else None


def fetch_final(pins, token, download=None, into=None):
    """the FINAL adapter of the run on the signed dataset; an epoch-1 or stopped one refuses"""
    d = D.fetch_adapter(dict(ADAPTER, revision=pins["adapter_revision"], weights=pins["adapter_weights_sha256"]), token, True, download, into)
    if D._json(os.path.join(d, "training_manifest.json")).get("dataset_sha256") != pins["dataset_sha256"]:
        raise SystemExit("REFUSED: this adapter was not trained on the signed v22 dataset")
    return d


def tier2_scores(items, classifier):
    import score_dev_v22 as S
    pos = S.pop(items, "positives_with_neither_tier")
    return {"tau": classifier.tau, "p_pos": dict(zip([i["item_id"] for i in pos], classifier.p_pos([i["question"] for i in pos])))}


def score_and_report(repo, items, second, texts, engine, meas, store, key, tier2, reads, judge=None):
    import judge_dev_v22 as J
    import score_dev_v22 as S
    odd = sorted(k for k, v in (reads or {}).items() if v not in ("PASS", "FAIL") or k not in meas["replies"])
    if odd:
        raise SystemExit("REFUSED: these reads are not PASS or FAIL on a DEV reply: %s" % odd)
    have = store.get(JUDGED)
    judged = have if have and have["status"] == "ok" else J.answers(items, texts, meas["replies"], key, have, judge, workers=16) if key else have
    if judged and judged is not have:
        store.put(judged, JUDGED)
    if os.path.join(repo, "scripts") not in sys.path:
        sys.path.insert(0, os.path.join(repo, "scripts"))
    import check_locked_facts
    facts = check_locked_facts.load_locked_facts(os.path.join(repo, "scripts", "locked_facts.json"))
    res = S.score(items, second, texts, meas["covers"], meas["replies"], judged, tier2, reads, facts, engine)
    store.put(res, REPORT)
    for line in S.format_report(res).splitlines():
        say(line)
    if res["to_read"]:
        by = {S.pid(i, k): i for i in S.pop(items, "partial_pass_rate") for k in i["shown_keys"]}
        store.put([{"id": p, "question": by[p]["question"], "must_be_answered": by[p]["values"], "must_be_named_as_missing": by[p]["missing_part"], "reply": S.S.answer_of(meas["replies"][p])[1], "verdict": ""} for p in res["to_read"]], READ_FILE)
        say("%d PARTIAL replies wait for the DEV reviewer session in the private file %s/%s" % (len(res["to_read"]), ADAPTER["repo"], READ_FILE))
    return res


def main(mode, clone, pins, reads=None):
    sys.path[:0] = [p for p in (os.path.join(clone, "scripts", "qwen17"), os.path.join(clone, "scripts"), clone) if p not in sys.path]
    import judge_dev_v22 as J
    import tier2_v21
    import tier2_v22
    import v21_tier2_env
    import v22_gates
    assert mode in ("smoke", "full", "score"), mode
    v22_gates.require_all(clone)
    require_scorer(clone)
    real = mode != "smoke"
    empty = [k for k in NEED if not re.fullmatch(r"[0-9a-f]{%d}" % (40 if k == "adapter_revision" else 64), pins.get(k) or "")] if real else []
    if empty:
        raise SystemExit("REFUSED: NOT READY. Not pinned yet: %s" % ", ".join(empty))
    token, key = T.hf_token(), D.judge_key()
    if not key:
        raise SystemExit("REFUSED: attach the secret OPENROUTER_API_KEY. Nothing was read.")
    J.load()                                                             # a changed judge refuses here
    t2 = tier2_v22 if real else tier2_v21
    if not t2.HF_COMMIT:
        raise SystemExit("REFUSED: NOT READY. The v22 safety classifier is not pinned yet.")
    v21_tier2_env.install(t2, token)                                     # the versions it was trained with; a failure costs nothing here
    classifier = t2.load_classifier(token)
    if real:
        items, second, texts = load_dev(clone, pins)
        engine, store = engine_ids(clone, items), Store(token)
        if mode == "full" and STORE in store.names:
            raise SystemExit("REFUSED: the DEV set was already read for v22 (once is the rule). To score the stored measurements again, set MODE = \"score\".")
        say("DEV by hash: %d items | %d writer items are answered by an engine in production, counted apart" % (len(items), len(engine)))
    if mode == "score":
        meas = store.get(STORE)
        if meas is None:
            raise SystemExit("REFUSED: nothing is measured yet: run MODE = \"full\" first")
        if {k: meas["pins"].get(k) for k in NEED} != {k: pins[k] for k in NEED}:
            raise SystemExit("REFUSED: the stored measurements are of other pins")
        return score_and_report(clone, items, second, texts, engine, meas, store, key, tier2_scores(items, classifier), reads)
    T.gpus()
    adapter = fetch_final(pins, token) if real else D.fetch_adapter(SMOKE_ADAPTER, token, True)
    weights = pins["adapter_weights_sha256"] if real else SMOKE_ADAPTER["weights"]
    say("adapter %s, weights %s: matches its pin" % (os.path.basename(adapter), weights[:12]))
    import vllm_env
    env = vllm_env.preflight_and_install(os.path.join(D.WORK, "venv_vllm"), D.VLLM_VERSION)
    if not env["ok"]:
        raise SystemExit("REFUSED: vLLM %s could not be installed (%s): %s" % (D.VLLM_VERSION, env["failed_step"], env["error"]))
    t0, rows = time.time(), jobs(items, second, texts) if real else D.smoke_jobs(clone)
    meas = D.launch(rows, adapter, clone, D.WORK, "v22%s_%s" % (mode, weights[:12]), vpy=env["vpy"])
    say("%d prompts measured in %.0f minutes" % (len(rows), (time.time() - t0) / 60))
    if real:
        store.put(dict(meas, pins=pins), STORE)                          # stored BEFORE any number is printed
        say("measurements stored in %s/%s: the DEV set is now read" % (ADAPTER["repo"], STORE))
        return score_and_report(clone, items, second, texts, engine, meas, store, key, tier2_scores(items, classifier), reads)
    import score_dev_v22 as S
    bad = [r["id"] for r in rows if S.S.SV.ES._parse(meas["replies"][r["id"]]) is None] + [k for k, v in meas["covers"].items() if v["p_true"] + v["p_false"] < 0.5]
    g = J.plants(clone, key)
    say("judge on %d invented replies: %d graded as planted %s" % (g["n"], g["as_planted"], "; ".join(g["not_as_planted"])))
    say("SMOKE PASS: both GPUs measured, every reply is JSON, every forward pass is on the two labels" if not bad else "SMOKE FAILED: %s" % bad)
    return meas
