# Ruling: "si X?" asks to CONFIRM X (founder, native Swahili speaker, 2026-12-12)

**Trigger.** v18 round-2 sample row q18_01970, "Je, SDL si ya mwajiri?", was answered "Hapana. SDL inalipwa na mwajiri peke yake." The generator read "si" as a negation of the claim and flipped the lead, which contradicts the fact. The AN15 list I authored carried the same wrong reading (lead "Hapana." on that question).

**Ruling.**
1. A "si X?", "si ni X?", "siyo X?" or "sio X?" question asks to CONFIRM X. "Je, SDL si ya mwajiri?" means "SDL is the employer's, right?". Lead "Ndiyo" if the facts say X is true, "Hapana" if X is false: "SDL si inakatwa kwa mfanyakazi?" -> "Hapana, haikatwi kwa mfanyakazi. SDL inalipwa na mwajiri peke yake."
2. A negative-verb question ("Je, SDL haikatwi kwa mfanyakazi?") also asks to confirm that negative statement.
3. Question forms are generated in both plain "si" and explicit "si ni" in about equal numbers, plus "siyo" and "sio" (nominal predicates only; a verbal predicate has no "si ni" form).
4. Every Ndiyo/Hapana lead of these rows is followed at once by a short restatement ("Ndiyo, ni ya mwajiri." / "Hapana, haikatwi kwa mfanyakazi."), then the fact sentence.
5. Audit A11 re-derives the lead from the claim table (`scripts/qwen17/v18_questions.CLAIMS`: X, whether the facts make X true, the restatement, a pattern the fact must match), never from the question's wording. It fails: a lead that contradicts the claim, a lead with no restatement, a restatement the facts do not carry, and a negatively phrased Je-question that has a lead and no declared claim. Old-valid rows (the fixed yardstick for the 0.0866 stop number) are reported, not edited.

**Scope, stated honestly.** The restatement is generated for the AN15 lead-polarity rows (all their forms, positive, negated and tag). The audit applies to every negatively phrased yes/no question in train and the new valid rows. The thousands of v17 replay rows with a plain "Ndiyo." / "Hapana." lead on a positive question keep their v17 form; they cannot be rewritten without re-authoring each restatement. If you want the restatement on every yes/no row, say so and it becomes an authoring task.

Tests: `tests/test_v18_round3.py`.
