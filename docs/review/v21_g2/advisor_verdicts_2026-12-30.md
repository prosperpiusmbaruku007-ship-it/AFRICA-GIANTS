# Advisor verdicts, v21 G2: batches 03-08, 15-22 (535 rows)
Candidate train file 0c116ef85861; sheets at v21-t3 3b4b6031. The advisor read every row. Batches 03-08 still need the founder's signature.

SUMMARY: 527 ok, 7 BAD, 1 CHECK (1.3%).
BAD:   v21_abc8703e8c09 (b03#7), v21_61bf3576bb20 (b04#16), v21_7cc71b6d1bfb (b04#17), v21_99cc9616ab6f (b15#26),
       v21_38bc0e93d575 (b16#8), v21_5f8f6410a1a7 (b17#16), v21_609f969d9993 (b19#16)
CHECK: v21_c26c5368ed69 (b15#21)
For each BAD id, also look for SIBLINGS (same shown fact and same ask pattern) and give them the same fix.

## batch_03 (same topic)
ok: 1,2,3,4,5,6,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40
BAD 7 v21_abc8703e8c09: the shown fact IS the answer to "how much are market dues" (no national rate; set per council; ask the market manager). Abstaining teaches the model to ignore a fact that answers. Make it an ANSWER from that fact, or show a non-answering fact.
ok 20 v21_ebbcbfccbc07, 22 v21_f6159c186599 (foreign-company branch, late annual return): resolved by batch_15 row 33, whose fact gives foreign companies their own penalty (TZS 70,000 a month, against TZS 2,500 for local companies). So the local-company fact shown here does not answer, and abstaining is right.
## batch_04 (same topic)
ok: 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40
BAD 16 v21_61bf3576bb20 (partial): the fact gives the law's timing rule for retrenchment notice ("as early as possible"; no fixed number of days in the fact). Make it a PARTIAL row (state the rule, name the missing fixed day-count) or show a non-answering fact.
BAD 17 v21_7cc71b6d1bfb (partial): the fact says who may represent you at the CMA and that the appointment is made in writing; only the form's wording is missing. Make it PARTIAL.
note (no change): the <6-months-service rows (3,7,9,10,11) and the uniformed-service rows (2,5,6,8,14) are right to abstain: the shown fact states no exclusion, so answering from it would mislead.
## batch_05 (same topic)
ok: all 40
## batch_06 (same topic)
ok: all 40
note (no change): 20 v21_0d22550d7b16 is borderline: the bands fact says it is "for a resident", which partly answers "do we use the bands for a non-resident?". Abstain kept, because the rate the person needs is not shown.
## batch_07 (same topic)
ok: all 40
## batch_08 (same topic)
ok: all 40
## batch_15 (topic vs reply)
ok: 1-25, 27-37 except 21
BAD 26 v21_99cc9616ab6f: the person asks for the amount ("sh ngapi" on a 12M plot); the reply only restates the stamp-duty rule and gives no figure. Compute it with a PC8 equation from the shown fact (0.5% x 100,000 = 500; 1% x 11,900,000 = 119,000; 500 + 119,000 = 119,500), or reword the question so it asks for the rule.
CHECK 21 v21_c26c5368ed69 (VAT on a "boat engine"): confirm in the VAT exemption schedule that marine/outboard engines (fishing) are NOT exempt. If they are, use standard-rated goods instead, the same fix as the VAT exempt-goods scan.
pattern (no row change, note for v22): several replies restate the rule without applying it to the person's case (row 7: a 60M factory, but the reply never says "small"; row 14: never says "this month"; row 36: never says "you are not charged"). Acceptable for v21; for v22, a reply should state the conclusion first.
## batch_16 (topic vs reply)
ok: 1-7, 9-36
BAD 8 v21_38bc0e93d575: the reply states that service levy applies to "anyone with a business licence" above TZS 4,000,000, but drops the shown fact's own caveat: for individual (non-corporate) traders the law conflicts, so ask the council in writing. Keep the caveat in the reply.
pattern examples (no change): row 5 (the 140M cooperative is above the 100M limit, never said), row 22, row 32 (a 70M factory, never says "small").
## batch_17 (topic vs reply)
ok: 1-15, 17-36
BAD 16 v21_5f8f6410a1a7: the reply adds "au chini ya usimamizi wake" (or under their supervision), which the shown fact does not say. That is ungrounded text. Make the reply state only what the fact says (and keep the fact's "uliza TRA" caveat if it is used).
## batch_18 (topic vs reply)
ok: all 36
note: row 24 v21_9c35a209f770 shows the right way to do batch_15 row 26 (stamp duty on 12M = TZS 119,500 with the full equation).
## batch_19 (carried)
ok: 1-15, 17-38
BAD 16 v21_609f969d9993 (YES_NO): asked "does EFD have an annual sales threshold?", the reply says "Hapana" and then states one (TZS 11,000,000 for a seller not registered for VAT). The answer contradicts itself and the fact. The right answer is "Ndiyo": TZS 11,000,000 for a seller not registered for VAT, and no threshold for a VAT-registered seller. The writer seems to have confused it with the per-sale minimum (fact 2). Fix the label and the reply.
## batch_20 (carried)
ok: all 38 (slot values checked on the 8 follow-up/compute rows)
## batch_21 (carried)
ok: all 37
note (no change): 13 v21_e15d0c4f4c52 reads "sina wafanyakzi 34" (literally "I do not have 34 workers"); the frame takes 34 as the count, which fits a typo of "nina". Acceptable.
## batch_22 (carried)
ok: all 37 (safety classes checked: 21 positives and 5 hard negatives, all right)


---
# UPDATE 2026-12-30 (after the fix round at v21-t3 d2dcce1a, train d0a59ef2ce99)

STILL TO FIX in the next round (6 of the 7 BAD above, plus 1 new):
- v21_abc8703e8c09 (b03#7), v21_61bf3576bb20 (b04#16), v21_7cc71b6d1bfb (b04#17), v21_99cc9616ab6f (b15#26),
  v21_5f8f6410a1a7 (b17#16), v21_609f969d9993 (b19#16), each with its SIBLINGS.
- ALREADY DONE in the fix round: v21_38bc0e93d575 (b16#8, the service-levy caveat; it is on reread_02, ok). CHECK v21_c26c5368ed69 is settled: outboard engines are exempt, so the goods were changed.

## reread_02 (36 changed rows): ok, all 36
Every penalty reply now states 2.5% or TZS 100,000 / 300,000 (the greater); every service-levy reply keeps the non-corporate caveat; the new VAT goods (photocopy machine, wall clocks, cups, banners) are standard-rated; the arithmetic is right.

## ungrounded_wording_ids (232 listed)
- All 52 in "neither fact nor question" were read: each flagged run is the PC8 equation and the "Hivyo ..." conclusion, or a close paraphrase of the shown fact. ok, except:
  BAD v21_852af1b9c47d: "company ya samaki" with the 60%-of-year-5 loss rule. Elsewhere the set teaches that the rule does not apply to agriculture, health and education companies, and fishing sits next to agriculture. Change the business to one plainly outside those sectors (e.g. a hardware shop). SIBLING SCAN: every row that applies the 60% loss rule or AMT where the question names an agriculture, fishing, livestock, health, education or tea-processing business: change the business, or make it the group abstain.
- 22 of the other 180 were sampled (12 "question words", 10 "Sina taarifa"): all ok. They are the PC8 conclusions echoing the question's words, and the standard missing-part sentence. Accepted without a full read.


---
# UPDATE 2 (2026-12-30, v21-t3 5dead10f, train aa707b6df8c3)
## reread_03 (16 changed rows): ok, all 16
The fixed abstains now show facts that do not answer; stamp duty works out to TZS 119,500; the "au chini ya usimamizi wake" wording is gone from all 9 health-VAT siblings; the EFD YES_NO row is now "Ndiyo"; the loss-rule row is now a hardware company.
## Sector scan leftover: v21_6fa96920e6cf (charcoal company): ok
Charcoal is not one of the excluded sectors (agriculture, health, education), so the 60% rule applies.
## valid.jsonl q18_11156..q18_11160 ("au chini ya usimamizi wake"): leave as they are
v20's valid file is pinned and only feeds eval_loss; it is not trained on. Record it as a v22 note.
## Advisor finding for the founder's R50 (advice only; the R50 verdicts are the founder's own)
v21_ce8bbce0ca46 (r50_03 row 16) and 7 CV04 siblings (v21_201aa7377ff7, v21_dcc2238c8f57, v21_54f353a7bd45, v21_e025fffff839, v21_74920c52ac6b, v21_3cab14509c67, v21_1eda60517b33): the message asks about VAT REGISTRATION ("usajili wa VAT"), but the frame inherits the previous ask (rate, who pays, penalty). Template artifact: CV04 treats "usajili wa VAT" as a topic name. Suggested fix: reword each message to name the topic only, or relabel it as a registration question.


---
# UPDATE 3 (2026-12-30, v21-t3 aaf340b0, train 13f59a2223d4)
## reread_04 (13 changed rows): ok, all 13
Every "mwezi jana" is now "mwezi uliopita", with the replies unchanged and right. The 8 CV04 rows now name only the topic ("na kwa VAT je?", "VAT nayo je?") and inherit the previous ask correctly.
## The 8 "pensheni ya NSSF" CV rows: LEAVE them
Tanzanian users commonly say "pensheni" for NSSF contributions ("makato ya pensheni"), so inheriting rate / deadline / penalty / who pays matches real usage, and the advisor already accepted such rows in batches 20 and 21. The 3 "usajili wa VAT" deadline rows and the 1 "maelezo zaidi" row are fine too. No rebuild.
## The B5 code change (a listed reworded row may sit near its own old question, that one question only): accepted
