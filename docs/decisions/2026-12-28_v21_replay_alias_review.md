# REVIEW: draft alias wordings of the replay arms VA and SA (2026-12-28)

**VERDICTS: the founder's, with the advisor, 2026-12-28. Recorded before any run.** 30 KEEP, 1 DROP (#8), 2 CHANGE (#7, #9), 3 RETARGET (#16-18). 35 wordings remain, for 12 facts. Source: `alias_candidates` in `eval/controls/v21_phase1/replay_inputs_v21.json`.

**Reasons given**
- **#8 dropped:** for a COMPANY, the index fact `tra_company_return_filer` says the BRELA registration number IS the company's TIN. The wording would pull `tin_apply_duty_scope` for a case it does not govern.
- **#7, #9 changed** to business-name holders, where a separate TIN applies.
- **#16-18 retargeted, wordings unchanged:** `gn487a_msaidizi_definition` names lending one's NAME. The expected facts of `eval_145` become {`gn487a_msaidizi_definition`, `gn487a_license_lending_is_facilitation`}, either counts. This corrects the target map BEFORE any run. No bar changes; the target is narrower than before (the citizen-penalty row no longer counts).
- **#30 kept:** the gate answer of `eval_166` itself reasons from the visa revocation this fact states. **#36 kept:** the fact answers the permission question by its rule (notify, then manual receipts).

**FINDING, for the gate re-judge before stage 2 (the gate is NOT changed):** the gate answer of `eval_076` ("BRELA certificate and TIN are separate; get both") conflicts with the index fact `tra_company_return_filer` for companies.

**STAGE-2 DISCLOSURE (report only, no bar changes).** These wordings were written after reading the target gate rows. The stage-2 report therefore lists all 18 targeted rows (16 not retrieved, 2 not selected; 13 of them are alias targets) and gives their results beside the pre-registered numbers: `docs/stage2_v21_report_template.md`, `scripts/qwen17/v21_targeted_rows.py`.
**The wordings never enter training data**, the dropped and replaced ones included: `assert_no_alias_wordings`, run by a test over every committed v21 dataset file; the v21 build must call it too. One of them, #31 "mteja ana haki ya kupewa risiti", already occurs inside a longer sentence in the old `datasets/tier1a` corpus (not a Qwen set); nothing was changed there.

The original text of the sheet follows; "Drafter's doubt" lines are answered by the reasons above.

**What they are.** An alias line is added to the text that is EMBEDDED for a fact, so a question in other words finds it. It is never shown to a user or to the model. Arms V and S use none. VA and SA add a fact's three wordings only if V (or S) misses a target row of that fact.
**What a verdict means.** KEEP, CHANGE (write the wording) or DROP. Judge two things: would a trader say it, and does the fact ANSWER it. A wording that the fact does not answer would pull the wrong fact.
**Read the result with this in mind.** The wordings were written after reading the target gate rows, so a VA or SA pass on bar (a) shows the row was reached, not that new phrasings would be.
**After the verdicts:** any CHANGE or DROP edits the inputs file, and the replay cell is pinned to a new commit before the run. KEEP everywhere leaves the pinned commit as it is.

36 wordings, 12 facts. `eval_080` has no draft: its fact is the new row `brela_what_is_brela`, whose wordings are already approved.

## `vat_refund_when`
Target row(s): `eval_029`

| # | wording | why | verdict |
|---|---|---|---|
| 1 | input VAT kubwa kuliko output VAT | The fact opens with "kurejeshewa"; askers say input is larger than output | KEEP |
| 2 | VAT ya manunuzi (pembejeo) ni nyingi kuliko ya mauzo (matokeo) | the same in full Swahili (pembejeo / matokeo) | KEEP |
| 3 | VAT ya ziada inarudishwa au inabebwa mbele | names the answer's two outcomes: refund or carry forward | KEEP |

## `efd_approved_supplier_verification`
Target row(s): `eval_065`

| # | wording | why | verdict |
|---|---|---|---|
| 4 | napata wapi mashine ya EFD | the fact speaks of verifying a supplier; askers ask where to get the machine | KEEP |
| 5 | kununua EFD kwa duka jipya | the new-shop owner's form of the same ask | KEEP |
| 6 | EFD machine inauzwa na nani | the mixed English/Swahili form | KEEP |

## `tin_apply_duty_scope`
Target row(s): `eval_076`

| # | wording | why | verdict |
|---|---|---|---|
| 7 | nimesajili BRELA, nahitaji TIN pia | the asker has BRELA registration and asks if TIN is also needed; the fact never names BRELA | CHANGE to "nimesajili jina la biashara BRELA, nahitaji TIN pia" |
| 8 | kampuni imesajiliwa lakini haina TIN | the company form of the same ask | DROP |
| 9 | TIN ni lazima hata kama nina cheti cha BRELA | the certificate-holder form | CHANGE to "TIN ni lazima hata kama nina cheti cha jina la biashara BRELA" |

## `nssf_penalty`
Target row(s): `eval_108`

