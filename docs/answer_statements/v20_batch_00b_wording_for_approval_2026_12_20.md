# v20 batch 00b: FINAL WORDING for founder approval (clean fact session, 2026-12-20)

**FOUNDER DECISIONS 2026-12-20: row 95 APPROVED WITHOUT the closure sentence ("Kwa kosa hili Kamishna Mkuu pia anaweza kuweka alama, kufunga au kuziba..." dropped); row 165 APPROVED; row 163 APPROVED as proposed; row 164 APPROVED with "(kwa mwajiri mwenye wafanyakazi 10 au zaidi)" after "Mfano wa hesabu ya SDL"; row 81 removal CONFIRMED (dry run re-derives shifted pins). The wording below is as proposed; edits are listed in docs/regen_pending.md.**

**NOTHING BELOW IS APPLIED.** It is wording for your approve / edit / reject. Once approved it goes into `CONCISE_BILINGUAL_FACTS` (`scripts/precompute_rag_embeddings.py`) and ships only in the one batched regen (R48), after the committed dry run re-checks every anchor. Format follows the approved v19 batches (Swahili, ask-aligned lead, no section number of a consolidated Act, R44).

## 1. Row 95 `efd_tra_closure_authority` (item 1, approved in substance; wording for you)

**Proposed served text:**

> Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi alama 200 (TZS 4,000,000); au kifungo kisichozidi miaka 3, au vyote viwili (Sheria ya Usimamizi wa Kodi, kama ilivyorekebishwa na Sheria ya Fedha 2024). Kwa kosa hili Kamishna Mkuu pia anaweza kuweka alama, kufunga au kuziba jengo au mahali pa biashara.

Removed as you decided: "onyo la maandishi", "kusimamisha kifaa au leseni ya EFD", "mara kwa mara". No section number appears (R44). **Held back by me for your call:** I did NOT put "kwa kipindi kisichozidi miezi 3" on the closure sentence. Finance Act 2025 s.112 says the restraint period is "not exceeding three months within which he may raise a jeopardy or adjusted assessment"; that limits the restraint in order to raise an assessment, and I did not want to turn it into a flat "closure lasts at most 3 months". Say if you want it.

**The quotes behind every limb** (editions asserted: TAA Cap.438 R.E.2023 sha `bfb628da`; Finance Act 2024 No. 6; Finance Act 2025 No. 11):
- Offence and penalty, TAA R.E.2023 s.97(1): "A person who- ... (b) fails to issue fiscal receipt at the time of supply of goods, rendering service or receiving payment for goods or service; ... commits an offence and on conviction shall be liable to a fine of twenty percent of the value of goods sold or service rendered or 100 currency points, whichever is greater or to imprisonment for a term not exceeding three years or to both." (R.E.2023 marginal note `[s. 86]`: the offence was s.86 before the 2023 renumbering.)
- The cap, **Finance Act 2024 s.96**: "The principal Act is amended in section 86(1) by deleting the closing phrase and substituting for it the following: 'commits an offence and shall, on conviction, be liable to- (i) a fine of twenty percent of the value of goods sold or service rendered or 100 currency points, whichever is greater: **Provided that, the fine shall not be more than 200 currency points**; or (ii) imprisonment for a term not exceeding three years, or to both.'" (Part XXVI, TAA.)
- The currency point, **Finance Act 2024 s.97**: "amended in the Second Schedule by deleting figure '15,000' and substituting for it figure '20,000'." So 100 points = TZS 2,000,000 and 200 points = TZS 4,000,000. Finance Act 2025 (TAA Part XXIX) and Finance Act 2026 (TAA Part XXI): I listed every section each Part amends (2025: ss.11, 23, 42, 54, 62, 63, 75(6), 90; 2026: ss.8A, 22, 54, 62(11), 67, 73(4), 90(2)(c), 94A, 95(1) and the First Schedule). None amends s.44, s.75(1)-(2), s.89, s.97 or the currency point; Finance Act 2025 s.112 changes only s.75(6). I read the amended-section list, not every word of the two Parts.
- Closure, TAA R.E.2023 s.75(1)(c): "mark, lock up or seal any building, room, place, receptacles or item of plant in any factory, exercisable goods, or materials in a factory"; s.75(2)(e): the powers are exercised if the Commissioner General is satisfied that "section 44(1) or a provision of any tax law has been breached". **Reading note, so you can overrule it:** the wording of (c) reads "in any factory"; I read "any building, room, place" as the object and the trailing words as a separate limb, which is how the section was cited before (R.E.2019 s.64(1)(c)). If you read it as limited to factories, the closure sentence should go.
- **One reading you should confirm:** R.E.2023 s.97(1) has no "not more than 200 currency points" proviso; Finance Act 2024 added it, and the R.E.2023 print was compiled before that Act. I treated the Finance Act as governing (CLAUDE.md Section 4). A later consolidation I have not seen may show it.

