# v21: the founder's decisions before any v21 run (founder with the advisor, 2026-12-29)

Recorded before any v21 adapter exists. Sealed-set sizes are in `2026-12-29_v21_sealed_set_size.md`.

## A. The DEV set, and how it is scored
- **Frozen:** `eval/dev_v21_full/FROZEN.json`, sha256 `0840d76f2a70c5ecab3486a9d8b79423136aa66821d53dcc81bd0ce127cfd323`. The hash is written into `v21_dev_run.py`; `full` and `score` refuse any other.
- **The judge's reference** now lists what is REQUIRED (`expected_lead`, `expected_answer`, `expected_values`, each judged by meaning) and, on 14 items, what is OPTIONAL (its absence is never an error). For `w008r1`, `c005` and `c020` it also gives the founder's equal wording ("ni kazi yao"; "hulipi chochote").
- **Plants:** one right and one wrong reply to each of the 18 listed items (`eval/controls/v21_dev_judge_controls.json`). The tests grade them with a stand-in that reads only what the reference requires. In the `full` run the real judge grades all 36, and the result is **reported, never a bar**. The smoke run grades 6 invented ones.
- On PARTIAL items a required phrase given in other words goes to a person, as before.

## B. Gate answer keys
**Superseded in part the same day: `2026-12-29_v21_gate_keys_settled.md` (40 fixed, 1 open).**

**Rule:** a key changes only where a primary-source line is quoted, from a file whose edition and hash match the manifest. Agreement with our index is not enough.
- **31 fixed, 54 quoted lines**, each found in its source by `check_quotes_v21.py`. The loader and the audit refuse a fix without a quote.
- **10 open:** `eval_057`, `eval_062`, `eval_079`, `eval_176`, `eval_183`, `eval_187`, `eval_188`, `eval_189`, `eval_190`, `eval_217`. The live re-judge refuses until they are settled.
- **OSHA (seven of the ten):** the Occupational Safety and Health Act is **not** in the source documents, so nothing can be quoted on closure, prohibition notices or safety representatives.
- **EFD failure (057, 062):** the Regulations let a user "be allowed" manual receipts after reporting; they do not say whether permission must come first.
- **Partnership (079):** no Business Names Act in the source documents.
- **NSSF, self-employed (095, 098):** the Act covers them and says neither voluntary nor compulsory. **A correction:** I had written that the 20% was right for them. The Act's rates are headed "CONTRIBUTIONS FOR EMPLOYEES"; it gives no rate for the self-employed, and the key now says so.
- **GN 487A (164, 167, 231, 332, 380):** fine **or** prison, **and** revocation of visa and residence permit; for a citizen who helps, TZS 5,000,000 **or** up to 3 months.

## C. The "wrong value" excuse
**Approved for the DEV check and for stage-2 N4.** A flagged figure is excused **only** when a fact shown in that prompt states the same figure under the same pattern. One unexcused figure keeps the reply flagged, and a second figure can no longer hide behind an excused one (the old check stopped at the first).
- **N4 decides on the count after the excuse** and prints the raw count, as signed, beside it. The sealed run now stores the facts each prompt showed.
- **The 11 frozen facts that match another fact's pattern:** `paye_p9_deadline`, `p45_not_tanzanian`, `permit_class_d_does_not_exist`, `OSHA_penalties`, `OSHA_safety_officer_threshold`, `BRELA_COSOTA_split`, `gn487a_vs_gn605a_disambiguation`, `fund_payment_deadline_after_retirement_notification`, `nssf_funeral_grant`, `nssf_maternity_claim_and_instalments`, `company_name_reservation_period`.
- **A limit:** three of these patterns hold no figure ("class d", "awamu mbili", BRELA with copyright). There the same words count as the same statement, so every excused reply is listed for a person to read.
