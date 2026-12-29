# -*- coding: utf-8 -*-
"""THE v21 INDEX for the dataset builders: the 389 frozen rows (scripts/v21_index_frozen.json, read with load_frozen), and the gate that every shown fact of a row is one of them, BY HASH (founder, 2026-12-29).
Two `entry:` rows repeat the text of another key, so one text has one key here: 387. The older builds keep reading the served index; only v21 uses this module.
PRE_FREEZE names the batches written before the freeze: they keep the distractors they were written and read with (no new fact, and from batch 02 on none of T1's waiting facts); later batches choose from the whole index. The re-rendered reserve rows take no new fact as a distractor either."""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (REPO, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import v21_g0  # noqa: E402

NEW_KEYS = {"brela_search_name_before_registering": "company_registration", "efd_transmits_to_tra_automatically": "efd", "gn487a_wholesale_retail_meaning": "non_citizen_rules", "gn605a_underpayment_legal_consequences": "minimum_wage",
            "nssf_director_liability_unpaid_contributions": "nssf", "vat_rolling_twelve_months_meaning": "vat"}                              # key -> topic
NO_TOPIC_BEFORE = {"stamp_duty_property_transfer": "tax_administration", "tmda_replaces_tfda": "business_licence_levies"}                                # served keys that no old row or wording gives a topic; the register floors need one
ROW_TOPIC = {"tax_late_filing_penalty": "tax_administration"}                                                                                                   # the old rows label this TAX fact "company_registration", so every honest row of it failed the topic-against-fact rule; only the topic of a NEW row that answers from it changes
PRE_FREEZE = frozenset("""abstain_adjacent_01 abstain_adjacent_02 abstain_group_01 abstain_group_02 abstain_group_03 abstain_h08_01 abstain_h08_02 abstain_no_row_01 abstain_no_row_02 abstain_scope_trap_01 abstain_scope_trap_02
abstain_unrelated_01 abstain_unrelated_02 answer_1f_01 answer_1f_02 answer_2f_01 answer_2f_02 answer_3f_01 answer_3f_02 compute_01 compute_02 compute_03 multi_limb_01 multi_limb_02 pairs_01 pairs_02 topic_floor_ip_01 topic_floor_ip_02 yes_no_01 yes_no_02""".split())
_cache = {}


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def load():
    """{key: served text} of the frozen index, one key for a text."""
    v21_g0.require_g0()
    if "T" not in _cache:
        from scripts.v21_index_final import load_frozen
        keys, texts, _v = load_frozen()
        T = {k: t for k, t in zip(keys, texts) if not k.startswith("entry:")}
        if set(T.values()) != set(texts) or len(set(T.values())) != len(T) or not set(NEW_KEYS) <= set(T):
            raise ValueError("the frozen index is not what the v21 builders expect: %d keys, %d texts" % (len(T), len(set(texts))))
        _cache["T"] = T
    return dict(_cache["T"])


def checker():
    """the non-answering rule over the frozen index."""
    import non_answering as NA
    c = NA.Checker(load())
    c._key_topics().update({k: t for k, t in {**NEW_KEYS, **NO_TOPIC_BEFORE}.items() if k not in c._key_topics()})
    return c


def avoid_for(batch, waiting_keys):
    """the keys a batch may not take as a distractor (see PRE_FREEZE)."""
    if batch not in PRE_FREEZE:
        return set()
    return set(NEW_KEYS) | set(NO_TOPIC_BEFORE) | (set() if batch.endswith("_01") else set(waiting_keys))


def problems(rows):
    """[(id, why)] of the rows that show anything but frozen facts, or whose answering fact is not shown."""
    T, out = load(), []
    ok = {sha(t) for t in T.values()}
    for r in rows:
        if r["kind"] == "understand":
            continue
        hs = [sha(f) for f in r.get("facts") or []]
        keys = [k for k in (r.get("v21_answering_key") or "").split("+") if k]
        why = "it shows no fact" if not hs else "a shown fact is not in the frozen index" if not set(hs) <= ok else "its recorded hashes are not those of its facts" if r.get("fact_sha256") != hs else \
            "its answering fact is not in the index, or not shown" if [k for k in keys if k not in T or sha(T[k]) not in hs] else None
        if why:
            out.append((r["id"], why))
    return out


def refuse_unfrozen(rows):
    bad = problems(rows)
    if bad:
        sys.stderr.write("REFUSED: %d rows do not show the frozen index, first: %s: %s\n" % (len(bad), bad[0][0], bad[0][1]))
        raise SystemExit(1)
