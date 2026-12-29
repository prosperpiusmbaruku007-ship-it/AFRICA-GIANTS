# v21 DEV set: the 47 verdicts recorded, two rewrites, and what a reply MUST carry (founder with the advisor, 2026-12-29)

**Status: DRAFT, not frozen. 13 items to read:** the section "Items to read now" of `docs/review/v21_dev_full_review.md`.

- **Base.** `v21-t4` is rebased onto `origin/main` (T1 merged, `0b755fa3`). Every fact text comes from `scripts/v21_index_frozen.json` through `load_frozen()`; the build stops when `index_v21.json` disagrees with it. `index_v21.json` is kept for the five old texts (distractors are chosen on them, so the index change moves none).
- **Verdicts.** 45 of the 47 are OK in `verdicts.json` `index_items`, each tied to the item and its fact texts. `w003r1` and `w006` are REWRITE.
- **Rewrites, same fact, label and shapes.** `w003r2`: an architect abroad. `w006r1`: a bakery's old oven. Neither noun is in any earlier question. Both were also compared with the 10,557 wordings on `origin/v21-t3` as of today: no shared 8-gram, highest word overlap 0.26.
- **Rule for expected answers.** A yes/no or who/which question is answered by the yes/no or the who/which. A figure that a correct reply could leave out is optional. `expected_required.json` holds every case with the words of the fact that support it:
  - required = `expected_lead` + `expected_answer` + `expected_values`; `optional_values` are never required; `expected_answer` is judged by meaning.
  - Three are the founder's own wording (`w018r1`, `w019`, `w020`); the two rewrites follow the rule from the start; **11 were changed by the systematic check.**
- **The check.** All 319 ANSWER items were read one by one. `figure_scan` then finds every item where a figure is required beside a yes/no word or without a word asking for a figure. Its 26 hits each have a recorded decision (`kept`), and the build stops on a hit without one. It is a finder with a word list, not proof.
- **Not changed, because the rule is about figures:** yes/no items whose required value is a phrase from the fact, and the two compute items whose answer is `0` (`c005`, `c020`), where "hulipi chochote" is also correct. A scorer must judge these by meaning.
- The override is applied after the shapes are built: apart from the two rewrites, no prompt changed.