| # | wording | why | verdict |
|---|---|---|---|
| 10 | riba ya NSSF kwa kuchelewa | the fact says "adhabu"; askers say "riba" | KEEP |
| 11 | michango ya NSSF imechelewa, natozwa ngapi | the "how much am I charged" form | KEEP |
| 12 | NSSF late payment interest | the English form used by bookkeepers | KEEP |

## `gn487a_visa_revocation`
Target row(s): `eval_154`, `eval_164`, `eval_166`

| # | wording | why | verdict |
|---|---|---|---|
| 13 | kibali cha mgeni kinafutwa lini | the asker says "kibali kinafutwa"; the fact starts from conviction | KEEP |
| 14 | residence permit ya mgeni kufutwa kwa biashara iliyozuiwa | the English "residence permit" form | KEEP |
| 15 | mgeni akivunja GN 487A anapoteza visa | the "loses the visa" form | KEEP |

## `gn487a_license_lending_is_facilitation`
Target row(s): `eval_145`
**Drafter's doubt:** The fact is about lending a LICENCE. All three wordings are about registering a business in a citizen's name, which is close but not the same act. `gn487a_penalty_citizen_facilitator` (or `gn487a_msaidizi_definition`) may be the truer target for them.

| # | wording | why | verdict |
|---|---|---|---|
| 16 | Mtanzania kusajili biashara kwa niaba ya mgeni | the fact speaks of lending a licence; askers speak of registering for a foreigner | RETARGET to `gn487a_msaidizi_definition` |
| 17 | mgeni kutumia jina la raia kufungua biashara | using a citizen's name | RETARGET to `gn487a_msaidizi_definition` |
| 18 | biashara ya mgeni kwa jina la rafiki raia | the "friend" form | RETARGET to `gn487a_msaidizi_definition` |

## `tra_vat_registration_online`
Target row(s): `eval_224`

| # | wording | why | verdict |
|---|---|---|---|
| 19 | nimevuka kizingiti cha VAT nianzie wapi | the fact names the portal; the asker says the threshold is passed, where do I start | KEEP |
| 20 | hatua za kusajili VAT | "steps to register" | KEEP |
| 21 | mauzo yamepita kiwango cha VAT, nifanye nini kwanza | the "what first" form | KEEP |

## `vat_registration_threshold_six_months`
Target row(s): `eval_003`

| # | wording | why | verdict |
|---|---|---|---|
| 22 | kizingiti cha VAT cha nusu mwaka | "half-year" for six months | KEEP |
| 23 | mauzo ya miezi sita VAT ni kiasi gani | sales over six months, how much | KEEP |
| 24 | VAT miezi 6 milioni ngapi | the short "miezi 6, milioni ngapi" form | KEEP |

## `gn487a_prohibited_activity_2`
Target row(s): `eval_151`

| # | wording | why | verdict |
|---|---|---|---|
| 25 | mgeni kuwa wakala wa M-Pesa au Tigo Pesa | names the services people name (M-Pesa, Tigo Pesa) with "wakala" | KEEP |
| 26 | asiye raia kufungua kibanda cha mobile money | the kiosk form, "asiye raia" | KEEP |
| 27 | foreigner mobile money agent Tanzania | the English form | KEEP |

## `gn487a_penalty_noncitizen`
Target row(s): `eval_164`, `eval_166`
**Drafter's doubt:** The third wording asks if the business may continue after the fine. The fact gives the penalty and the revoked permit; it does not say "you may not continue" in words.

| # | wording | why | verdict |
|---|---|---|---|
| 28 | mgeni mwenye duka lililozuiwa anaadhibiwaje | the shop-owner form of "what is the penalty" | KEEP |
| 29 | faini na kibali kwa mgeni aliyevunja GN 487A | fine and permit in one question | KEEP |
| 30 | mgeni akishalipa faini ya GN 487A anaruhusiwa kuendelea | after paying the fine, may the business go on | KEEP |

## `efd_customer_must_demand_receipt`
Target row(s): `eval_058`
**Drafter's doubt:** Askers say "haki" (right); the fact states a duty ("wajibu") with a fine. Bringing the right-question to it is correct only because the fact says "Ndiyo" and what to do when refused.

| # | wording | why | verdict |
|---|---|---|---|
| 31 | mteja ana haki ya kupewa risiti | the fact speaks of a duty; askers ask about a right | KEEP |
| 32 | mnunuzi anaweza kudai risiti ya EFD dukani | "can a buyer demand it" | KEEP |
| 33 | duka limekataa kunipa risiti | the refused-receipt form | KEEP |

## `efd_device_failure_steps`
Target row(s): `eval_057`

| # | wording | why | verdict |
|---|---|---|---|
| 34 | naweza kuendelea kuuza EFD ikiwa mbovu | may I go on selling while it is broken | KEEP |
| 35 | EFD imekufa, niuze bila mashine | "selling without the machine" | KEEP |
| 36 | kuomba ruhusa TRA EFD ikiharibika | asking TRA for permission | KEEP |
