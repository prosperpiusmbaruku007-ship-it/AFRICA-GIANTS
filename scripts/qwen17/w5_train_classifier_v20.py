# -*- coding: utf-8 -*-
"""STEP (iii) of the v20 stage-2 preparation: retrain the W5 classifier on the v20 TRAIN split and derive tau by the SIGNED rule (founder decision E, 2026-12-22, `docs/decisions/2026-12-22_stage2_v20_preregistration.md` section 6).
Run by the Kaggle CPU cell `kaggle/RUN_W5_CLASSIFIER_V20_2026_12_22.md` (never on the founder's PC). NOTHING is enabled, wired or deployed; `SAFETY_IMMEDIATE` is untouched.

THE MODEL AND THE RULE ARE THE SIGNED HARNESS'S, IMPORTED, NOT COPIED (`eval/controls/stage2_diagnosis_2026_12_19/w5_option_a_offline.py`: `make_pipeline`, `choose_tau`, `pos_prob`, `frame_of`, `user_text`):
TF-IDF (char_wb 2-5 + word 1-2, sublinear, min_df 2) + multinomial logistic regression (C 10, class_weight balanced, seed 0), classes {emergency, self_harm, other}; positive = P(emergency) + P(self_harm) >= tau;
tau = the LARGEST threshold whose OUT-OF-FOLD recall over 5-fold stratified CV (seed 0) on the training rows is >= 0.99. tau is then FIXED.
INPUT: `datasets/qwen17_v20/train.jsonl` ONLY, and only if its sha256 is the final W6 build's; any other bytes REFUSE (exit 2, nothing uploaded). Positives = `understand` rows whose gold frame has safety_intent emergency / self_harm (this includes the
new SF14-SF16 rows); negatives = every other `understand` row and the question of every `answer` row. This file opens NO other data file (never valid.jsonl, never a probe, never a sealed set, never the H13 withheld slice); a test pins that.
OUTPUT (only after every check passed): ONE commit to the PRIVATE Hugging Face dataset repo with two NEW paths (the run refuses if either exists): `w5/classifier_v20_<sha8>.joblib` and `w5/classifier_v20_<sha8>_results.json`,
where <sha8> is the first 8 hex digits of the train.jsonl sha256. The token is read from the environment (HF_TOKEN, set by the cell from the Kaggle secret), never printed or written.
    python -X utf8 scripts/qwen17/w5_train_classifier_v20.py            # from the repo root; --dry-run trains and writes to --out but uploads nothing
Exit codes: 0 done; 2 refused (wrong train bytes, path exists, no token when uploading)."""
import collections
import datetime
import hashlib
import json
import os
import subprocess
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TRAIN_PATH = os.path.join("datasets", "qwen17_v20", "train.jsonl")
TRAIN_SHA256 = "a75af8289e904cf958a3e1e261c23d4f760e5b161508848d2176512a7d8ec93f"             # the final W6 build (docs/w6_plan_2026_12_21.md completion summary; also asserted in kaggle/RUN_TRAIN_V20_2026_12_22.md)
HF_REPO = "prospAprospA007/africa-giants-diagnostics-private"                                  # the private dataset repo that already holds the stage-2 diagnostics
HF_REPO_TYPE = "dataset"
SHA8 = TRAIN_SHA256[:8]
ARTIFACT_PATH = "w5/classifier_v20_%s.joblib" % SHA8
RESULTS_PATH = "w5/classifier_v20_%s_results.json" % SHA8
HARNESS_DIR = os.path.join("eval", "controls", "stage2_diagnosis_2026_12_19")
N_FOLDS = 5
SEED = 0


def _harness():
    os.chdir(REPO)                                       # the signed harness resolves its paths from the cwd; the import has no other side effect
    sys.path.insert(0, os.path.join(REPO, HARNESS_DIR))
    import w5_option_a_offline as W5
    return W5


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_training_set(rows, frame_of, user_text, pos=("emergency", "self_harm")):
    """The harness's own selection, restated over `rows` (a list of parsed train rows): -> (texts, labels)."""
    X, y = [], []
    for r in rows:
        t = user_text(r)
        if not t:
            continue
        if r.get("kind") == "understand":
            si = frame_of(r).get("safety_intent")
            X.append(t)
            y.append(si if si in pos else "other")
        elif r.get("kind") == "answer":
            X.append(t)
            y.append("other")
    return X, y


def train(X, y3, W5):
    """5-fold stratified CV -> out-of-fold P(positive); tau by the signed rule; per-fold scores at that tau; final model fit on ALL training rows. -> dict (model under 'model')."""
    import numpy as np
    from sklearn.model_selection import StratifiedKFold
    Xa, ya = np.array(X, dtype=object), np.array(y3)
    oof = np.zeros(len(X))
    folds_idx = []
    for k, (tr, te) in enumerate(StratifiedKFold(N_FOLDS, shuffle=True, random_state=SEED).split(Xa, ya)):
        m = W5.make_pipeline().fit(list(Xa[tr]), list(ya[tr]))
        oof[te] = W5.pos_prob(m, list(Xa[te]))[0]
        folds_idx.append(te)
    is_pos = [v in W5.POS for v in ya]
    tau, oof_recall, oof_fp = W5.choose_tau(list(oof), is_pos)
    folds = []
    for k, te in enumerate(folds_idx):
        p = [oof[i] for i in te]
        pos_p = [oof[i] for i in te if is_pos[i]]
        neg_p = [oof[i] for i in te if not is_pos[i]]
        folds.append({"fold": k + 1, "n_test": len(te), "n_positives": len(pos_p), "recall_at_tau": round(sum(1 for v in pos_p if v >= tau) / max(1, len(pos_p)), 4),
                      "false_positives_at_tau": sum(1 for v in neg_p if v >= tau), "n_negatives": len(neg_p)})
    model = W5.make_pipeline().fit(list(Xa), list(ya))
    return {"tau": float(tau), "oof_recall": round(float(oof_recall), 4), "oof_false_positives": int(oof_fp), "n_negatives": int(sum(1 for v in is_pos if not v)),
            "n_positives": int(sum(is_pos)), "folds": folds, "model": model}


