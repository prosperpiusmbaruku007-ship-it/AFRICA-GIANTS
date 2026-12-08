# Queued for the FIRST post-training data update (do NOT apply before the v17 adapter exists)

Applying any item below changes the dataset hash and VOIDS the founder-approved sample, the audit report and the R50 clearance: training would have to be gated again. So they wait until training has finished.

1. **Early-retirement wording (founder, approved 2026-12-08, apply AFTER training).** Statement `nssf_retirement_age`, second sentence.
   - Current: "Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 kufikia umri huo na aliyechangia angalau miezi 180."
   - Approved text: **"Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 au chini kufikia umri wa kustaafu wa miaka 60 na aliyechangia angalau miezi 180."**
   - Steps when applied: edit `scripts/qwen17/answer_statements.py` (`nssf_retirement_age`), re-record its approval pin (the founder's approval of THIS text is on record here and in PROGRESS 2026-12-08), update the locked fact / served index row if it carries the same sentence (R15: regen), rebuild, audit, redraw the sample.
2. **S1 lines approved by the founder 2026-12-08 (already in the dataset, nothing to do):** AN05 "Sina taarifa kuhusu kifungu cha sheria." and the AN10 "kipindi cha nyuma" parts (docs/multipart_adjudication.json).
