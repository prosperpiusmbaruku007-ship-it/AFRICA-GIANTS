# -*- coding: utf-8 -*-
"""The v21 NON-ANSWERING DISTRACTOR RULE (founder's advisor, 2026-12-26). A fact may be shown as a distractor in an ABSTAIN row only if it does NOT answer the question:
  * it does not pass the abstain-label audit flags (i)-(iii) (`eval/controls/v21_phase0/abstain_label_audit.py`) against the question,
  * its key is not a declared answering key of that wording (the authored item's `answering_keys`, or the row's own `source` key),
  * it is not in the same KEY FAMILY as such a key (the first two underscore tokens of the key, e.g. `wcf_rate`),
  * it is not a SIBLING of such a key (key-token Jaccard >= 0.5, e.g. `wcf_accident_reporting_deadline` vs `wcf_disease_reporting_deadline`),
  * its content-word cover of the question is below 0.5 (the founder's DEV spot-sample: the 5 bad labels scored 0.5-0.8, the 2 good ones 0.22 / 0.33).
No import-time side effects (R40). Used by the pilot arm A builder and the DEV abstain rebuild."""
import importlib.util
import os

COVER_MAX = 0.5                                             # exclusive: a fact whose content-word cover of the question is 0.5 or more is treated as plausibly answering
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))


def _audit_module():
    p = os.path.join(REPO, "eval", "controls", "v21_phase0", "abstain_label_audit.py")
    spec = importlib.util.spec_from_file_location("abstain_label_audit_nonans", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sibling(a, b):
    ta, tb = set(a.split("_")), set(b.split("_"))
    return len(ta & tb) / len(ta | tb) >= 0.5


def family(key):
    return "_".join(key.split("_")[:2])


class Checker:
    def __init__(self):
        self.T, self.key_of, self.DECL, self.DS, self.flag, self.ANS = _audit_module().setup()

    def declared(self, authored_id, source=None):
        ks = set(self.DECL.get(authored_id) or []) if authored_id else set()
        for part in (source or "").replace("ap:", "").split("+"):
            if part in self.T:
                ks.add(part)
        return ks

    def fact_ok(self, question, key, authored_id=None, source=None):
        """True when the index row `key` may be shown as a distractor for `question`."""
        if key not in self.T:
            return False
        dec = self.declared(authored_id, source)
        if key in dec or family(key) in {family(k) for k in dec} or any(sibling(key, k) for k in dec):
            return False
        f = self.flag(question, [self.T[key]], self.DECL.get(authored_id) if authored_id else None, source)
        return not f["reasons"] and f["content_word_cover"] < COVER_MAX

    def set_flags(self, question, facts, authored_id=None, source=None):
        """The audit's flag result for the whole shown set (reasons empty = clean) plus the max content-word cover."""
        return self.flag(question, list(facts), self.DECL.get(authored_id) if authored_id else None, source)

    def candidates(self, authored_id, topic):
        """Production top-4 rows of that wording (mining result), then the same-topic rows seen in the top-4 of the other wordings of that topic (none for a cross-topic item)."""
        if not hasattr(self, "_mining"):
            import glob
            import json
            qd = os.path.join(REPO, "docs", "qwen17_authored_questions_v20")
            m = json.load(open(os.path.join(qd, "mining_result.json"), encoding="utf-8"))
            self._mining = {r["id"]: r for r in m["results"]}
            self._tk = {}
            for n in m["input_sha256"]:
                for it in json.load(open(os.path.join(qd, n), encoding="utf-8"))["items"]:
                    if it["id"] in self._mining and it["topic"] != "-":
                        c = self._tk.setdefault(it["topic"], {})
                        for x in self._mining[it["id"]]["top4"]:
                            if x["key"] in self.T:
                                c[x["key"]] = c.get(x["key"], 0) + 1
        own = [x["key"] for x in self._mining[authored_id]["top4"] if x["key"] in self.T] if authored_id in self._mining else []
        extra = sorted((k for k in self._tk.get(topic, {}) if k not in own), key=lambda k: (-self._tk[topic][k], k))
        return own + extra