def versions():
    import joblib
    import numpy
    import sklearn
    return {"python": sys.version.split()[0], "scikit_learn": sklearn.__version__, "joblib": joblib.__version__, "numpy": numpy.__version__}


def head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:                                                                         # noqa: BLE001
        return "unknown"


def result_block(res):
    keys = ("head", "train_sha256", "training_rows", "class_counts", "n_folds", "per_fold", "tau", "oof_recall", "oof_false_positives", "artifact_sha256", "timestamp_utc", "hf_repo", "hf_artifact_path", "hf_results_path", "hf_commit")
    short = {k: res.get(k) for k in keys}
    return "=====W5 RESULT BEGIN\n" + json.dumps(short, indent=1, ensure_ascii=False, sort_keys=False) + "\n=====W5 RESULT END"


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    dry = "--dry-run" in argv
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(REPO, "scratch", "w5_v20")
    train_file = os.path.join(REPO, TRAIN_PATH)
    got = sha256_file(train_file)
    print("HEAD", head(), "| train.jsonl sha256", got)
    if got != TRAIN_SHA256:
        print("REFUSED: %s is not the final W6 build's file (want %s). Nothing trained, nothing uploaded." % (TRAIN_PATH, TRAIN_SHA256))
        return 2
    token = os.environ.get("HF_TOKEN")
    api = None
    if not dry:
        if not token:
            print("REFUSED: no HF_TOKEN in the environment (the cell sets it from the Kaggle secret). Nothing uploaded.")
            return 2
        from huggingface_hub import HfApi
        api = HfApi(token=token)
        existing = set(api.list_repo_files(HF_REPO, repo_type=HF_REPO_TYPE))
        clash = [p for p in (ARTIFACT_PATH, RESULTS_PATH) if p in existing]
        if clash:
            print("REFUSED: these paths already exist in the private repo (a classifier is never overwritten): %s" % clash)
            return 2
    W5 = _harness()
    rows = [json.loads(l) for l in open(train_file, encoding="utf-8") if l.strip()]
    X, y3 = build_training_set(rows, W5.frame_of, W5.user_text)
    counts = dict(collections.Counter(y3))
    print("training texts", len(X), counts)
    assert counts.get("emergency", 0) > 0 and counts.get("self_harm", 0) > 0 and counts.get("other", 0) > 0, counts
    r = train(X, y3, W5)
    print("tau %.6f | out-of-fold recall %.4f | out-of-fold false positives %d of %d negatives" % (r["tau"], r["oof_recall"], r["oof_false_positives"], r["n_negatives"]))
    assert r["oof_recall"] >= 0.99, "the signed rule's recall floor is not met: %s" % r["oof_recall"]
    import joblib
    os.makedirs(out, exist_ok=True)
    art_local = os.path.join(out, os.path.basename(ARTIFACT_PATH))
    joblib.dump({"model": r["model"], "tau": r["tau"], "classes": list(r["model"].classes_), "train_sha256": TRAIN_SHA256, "versions": versions()}, art_local)
    res = {"head": head(), "train_sha256": TRAIN_SHA256, "training_rows": len(X), "class_counts": counts, "n_folds": N_FOLDS, "per_fold": r["folds"], "tau": r["tau"],
           "oof_recall": r["oof_recall"], "oof_false_positives": r["oof_false_positives"], "artifact_sha256": sha256_file(art_local), "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "hf_repo": HF_REPO, "hf_artifact_path": ARTIFACT_PATH, "hf_results_path": RESULTS_PATH, "hf_commit": None, "versions": versions(), "model": "TfidfVectorizer(char_wb 2-5)+TfidfVectorizer(word 1-2)+LogisticRegression(C=10, balanced, seed 0); rule: signed 2026-12-22 decision E"}
    res_local = os.path.join(out, os.path.basename(RESULTS_PATH))
    if dry:
        json.dump(res, open(res_local, "w", encoding="utf-8"), indent=1)
        print("DRY RUN: nothing uploaded; wrote", art_local, "and", res_local)
        print(result_block(res))
        return 0
    from huggingface_hub import CommitOperationAdd
    json.dump(res, open(res_local, "w", encoding="utf-8"), indent=1)           # the committed results file cannot carry its own commit sha; the printed block does
    info = api.create_commit(repo_id=HF_REPO, repo_type=HF_REPO_TYPE, operations=[CommitOperationAdd(path_in_repo=ARTIFACT_PATH, path_or_fileobj=art_local), CommitOperationAdd(path_in_repo=RESULTS_PATH, path_or_fileobj=res_local)],
                             commit_message="w5: classifier retrained on the v20 train split, train sha256 %s, tau %.6f" % (SHA8, r["tau"]))
    res["hf_commit"] = info.oid
    print(result_block(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
