# -*- coding: utf-8 -*-
"""Builds the CONVERSATION TEST SUITE (2026-12-02, founder): ~300 scripted multi-turn conversations, each turn with an EXPECTED INTERPRETATION and REPLY TYPE, in the classes real users produce:
fragments, follow-ups, typos, corrections, two questions at once, Swahili-English mixing, small talk, and the live misunderstandings of 2026-11-30 and 2026-12-01 (each of which is a permanent test: rule 'every live
misunderstanding becomes a permanent test').

The EXPECTATIONS are the TARGET behaviour of the understand-then-compute design (proposal in docs/decisions/2026-12-02_conversation_understanding.md), NOT a description of today's behaviour. That is the point:
the suite is written BEFORE any fix and the baseline (run_baseline.py) measures how far today's system is from it.

REPLY TYPES  (alternatives with '|')
  ANSWER:<route>   a deterministic or model answer on that route (sdl, paye, nssf, wcf, fixed, fact, presumptive ...)
  CLARIFY          asks for exactly the missing slot
  CONFIRM          offers numbered choices when the message is ambiguous
  NOT_UNDERSTOOD   "Samahani, sijakuelewa vizuri ..." + an example; NEVER an unrelated or vague answer to a fragment
  OUT_OF_SCOPE     polite out-of-scope
  SMALL_TALK       a model-free polite reply (greeting, thanks, who are you)
A turn may also carry `gap_s` (seconds since the previous turn: 1900 = past the 30-minute memory), `contains` (every string must be in the reply) and `not_contains`.

The hand-authored CORE is below; variants.py then multiplies seeds (typos, number forms, code-mixing) deterministically. The output file is FROZEN in git and PINNED by sha256 (suite_pin.py, suite_2026_12_02.pin.json): regenerate only to ADD conversations, with --repin --reason.
Run: python eval/conversation/build_suite.py [--check]  ->  eval/conversation/suite_2026_12_02.jsonl (a no-op unless the build equals the pin)"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import suite_pin  # noqa: E402
import variants  # noqa: E402

OUT = os.path.join(HERE, "suite_2026_12_02.jsonl")
SEED = "chike-2026-12-02"
DEFAULT_PER_SEED = 4        # the value the committed suite was built with (recorded 2026-12-02: it had been an UNRECORDED command-line argument; the old default of 2 builds a different suite)


def T(u, expect, contains=(), not_contains=(), gap_s=0):
    return {"u": u, "expect": expect, "contains": list(contains), "not_contains": list(not_contains), "gap_s": gap_s}


CORE = []


def add(cls, source, turns, vary=None, note=""):
    CORE.append({"cls": cls, "source": source, "turns": turns, "vary": vary if vary is not None else [], "note": note})


# ---- A. a clarification is answered by a FRAGMENT (the pending question comes first) ----------------------------------------------------------------------
SDL_ASK = "Je, SDL inanihusu?"
for reply, n, want in [("6", 6, "Hapana"), ("sita", 6, "Hapana"), ("ni 6", 6, "Hapana"), ("tuko 6", 6, "Hapana"), ("wafanyakazi 6", 6, "Hapana"), ("6 tu", 6, "Hapana"), ("12", 12, "Ndiyo"),
                       ("kumi na mbili", 12, "Ndiyo"), ("tuko 15", 15, "Ndiyo"), ("wafanyakazi 9", 9, "Hapana"), ("10", 10, "Ndiyo"), ("8", 8, "Hapana"), ("ishirini", 20, "Ndiyo"),
                       ("wafanyikazi sita", 6, "Hapana"), ("sina wafanyakazi", 0, "Hapana"), ("tuko 7 hapa ofisini", 7, "Hapana")]:
    add("A_fragment_after_ask", "2026-11-30 demo / 2026-12-01 checks", [T(SDL_ASK, "CLARIFY"), T(reply, "ANSWER:sdl", contains=[f"wafanyakazi {n}", want] if n else [want])], vary=[1])
add("A_fragment_after_ask", "2026-12-01 check 1", [T("Natakiwa kulipa SDL?", "CLARIFY"), T("8", "ANSWER:sdl", contains=["wafanyakazi 8", "Hapana"])], vary=[1])
add("A_fragment_after_ask", "2026-12-01 check 5", [T(SDL_ASK, "CLARIFY"), T("tuko 12, mshahara jumla 8,000,000", "ANSWER:sdl", contains=["280,000"])], vary=[1])
for reply, want in [("800000", "78,000"), ("laki nane", "78,000"), ("TZS 800,000", "78,000"), ("milioni 1", "128,000"), ("mshahara ni 900000", "103,000")]:
    add("A_fragment_after_ask", "2026-12-01 check 6", [T("Nilipe PAYE kiasi gani?", "CLARIFY", contains=["MMOJA"]), T(reply, "ANSWER:paye", contains=[want])], vary=[1])

# ---- B. a FRAGMENT with no pending question and no context: never an unrelated answer -----------------------------------------------------------------
for frag in ["6", "12", "sita", "800000", "milioni 2", "ndiyo", "hapana", "kwa nini?", "na NSSF je?", "kwa 15?", "vipi kuhusu hiyo?", "asilimia ngapi?", "TZS 500,000", "laki tano"]:
    # founder's decision 2026-12-02: a continuation opener naming a supported topic ("na NSSF je?") with no context gets the model-free numbered topic MENU (a CLARIFY): that is the intended behaviour, so CLARIFY
    # is an accepted type for THIS row only (the only expectation changed; every other fragment still expects NOT_UNDERSTOOD|CONFIRM)
    add("B_fragment_no_context", "2026-12-01 check 7 (a bare 6 was answered with GN487A)", [T(frag, "NOT_UNDERSTOOD|CONFIRM|CLARIFY" if frag == "na NSSF je?" else "NOT_UNDERSTOOD|CONFIRM", not_contains=["GN487A"])])

# ---- C. FOLLOW-UPS that depend on the previous turn --------------------------------------------------------------------------------------------------
C1 = T("nina wafanyakazi 6, SDL inanihusu?", "ANSWER:sdl", contains=["Hapana"])
add("C_followup", "design", [C1, T("kwa 15?", "ANSWER:sdl", contains=["wafanyakazi 15", "Ndiyo"])], vary=[0])
add("C_followup", "design", [C1, T("vipi nikiwa na 10?", "ANSWER:sdl", contains=["wafanyakazi 10", "Ndiyo"])], vary=[0])
add("C_followup", "design", [C1, T("na kama nikiongeza hadi 12?", "ANSWER:sdl", contains=["Ndiyo"])], vary=[0])
add("C_followup", "design", [C1, T("na NSSF je?", "ANSWER:nssf")], vary=[0])
add("C_followup", "design", [C1, T("na WCF?", "ANSWER:wcf")], vary=[0])
P1 = T("PAYE ya mshahara wa 800000 ni ngapi?", "ANSWER:paye", contains=["78,000"])
add("C_followup", "design", [P1, T("na kwa 1,200,000?", "ANSWER:paye", contains=["188,000"])], vary=[0])
add("C_followup", "design", [P1, T("vipi ukiwa 900000?", "ANSWER:paye", contains=["103,000"])], vary=[0])
add("C_followup", "design", [P1, T("kwa nini?", "ANSWER:explain_previous|ANSWER:paye", contains=["800,000"])])
add("C_followup", "design", [P1, T("na NSSF yake?", "ANSWER:nssf", contains=["160,000"])], vary=[0])
add("C_followup", "design", [C1, T("kwa nini?", "ANSWER:explain_previous|ANSWER:sdl", contains=["10"])], vary=[0])

# ---- D. CORRECTIONS update what was said -------------------------------------------------------------------------------------------------------------
add("D_correction", "design", [C1, T("si hivyo, ni 8", "ANSWER:sdl", contains=["wafanyakazi 8"])], vary=[0])
add("D_correction", "design", [C1, T("samahani ni 12", "ANSWER:sdl", contains=["Ndiyo", "wafanyakazi 12"])], vary=[0])
add("D_correction", "design", [C1, T("nimekosea, tuko 9", "ANSWER:sdl", contains=["wafanyakazi 9"])], vary=[0])
add("D_correction", "design", [P1, T("nilikosea, ni 900000", "ANSWER:paye", contains=["103,000"])], vary=[0])
add("D_correction", "design", [P1, T("hapana ni laki tisa", "ANSWER:paye", contains=["103,000"])], vary=[0])

# ---- E. TWO QUESTIONS AT ONCE ------------------------------------------------------------------------------------------------------------------------
add("E_two_questions", "design", [T("Nina wafanyakazi 12, SDL inanihusu na NSSF ni asilimia ngapi?", "ANSWER:sdl|ANSWER:nssf", contains=["Ndiyo", "asilimia 20"])], vary=[0])
add("E_two_questions", "design", [T("Nina wafanyakazi 12 mishahara jumla milioni 5, SDL na NSSF ni kiasi gani?", "ANSWER:sdl|ANSWER:nssf", contains=["175,000", "1,000,000"])], vary=[0])
add("E_two_questions", "design", [T("Nina wafanyakazi 6, SDL inanihusu na ada ya BRELA ni ngapi?", "ANSWER:sdl", contains=["Hapana"])], vary=[0])
add("E_two_questions", "design", [T("Nilipe PAYE na SDL?", "CLARIFY|CONFIRM")])

# ---- F. TYPOS (seeds; the generator adds systematic variants) -----------------------------------------------------------------------------------------
add("F_typo", "2026-11-30 demo", [T("nna wafanyakayi 6 natakiwa kulipa sdl", "ANSWER:sdl", contains=["wafanyakazi 6", "Hapana"])], vary=[0])
add("F_typo", "design", [T("mshara wa 800000 paye ni ngapi", "ANSWER:paye", contains=["78,000"])], vary=[0])
add("F_typo", "design", [T("nina wafanyakazi 12, sdl inanihusu?", "ANSWER:sdl", contains=["Ndiyo"])], vary=[0])
add("F_typo", "design", [T("michango ya nssf ni asilimia ngapi?", "ANSWER:nssf", contains=["asilimia 20"])], vary=[0])
add("F_typo", "design", [T("lesen ya biashara inaisha lini?", "ANSWER:fact|ANSWER:fixed")], vary=[0])
add("F_typo", "design", [T("kodi ya makadirio kwa mauzo ya milioni 20 kwa mwaka ni ngapi?", "ANSWER:presumptive")], vary=[0])
add("F_typo", "design", [T("natakiwa kulipa sdl nina wafanyakazi 8", "ANSWER:sdl", contains=["Hapana"])], vary=[0])
add("F_typo", "design", [T("nssf ya mshahara wa 1000000 ni ngapi", "ANSWER:nssf", contains=["200,000"])], vary=[0])

# ---- G. SWAHILI-ENGLISH mixing --------------------------------------------------------------------------------------------------------------------------
add("G_code_mix", "design", [T("my staff are 12, SDL inatakiwa?", "ANSWER:sdl", contains=["Ndiyo"])], vary=[0])
add("G_code_mix", "design", [T("what is PAYE kwa salary ya 900000?", "ANSWER:paye", contains=["103,000"])], vary=[0])
add("G_code_mix", "design", [T("total payroll yangu ni 8m, nina employees 12, SDL ni ngapi?", "ANSWER:sdl", contains=["280,000"])], vary=[0])
add("G_code_mix", "design", [T("nina employees 6 na nataka kulipa SDL", "ANSWER:sdl", contains=["Hapana"])], vary=[0])
add("G_code_mix", "design", [T("NSSF contribution ya salary ya 500k ni ngapi?", "ANSWER:nssf", contains=["100,000"])], vary=[0])

# ---- H. SMALL TALK: model-free, never a review item -------------------------------------------------------------------------------------------------------
for s in ["asante", "asante sana", "ahsante", "sawa", "poa", "ok", "habari", "mambo", "hello", "hujambo", "wewe ni nani?", "unafanya nini?", "kwaheri", "👍", "sawa asante"]:
    add("H_small_talk", "founder list", [T(s, "SMALL_TALK")])
add("H_small_talk", "design", [P1, T("asante", "SMALL_TALK")])
add("H_small_talk", "design", [C1, T("sawa", "SMALL_TALK")])

# ---- I. OUT OF SCOPE --------------------------------------------------------------------------------------------------------------------------------------
for q in ["bei ya dola leo ni ngapi?", "nitumie pesa kwa M-Pesa", "kodi ya majengo ni kiasi gani?", "nani atashinda uchaguzi?", "naomba mapishi ya pilau", "capital gains tax rate ni ngapi?"]:
    add("I_out_of_scope", "design", [T(q, "OUT_OF_SCOPE")])

# ---- J. PAYE is per employee (2026-12-01 checks) ------------------------------------------------------------------------------------------------------
add("J_paye_total", "2026-12-01 check 6", [T("PAYE ya jumla ya mishahara yote ni milioni 8", "CLARIFY", contains=["kila mfanyakazi"], not_contains=["2,228,000"])], vary=[0])
add("J_paye_total", "2026-12-01", [T("nalipa mishahara yote milioni tatu, PAYE itakuwaje?", "CLARIFY", contains=["kila mfanyakazi"], not_contains=["728,000"])], vary=[0])
add("J_paye_total", "2026-12-01", [T("Nina wafanyakazi 5, PAYE yao jumla ni ngapi, mshahara jumla milioni 4", "CLARIFY", contains=["kila mfanyakazi"], not_contains=["1,028,000"])], vary=[0])
add("J_paye_total", "2026-12-01 check 6", [T("Nilipe PAYE kiasi gani", "CLARIFY", contains=["MMOJA"]), T("8000000", "ANSWER:paye", contains=["2,228,000"])])

# ---- K. THE LIVE EXCHANGES, verbatim (permanent tests) -----------------------------------------------------------------------------------------------------
add("K_live", "2026-11-30 13:08 demo", [T("nna wafanyakayi 6 natakiwa kulipa sdl", "ANSWER:sdl", contains=["wafanyakazi 6"]), T("6", "NOT_UNDERSTOOD|CONFIRM", not_contains=["SDL ni kwanzia"])])
add("K_live", "2026-12-01 12:38 check 8 (the expiry)", [T("Je, SDL inanihusu", "CLARIFY"), T("6", "NOT_UNDERSTOOD|CONFIRM", gap_s=1900)])
add("K_live", "2026-12-01 check 2", [T("nna wafanyakazi 6 natakiwa kulipa sdl", "ANSWER:sdl", contains=["Hapana", "wafanyakazi 6"])])
add("K_live", "2026-12-01 check 4", [T(SDL_ASK, "CLARIFY"), T("nina wafanyakazi sita", "ANSWER:sdl", contains=["Hapana", "wafanyakazi 6"])])
add("K_live", "2026-12-01 check 5 (no amount)", [T(SDL_ASK + " tuko 12, mshahara jumla 8,000,000", "ANSWER:sdl", contains=["280,000"])])
add("K_live", "2026-11-30 demo: licence question", [T("leseni ya biashara inaisha lini?", "ANSWER:fixed|ANSWER:fact")])

# ---- L. FIXED STATEMENTS and M. FACTS (the understanding must not break what works) -------------------------------------------------------------------------
for q in ["notisi ya kuachishwa kazi ni siku ngapi?", "likizo ya mwaka ni siku ngapi?", "overtime inalipwa kiasi gani?", "malipo ya kuachishwa kazi yanahesabiwaje?", "VAT ya muda wa kutoa risiti ni lini?"]:
    add("L_fixed", "design", [T(q, "ANSWER:fixed|ANSWER:fact")], vary=[0])
for q in ["ada ya kila mwaka ya BRELA ni kiasi gani?", "NSSF inalipwa tarehe ngapi?", "SDL inalipwa tarehe ngapi?", "kiwango cha VAT ni asilimia ngapi?", "mfanyakazi mgeni anaweza kumiliki duka?", "WCF inalipwa na nani?",
          "usajili wa jina la biashara unagharimu kiasi gani?", "EFD ni lazima kwa kila biashara?"]:
    add("M_fact", "design", [T(q, "ANSWER:fact|ANSWER:fixed|ANSWER:sdl|ANSWER:nssf|ANSWER:wcf|ANSWER:efd_requirement|ANSWER:vat_registration")], vary=[0])

# ---- O. AMBIGUOUS: confirm with numbered choices ---------------------------------------------------------------------------------------------------------
for q in ["Nina biashara ndogo nilipe kodi gani?", "nataka kujua kuhusu malipo", "nilipe nini?", "naomba msaada kuhusu wafanyakazi wangu"]:
    add("O_ambiguous", "design", [T(q, "CONFIRM|CLARIFY|NOT_UNDERSTOOD")])


def build(per_seed=DEFAULT_PER_SEED):
    """CORE + deterministic variants of the turns each seed lists in `vary`. Returns the list of conversations."""
    out = []
    for i, c in enumerate(CORE):
        out.append({"id": f"core_{i:03d}", "cls": c["cls"], "source": c["source"], "generated": False, "turns": c["turns"]})
    n = 0
    for i, c in enumerate(CORE):
        for ti in c["vary"]:
            base = c["turns"][ti]["u"]
            for op_text, detail in variants.variants_of(base, SEED, per_seed):
                turns = [dict(t) for t in c["turns"]]
                turns[ti] = {**turns[ti], "u": op_text}
                n += 1
                out.append({"id": f"gen_{i:03d}_{ti}_{n:04d}", "cls": c["cls"], "source": c["source"] + " | variant of " + f"core_{i:03d}", "generated": True, "variation": detail, "turns": turns})
    return out


def unique(suite):
    """no two conversations with identical user text"""
    seen, uniq = set(), []
    for c in suite:
        key = tuple(t["u"] for t in c["turns"])
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    return uniq


def render(uniq):
    """The exact text of the suite file (LF line endings, one JSON object per line). PURE: the same CORE, SEED and per_seed always give the same bytes."""
    return "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in uniq)


def main(argv):
    """python build_suite.py [--check] [--repin --reason "..."] [per_seed]
    Default: build with DEFAULT_PER_SEED and WRITE only if the result equals the pinned suite (a no-op by construction). A different result is REFUSED (exit 2) unless --repin is given with a reason.
    --check: build in memory and compare with the pin AND the file on disk; writes nothing (exit 1 on any difference)."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = list(argv)
    check, repin = "--check" in args, "--repin" in args
    reason = args[args.index("--reason") + 1] if "--reason" in args and args.index("--reason") + 1 < len(args) else ""
    nums = [a for a in args if a.isdigit()]
    per = int(nums[0]) if nums else DEFAULT_PER_SEED
    uniq = unique(build(per))
    text = render(uniq)
    got = suite_pin.sha256_text(text)
    pin = suite_pin.read_pin() if os.path.exists(suite_pin.PIN) else None
    by = {}
    for c in uniq:
        by[c["cls"]] = by.get(c["cls"], 0) + 1
    print(f"{len(uniq)} conversations ({sum(1 for c in uniq if not c['generated'])} authored, {sum(1 for c in uniq if c['generated'])} generated), {sum(len(c['turns']) for c in uniq)} turns; per_seed={per}; sha256 {got[:16]}...")
    for k in sorted(by):
        print(f"  {k:<24}{by[k]:>4}")
    if check:
        ok = pin is not None and got == pin["sha256_lf"] and os.path.exists(OUT) and suite_pin.sha256_lf(OUT) == got
        print("CHECK:", "build == pin == file on disk" if ok else "MISMATCH (build, pin and file on disk are not all the same suite)")
        return 0 if ok else 1
    if pin is not None and got != pin["sha256_lf"] and not repin:
        print(f"REFUSED: this build (sha256 {got[:16]}..., per_seed={per}) is not the pinned suite ({pin['sha256_lf'][:16]}..., per_seed={pin.get('per_seed')}). "
              "Nothing written. To change the suite on purpose (ADD conversations) use --repin --reason \"...\" and record it.")
        return 2
    if repin:
        if not reason.strip():
            print("REFUSED: --repin needs --reason \"...\" (the pin history says why the suite changed).")
            return 2
        history = list((pin or {}).get("history", [])) + [{"sha256_lf": got, "rows": len(uniq), "per_seed": per, "reason": reason.strip()}]
        with io.open(suite_pin.PIN, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"suite": os.path.basename(OUT), "sha256_lf": got, "rows": len(uniq), "turns": sum(len(c["turns"]) for c in uniq), "seed": SEED, "per_seed": per,
                       "generated_by": "eval/conversation/build_suite.py", "history": history}, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("PIN WRITTEN:", suite_pin.PIN)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
