# -*- coding: utf-8 -*-
"""THE SEALED JUDGE AGAIN, ONLY AFTER ITS API FAILED in the v21 stage 2 (founder, 2026-12-30). Run by kaggle/RUN_V21_SEALED_REJUDGE.md on Kaggle, no GPU: the STORED sealed replies are graded again by the function stage 2 uses (eval_sealed_v21.run_judge: the pinned
judge, majority of 5, the frozen sealed keys) and only N1 / J:sealed change; the same decision rules then read the same stored inputs. It refuses when the sealed judge answered, when no API failure is recorded, and when the replies are not the ones that run scored.
Sealed files and replies come from the private repo only, stay under /tmp, and nothing sealed is printed: ids, counts and one letter each.
    python -X utf8 scripts/qwen17/v21_sealed_rejudge.py --record RELAY.txt DECISION.json OUT.json     # here, after the relay: check it and write the new decision file"""
import copy
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
STACK, RUN = "vllm_awq", "qwen17_v21_vllm_awq"
DECISION = "stage2_v21_decision_%s.json" % STACK
RESULT = "results/%s/sealed_rejudge.json" % RUN
PRIVATE_DIR = "/tmp/sealed_v21_rejudge"
SAME = ("rows", "answered", "errored", "N2", "N3", "N4", "N5", "PARTIAL", "spurious_tail_ids", "per_id")      # everything the replies alone decide


def _paths(repo):
    sys.path[:0] = [p for p in (HERE, os.path.join(repo, "scripts"), repo) if p not in sys.path]


