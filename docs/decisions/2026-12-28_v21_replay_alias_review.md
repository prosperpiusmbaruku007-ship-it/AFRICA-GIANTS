# REVIEW: draft alias wordings of the replay arms VA and SA (2026-12-28)

**For the advisor. Verdict cells are empty. The founder runs the replay only after they are filled.** Source: `alias_candidates` in `eval/controls/v21_phase1/replay_inputs_v21.json`, drafted by Claude Code before any run.

**What they are.** An alias line is added to the text that is EMBEDDED for a fact, so a question in other words finds it. It is never shown to a user or to the model. Arms V and S use none. VA and SA add a fact's three wordings only if V (or S) misses a target row of that fact.
**What a verdict means.** KEEP, CHANGE (write the wording) or DROP. Judge two things: would a trader say it, and does the fact ANSWER it. A wording that the fact does not answer would pull the wrong fact.
**Read the result with this in mind.** The wordings were written after reading the target gate rows, so a VA or SA pass on bar (a) shows the row was reached, not that new phrasings would be.
**After the verdicts:** any CHANGE or DROP edits the inputs file, and the replay cell is pinned to a new commit before the run. KEEP everywhere leaves the pinned commit as it is.

36 wordings, 12 facts. `eval_080` has no draft: its fact is the new row `brela_what_is_brela`, whose wordings are already approved.

## `vat_refund_when`
Target row(s): `eval_029`

| # | wording | why | verdict |
|---|---|---|---|
| 1 | input VAT kubwa kuliko output VAT | The fact opens with "kurejeshewa"; askers say input is larger than output |  |
| 2 | VAT ya manunuzi (pembejeo) ni nyingi kuliko ya mauzo (matokeo) | the same in full Swahili (pembejeo / matokeo) |  |
| 3 | VAT ya ziada inarudishwa au inabebwa mbele | names the answer's two outcomes: refund or carry forward |  |

## `efd_approved_supplier_verification`
Target row(s): `eval_065`

| # | wording | why | verdict |
|---|---|---|---|
| 4 | napata wapi mashine ya EFD | the fact speaks of verifying a supplier; askers ask where to get the machine |  |
| 5 | kununua EFD kwa duka jipya | the new-shop owner's form of the same ask |  |
| 6 | EFD machine inauzwa na nani | the mixed English/Swahili form |  |

## `tin_apply_duty_scope`
Target row(s): `eval_076`

| # | wording | why | verdict |
|---|---|---|---|
| 7 | nimesajili BRELA, nahitaji TIN pia | the asker has BRELA registration and asks if TIN is also needed; the fact never names BRELA |  |
| 8 | kampuni imesajiliwa lakini haina TIN | the company form of the same ask |  |
| 9 | TIN ni lazima hata kama nina cheti cha BRELA | the certificate-holder form |  |

## `nssf_penalty`
Target row(s): `eval_108`

| # | wording | why | verdict |
|---|---|---|---|
| 10 | riba ya NSSF kwa kuchelewa | the fact says "adhabu"; askers say "riba" |  |
| 11 | michango ya NSSF imechelewa, natozwa ngapi | the "how much am I charged" form |  |
| 12 | NSSF late payment interest | the English form used by bookkeepers |  |

## `gn487a_visa_revocation`
Target row(s): `eval_154`, `eval_164`, `eval_166`

| # | wording | why | verdict |
|---|---|---|---|
| 13 | kibali cha mgeni kinafutwa lini | the asker says "kibali kinafutwa"; the fact starts from conviction |  |
| 14 | residence permit ya mgeni kufutwa kwa biashara iliyozuiwa | the English "residence permit" form |  |
| 15 | mgeni akivunja GN 487A anapoteza visa | the "loses the visa" form |  |

## `gn487a_license_lending_is_facilitation`
Target row(s): `eval_145`
**Drafter's doubt:** The fact is about lending a LICENCE. All three wordings are about registering a business in a citizen's name, which is close but not the same act. `gn487a_penalty_citizen_facilitator` (or `gn487a_msaidizi_definition`) may be the truer target for them.

| # | wording | why | verdict |
|---|---|---|---|
| 16 | Mtanzania kusajili biashara kwa niaba ya mgeni | the fact speaks of lending a licence; askers speak of registering for a foreigner |  |
| 17 | mgeni kutumia jina la raia kufungua biashara | using a citizen's name |  |
| 18 | biashara ya mgeni kwa jina la rafiki raia | the "friend" form |  |

## `tra_vat_registration_online`
Target row(s): `eval_224`

| # | wording | why | verdict |
|---|---|---|---|
| 19 | nimevuka kizingiti cha VAT nianzie wapi | the fact names the portal; the asker says the threshold is passed, where do I start |  |
| 20 | hatua za kusajili VAT | "steps to register" |  |
| 21 | mauzo yamepita kiwango cha VAT, nifanye nini kwanza | the "what first" form |  |

## `vat_registration_threshold_six_months`
Target row(s): `eval_003`

| # | wording | why | verdict |
|---|---|---|---|
| 22 | kizingiti cha VAT cha nusu mwaka | "half-year" for six months |  |
| 23 | mauzo ya miezi sita VAT ni kiasi gani | sales over six months, how much |  |
| 24 | VAT miezi 6 milioni ngapi | the short "miezi 6, milioni ngapi" form |  |

## `gn487a_prohibited_activity_2`
Target row(s): `eval_151`

| # | wording | why | verdict |
|---|---|---|---|
| 25 | mgeni kuwa wakala wa M-Pesa au Tigo Pesa | names the services people name (M-Pesa, Tigo Pesa) with "wakala" |  |
| 26 | asiye raia kufungua kibanda cha mobile money | the kiosk form, "asiye raia" |  |
| 27 | foreigner mobile money agent Tanzania | the English form |  |

## `gn487a_penalty_noncitizen`
Target row(s): `eval_164`, `eval_166`
**Drafter's doubt:** The third wording asks if the business may continue after the fine. The fact gives the penalty and the revoked permit; it does not say "you may not continue" in words.

| # | wording | why | verdict |
|---|---|---|---|
| 28 | mgeni mwenye duka lililozuiwa anaadhibiwaje | the shop-owner form of "what is the penalty" |  |
| 29 | faini na kibali kwa mgeni aliyevunja GN 487A | fine and permit in one question |  |
| 30 | mgeni akishalipa faini ya GN 487A anaruhusiwa kuendelea | after paying the fine, may the business go on |  |

## `efd_customer_must_demand_receipt`
Target row(s): `eval_058`
**Drafter's doubt:** Askers say "haki" (right); the fact states a duty ("wajibu") with a fine. Bringing the right-question to it is correct only because the fact says "Ndiyo" and what to do when refused.

| # | wording | why | verdict |
|---|---|---|---|
| 31 | mteja ana haki ya kupewa risiti | the fact speaks of a duty; askers ask about a right |  |
| 32 | mnunuzi anaweza kudai risiti ya EFD dukani | "can a buyer demand it" |  |
| 33 | duka limekataa kunipa risiti | the refused-receipt form |  |

## `efd_device_failure_steps`
Target row(s): `eval_057`

| # | wording | why | verdict |
|---|---|---|---|
| 34 | naweza kuendelea kuuza EFD ikiwa mbovu | may I go on selling while it is broken |  |
| 35 | EFD imekufa, niuze bila mashine | "selling without the machine" |  |
| 36 | kuomba ruhusa TRA EFD ikiharibika | asking TRA for permission |  |
