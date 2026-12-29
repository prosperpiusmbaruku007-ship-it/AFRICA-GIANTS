# v21 DEV set: T1's final index applied (founder with the advisor, 2026-12-29)

**Status: DRAFT, not frozen.** Source: `docs/v21_index_final_changes.json` on `origin/v21-t1`, read at `7be29a9d` and again at `bb22d8c5`, where it says FROZEN with the same three lists. `eval/dev_v21_full/index_changes.py --check <ref>` repeats that check; it compares the lists, because the status line itself changed at the freeze. Every fact text this checkout builds has the hash of its row in `scripts/v21_index_frozen.json`.

| Step | Result |
|---|---|
| (a) 5 changed texts | 21 items re-rendered; 13 had a verdict on the old text and must be read again |
| (b) 36 facts keep their text | 104 items released; their prompts are byte for byte what they were |
| (c) 7 rejected new facts | 14 drafted items dropped, 14 replacements on facts the index already had |
| (d) 6 kept new facts | 12 items built; 2 of them needed a new question |

- **All 12 drafts were checked, not only 4.** `w014` (is the BRELA name search free?) and `w026` (are supermarkets exempt?) ask what the approved texts do not say. They became `w014r1` and `w026r1`, on the same facts. `w013` keeps its question; its expected value now quotes the approved text.
- **No distractor moved.** Distractors are chosen on the texts from before the change and then checked under the new ones.
- **Replacements** keep block, shapes, label, topic and register. Overlap, containment, same-fact and key-noun checks ran on all 16. The first drafts of `w001r1`, `w003r1`, `w007r1` and `w016r1` repeated a question asked in earlier data and were written again; one draft on maps and sea charts was dropped for the same reason. A noun hit counts words, so the hits were also read by hand.
- **Verdicts in the new section are tied to the fact texts** (`verdicts.json` `index_items`), and the old field of a re-rendered item is closed.