def _json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def inputs_sha(decision):
    """names the stage-2 run a result belongs to."""
    return hashlib.sha256(json.dumps(decision["inputs"], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def failed_or_refuse(decision):
    s = (decision.get("inputs") or {}).get("sealed") or {}
    st = (s.get("N1") or {}).get("judge_status")
    if st == "ok":
        raise SystemExit("REFUSED: the sealed judge answered in that run. It is judged again only after an API failure.")
    if st != "api_errors":
        raise SystemExit("REFUSED: no sealed judge API failure is recorded in that run (status: %s)" % st)
    return s


def new_n1(sealed, letters):
    """N1 from one letter per ANSWER id, by the rule of eval_sealed_v21_core.aggregate (the test holds them equal): anything but C is in the queue."""
    ids = sorted(i for i, v in sealed["per_id"].items() if v[0] == "ANSWER")
    assert set(letters) <= set(ids) and set(letters.values()) <= {"C", "W", "U"}, "the letters are not for the ANSWER rows of that run"
    good, bad, n = [i for i in ids if letters.get(i) == "C"], [i for i in ids if letters.get(i) in ("W", "U")], len(ids)
    un = [i for i in ids if i not in letters]
    return dict(sealed["N1"], judge_status="ok", answer_items=n, judge_correct=len(good), judge_wrong=len(bad), unjudged=len(un), judge_correct_rate=round(len(good) / n, 4),
                best_case_rate_if_every_wrong_is_a_false_alarm=round((len(good) + len(bad)) / n, 4), queue_judge_wrong_ids=bad, unjudged_ids=un, adjudicated=False)


def apply(decision, letters):
    """A new decision file: the same stored inputs with N1 and the J:sealed coverage replaced, read by the same rules. `settle` and `v21_judge400.py rerun` accept it."""
    import stage2_v21_report as R
    failed_or_refuse(decision)
    x = copy.deepcopy(decision["inputs"])
    n1 = x["sealed"]["N1"] = new_n1(x["sealed"], letters)
    cov = {"generated": n1["answer_items"] - n1["unjudged"], "expected": n1["answer_items"]}
    if x.get("coverage"):
        x["coverage"]["J:sealed"] = cov
    if (x.get("limbs") or {}).get("coverage"):
        x["limbs"]["coverage"]["J:sealed"] = dict(cov)
    res = R.evaluate(x["new"], x["base"], sealed_v21=x["sealed"], limbs=x["limbs"], tier2_in_measured_system=x["tier2"], coverage=x["coverage"])
    return dict(decision, result=res, inputs=x, limbs=x["limbs"], sealed_judge_repeated_from=inputs_sha(decision))


def rejudge(rows, recs, decision, key, repo=REPO, judge=None):
    """the relayed document. `rows`: the frozen answers; `recs`: the stored replies of that run, id -> record."""
    import check_locked_facts as CLF
    import eval_sealed_v21 as SV
    old = failed_or_refuse(decision)
    if old.get("sha256") != SV.ANSWERS_SHA256:
        raise SystemExit("REFUSED: that run read another sealed file")
    if set(recs) != {r["id"] for r in rows}:
        raise SystemExit("REFUSED: the stored replies do not cover the sealed rows exactly")
    ph = _json(os.path.join(repo, "kaggle", "chike_config.json"))["refusal_phrases"]
    agg = lambda j: json.loads(json.dumps(SV.aggregate(rows, recs, j, ph, SV.safety_texts(), CLF.load_locked_facts(os.path.join(repo, "scripts", "locked_facts.json")), on_leak=lambda *a: None)))      # noqa: E731
    now = agg(None)
    diff = [k for k in SAME if now.get(k) != old.get(k)]
    if diff:
        raise SystemExit("REFUSED: these are not the replies that run scored, or the scoring code differs (%s)" % ", ".join(diff))
    j = SV.run_judge(rows, recs, key, judge=judge)
    if j["status"] != "ok":
        raise SystemExit("REFUSED: the judge API failed again (%d of %d rows). Nothing changed; this may be run again later." % (j["api_errors"], j["graded"]))
    is_c = SV.V19._is_correct
    letters = {i: "C" if is_c(v) else "U" if str(v["verdict"]) != "wrong" else "W" for i, v in sorted(j["verdicts"].items())}
    n1 = new_n1(old, letters)
    want = agg(j)["N1"]
    assert {k: n1[k] for k in want} == want, "N1 from the letters is not N1 from the scorer"
    res = apply(decision, letters)["result"]
    return {"what": "v21 stage 2: the sealed judge repeated after an API failure", "status": "ok", "run_inputs_sha256": inputs_sha(decision), "graded": j["graded"], "api_errors": j["api_errors"], "correct": n1["judge_correct"], "queued": n1["judge_wrong"],
            "answer_items": n1["answer_items"], "rate": n1["judge_correct_rate"], "decision": res["decision"], "failed": res["failed"], "pending": res["pending"], "per_id": letters}


def record(relay, decision_path, out):
    s = io.open(relay, encoding="utf-8").read()
    doc, dec = json.loads(s[s.index("{"):s.rindex("}") + 1]), _json(decision_path)
    bad = [] if doc.get("status") == "ok" else ["status %s" % doc.get("status")]
    bad += [] if doc.get("run_inputs_sha256") == inputs_sha(dec) else ["made for another stage-2 run"]
    bad += [] if len(doc.get("per_id") or {}) == doc.get("graded") else ["the numbers do not agree with each other"]
    new = None if bad else apply(dec, doc["per_id"])
    if new and (new["result"]["decision"], new["inputs"]["sealed"]["N1"]["judge_correct"]) != (doc["decision"], doc["correct"]):
        bad.append("the rules here do not give the relayed decision")
    if bad:
        print("REFUSED: " + "; ".join(bad))
        return 1
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(new, ensure_ascii=False, indent=1) + "\n")
    print("wrote %s | %s" % (out, new["result"]["decision"]))
    return 0


def fetch(api, download, pin, token):
    """(answers path, replies path, decision dict). The decision holds counts and ids; it is in the open reports, or among the withheld private files."""
    import report_upload as RU
    repo = pin["sealed_repo"]
    if api.repo_info(repo_id=repo, repo_type="dataset").private is not True:
        raise SystemExit("REFUSED: the sealed repo is not private")
    names = set(api.list_repo_files(repo, repo_type="dataset"))
    if RESULT in names:
        raise SystemExit("REFUSED: the sealed judge was already repeated for this run (%s)" % RESULT)
    replies = "results/%s/replies.json" % RUN
    if replies not in names:
        raise SystemExit("REFUSED: the stored sealed replies are not in the private repo (%s)" % replies)
    get = lambda rid, f, t, rev=None: download(rid, f, revision=rev, repo_type=t, token=token, local_dir=os.path.join(PRIVATE_DIR, t))      # noqa: E731
    found = [(RU.SMOKE_REPO, f, "model") for f in api.list_repo_files(RU.SMOKE_REPO) if f.startswith("reports/%s/" % RUN) and f.endswith("/" + DECISION)]
    if not found:
        found = [(repo, f, "dataset") for f in names if f == "results/%s/withheld/%s" % (RUN, DECISION)]
    if len(found) != 1:
        raise SystemExit("REFUSED: %d stage-2 decision files for this run, expected exactly 1" % len(found))
    dec = _json(get(*found[0]))
    failed_or_refuse(dec)                                                    # before any sealed file is opened
    return get(repo, pin["sealed_answers_path"], "dataset", pin["sealed_hf_commit"]), get(repo, replies, "dataset"), dec


def main(clone, api=None, download=None, secrets=None, judge=None):
    if not os.environ.get("KAGGLE_KERNEL_RUN_TYPE"):
        raise SystemExit("REFUSED: this runs on Kaggle only")
    _paths(clone)
    import v21_g0
    v21_g0.require_g0()
    import eval_sealed_v21 as SV
    pin = _json(os.path.join(clone, "scripts", "qwen17", "v21_stage2_pin.json"))
    if len(pin["sealed_answers_sha256"]) != 64 or len(pin["sealed_hf_commit"]) != 40:
        raise SystemExit("REFUSED: NOT READY. The sealed v21 set is not frozen and pinned, so no stage 2 has run.")
    if secrets is None:
        from kaggle_secrets import UserSecretsClient
        secrets = UserSecretsClient().get_secret
    token, key = secrets("AFRICA_GIANTS"), secrets("OPENROUTER_API_KEY")
    if not token or not key:
        raise SystemExit("REFUSED: attach the secrets AFRICA_GIANTS and OPENROUTER_API_KEY")
    if api is None:
        from huggingface_hub import HfApi, hf_hub_download
        api, download = HfApi(token=token), hf_hub_download
    answers, replies, dec = fetch(api, download, pin, token)
    rows = SV.load_answers(answers, pin["sealed_answers_sha256"])
    try:
        SV.apply_public_exemption(clone, rows)
        doc = rejudge(rows, _json(replies)["rows"], dec, key, repo=clone, judge=judge)
        text = json.dumps(doc, ensure_ascii=False, sort_keys=True)
        hit = SV.leak_fields(text, SV.needle_fields_answers(rows))
    finally:
        SV.clear_public_exemption()
    api.upload_file(path_or_fileobj=text.encode("utf-8"), path_in_repo=RESULT, repo_id=pin["sealed_repo"], repo_type="dataset", commit_message="v21 stage 2: sealed judge repeated after an API failure (ids, letters, counts)")
    if hit:
        raise SystemExit("RELAY | NOT PRINTED: the result holds a sealed-looking value (fields: %s). It is in the private repo only: %s" % (", ".join(sorted(hit)), RESULT))
    print("RELAY | sealed judge ok: %d correct, %d queued, of %d | decision %s | failed: %s | pending: %s" % (doc["correct"], doc["queued"], doc["answer_items"], doc["decision"], ", ".join(doc["failed"]) or "none", ", ".join(doc["pending"]) or "none"))
    print("RELAY | RESULT " + text)
    return doc


if __name__ == "__main__":
    _paths(REPO)
    if sys.argv[1:2] != ["--record"] or len(sys.argv) != 5:
        print(__doc__)
        sys.exit(2)
    import v21_g0
    v21_g0.require_g0()
    sys.exit(record(*sys.argv[2:]))