## 2. Row 165 `nssf_calculation_example` (item 2, approved; wording for you)

**Proposed:**

> Mfano wa hesabu ya NSSF: kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Kwa kila mfanyakazi, NSSF ni asilimia 20 ya mshahara wake = TZS 120,000, yaani asilimia 10 ya mwajiri (TZS 60,000) na asilimia 10 ya mfanyakazi (TZS 60,000); zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.

Anchors kept verbatim: `1,440,000` (two critical queries) and `SI TZS 120,000` (the contrast gate). The old wording "kila mfanyakazi analipa ... asilimia 20 ya mshahara wake" is gone. Sources: NSSF Act Cap.50 R.E.2023 contribution split is the same locked fact `nssf_employer_rate` (employer 10% / employee 10%); not re-read this session beyond what the locked fact records.

## 3. Rows 163 and 164 (item 5; "Mfano: ..." showing the method, no finality wording)

**Row 163 `paye_bands_with_examples`.** Today: "PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada." Proposed:

> Mfano wa hesabu ya PAYE: PAYE kwa mshahara wa TZS 800,000 kwa mwezi (mkazi). Mshahara huu uko kwenye ngazi ya TZS 760,001 hadi 1,000,000: TZS 68,000 + asilimia 25 ya kinachozidi 760,000 (TZS 40,000) = TZS 68,000 + TZS 10,000 = TZS 78,000.

Anchor kept: `78,000` (critical query "PAYE 800K band"). Arithmetic checked against the locked bands (band 4: TZS 68,000 base, 25% over 760,000). **Note for your call:** the old "kamili ... jibu la mwisho, si mahesabu ya ziada" was written on purpose as a device to stop the model adding its own extra working (it sits in `CONCISE_BILINGUAL_FACTS` with the other two). I removed it as you decided; if replies start adding wrong extra working, that is where to look.

**Row 164 `sdl_calculation_example`.** Today is already labelled "Mfano wa hesabu ya SDL". Proposed (method spelled out, meaning unchanged):

> Mfano wa hesabu ya SDL: mfanyakazi mmoja mwenye mshahara TZS 600,000: SDL = asilimia 3.5 × TZS 600,000 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo: 12 × TZS 21,000 = TZS 252,000 jumla.

Anchor kept: `252,000` (critical query "SDL 12-employee calculation"). Figures identical to today's row.

## 4. Row 81 `brela_partnership_registration`: REMOVAL (item 4)

**No R15 guard depends on it**: it is absent from `kaggle/regenerate_rag_e5.py` (critical queries, ambiguity tables), `scripts/rag_payload_gates.py`, `scripts/precompute_rag_embeddings.py` and `tests/`. So I am NOT stopping. Two consequences you should know before the regen:
1. **Removing a row shifts every later row number by one** (index positions are pinned in several places, per the notes in `precompute_rag_embeddings.py`: row 9, 57, the ladder at 181 ...). The dry run must re-derive the pins; I have NOT changed the index, so nothing has moved.
2. It carries four v19 aliases (`v19_batch_08_aliases_2026_12_16.json`: "kusajili ushirika wa kibiashara", "ubia wa biashara BRELA", "partnership deed ni nini", "kusajili biashara ya watu wawili") and a founder-approved pointer statement of 2026-12-06 (`approvals.json`, number 21). After removal a partnership question gets no BRELA row; the routing cue `ubia / ushirikiano wa kibiashara` still exists in `chike/routing.py` for the tax engine.
The change is recorded in `docs/regen_pending.md`; `locked_facts.json` is NOT edited (the key is dropped at regen).

## 5. Applied now (item 6, approved metadata; no served row changed)
`brela_share_transfer_legal_effect` `fact` text replaced by the corrected statement; `gn487a_penalty_citizen_facilitator` `fact` (non-citizen limb now "fine not less than TZS 10,000,000 OR imprisonment up to six months, AND revocation of visa and resident permit"), `verified_by` (gazette quotes, practitioner names marked eval-family), `verified_as_at` and `primary_source`; `efd_receipt_per_transaction_no_minimum` quote, `primary_source`, `verified_by`, `verified_as_at` re-cited to R.E.2023 s.44; `wcf_rate_0_5_percent_confirmed` `status` and `verified_as_at`. Only those fields; every `wrong_patterns`, note and underscore field is untouched (R27). Four source editions declared in `MANIFEST.json` (check: `MANIFEST OK`, 84 -> 88 declared, 51 -> 47 undeclared).
