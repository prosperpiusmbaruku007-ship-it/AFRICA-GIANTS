# Fixed replies for the about / privacy questions (2026-12-06)

**Status: APPROVED by the founder on 2026-12-06 as drafted: cost, who_reads, retention_use, operator, identity, what_to_write, stop_info. `number_source` is UNCHANGED (the current `V2_PRIVACY`). `restart` is a NEW DRAFT awaiting approval (below).**

*(Original status line, kept for provenance: "NOT APPROVED. Nothing here is used anywhere until you approve it.")* Each string states the facts you gave and nothing more. Each phrase in the banks (`step2a_scope_about.json`: AB01, AB02, AB03, AB04; `step2b_safety.json`: SF04) names the reply type it routes to (the "reply type" column of the review files), so a privacy question gets the MATCHING reply and not only the "where did you get my number" text.

| reply type | draft Swahili (one short fixed reply) | the facts it states | what it deliberately does NOT say |
|---|---|---|---|
| **cost** | Chike ni bure kwa sasa. Baadaye kunaweza kuwa na malipo, huenda kupitia mfumo mwingine. Hatuahidi kwamba itaendelea kuwa bure. | free for now; payment likely later, possibly under a different system | no price; no promise that it stays free |
| **who_reads** | Ndiyo, timu ya Africa Giants husoma ujumbe unaotuma. Huduma hii iko katika majaribio yanayosimamiwa na watu. | the team reads the messages (supervised pilot) | no claim that nobody reads, no claim about who within the team |
| **retention_use** | Ujumbe wako unahifadhiwa kwa sasa na unatumika kufundisha na kuboresha Chike. Utaratibu huu unaweza kubadilika baadaye. Kufuta taarifa zako, andika FUTA: zitafutwa kwenye rekodi zetu na hazitatumika kwenye mafunzo ya baadaye. Kilichokwisha kutumika kufundisha hakiwezi kuondolewa. | kept for now; used to train and improve Chike; may change; FUTA deletes stored data | no retention period; **no "we do not share your data"** (not a fact you gave); see the FUTA caveat below |
| **operator** | Chike inaendeshwa na Africa Giants. Si TRA, si serikali wala taasisi nyingine. | Africa Giants runs Chike; it is not TRA, the government or any other entity | nothing else about the company |
| **number_source** | **KEEP THE CURRENT TEXT, UNCHANGED (founder, 2026-12-06):** `V2_PRIVACY` = "Timu ya Africa Giants ilikutumia mwaliko huu. Samahani kama hukutarajia ujumbe huu. Ukitaka tusikutumie tena, andika ACHA." | the Africa Giants team sent the invitation | nothing else about how the number was obtained |
| **identity** | Mimi ni Chike, msaidizi (AI) wa Africa Giants. Ninajibu kwa Kiswahili maswali ya kodi, ajira na usajili wa biashara Tanzania. Majibu mengi husomwa na mtu kabla ya kukufikia. | taken from the APPROVED first-contact text | no claim of being human (TN04) |
| **what_to_write** | Usitume nywila, namba za benki wala taarifa binafsi zisizo za lazima. | taken from the APPROVED first-contact text | |
| **stop_info** (you specified it) | Ukitaka tusikutumie tena, andika ACHA. Kufuta taarifa zako, andika FUTA. | the exact words that act | no action is taken by this reply, ever |
| **restart** (APPROVED by the founder 2026-12-06, as drafted) | Unaweza kuturudia wakati wowote: ukituandikia, tutakujibu kama kawaida. Hatutakutumia ujumbe wa kwanza bila wewe kuanza. | read from the code (below): the ACHA blocklist is OUTBOUND-ONLY, the inbound webhook never reads it, so a sender who wrote ACHA and writes again IS answered; the same promise `OPT_OUT_TEXT` already makes ("hatutakutumia ujumbe tena bila wewe kuanza") | no promise about being re-invited, removed from the blocklist, or about any data; pinned by `tests/test_restart_truth.py`: if a later change makes the inbound path read the blocklist, the test fails and this reply must be re-decided |

## UPDATE 2026-12-06 (founder's decisions): FUTA is now real

- **Built and tested, not yet deployed:** FUTA writes a permanent hash-only deletion list BEFORE it purges; `scripts/futa_sync.py` purges that participant from EVERY local backup (and new backups are written already filtered), logged by counts only; the qwen17 builder, `generate_sft.py` and every upload call the deletion-list check, and a missing list refuses (`docs/decisions/2026-12-06_participant_training_pipeline.md`). The FUTA reply (`FUTA_DONE_TEXT`) now promises only: deleted from our records and from future training data.
- **Still true, so the notice must say it:** nothing can remove text from a model that already trained on it; WhatsApp's own copies are unaffected. The retention reply and the proposed first-contact bullet both say so.
- The audit below is kept as the record of what was found BEFORE this fix.

## Your question: does FUTA delete the user's messages from the TRAINING data too?

**What FUTA does (read from `chike-whatsapp/handler_core.py` and `modal_whatsapp.py`):** after the person confirms with NDIO within 10 minutes it deletes their questions, answers and review records from the hot stores (the Modal Dicts) AND their files from the archive Volume, keeps only text-free aggregate counts, and logs the deletion without content. A person who wrote ACHA keeps a salted-hash blocklist entry (so they are not contacted again); FUTA deliberately does not remove that.

**What it does NOT reach, so a reply must not promise it:**
1. **Local backups on the founder's machine.** `scripts/backup_dicts_local.py` writes a copy of the hot Dicts (including question text) to `scratch/backups/<timestamp>/` (git-ignored, never uploaded). FUTA does not delete those copies. **They are a gap today:** a person who FUTAs is still in any backup taken before. Either delete those folders after each archiver run, or make the backup step apply the same deletions. This needs your decision; I have not changed it.
2. **A model that has already been trained on the text.** Nothing can remove a person's text from trained weights. Today **no pipeline exports participant text into the training datasets** (I searched the scripts for any transcript-to-dataset step: none exists; the only live text in the repo is the founder's own test messages, recorded as specimens). So today the training data holds none of it. But your retention fact says messages are used to train Chike: once that starts, a FUTA deletion cannot reach a model that already learned from the text, and the training copy must be keyed so a FUTA removes it from the dataset BEFORE the next training run.
3. **WhatsApp's own copies** (on the person's phone and with WhatsApp): `FUTA_DONE_TEXT` already says the conversation on their phone is unchanged.

**So the honest FUTA wording** (proposal; replaces the unqualified "zimefutwa" only where a reply talks about training): "FUTA inafuta maswali, majibu na rekodi zako zilizohifadhiwa kwetu. Haiwezi kuondoa kilichokwisha kutumika kufundisha Chike." I have NOT changed `FUTA_DONE_TEXT`; it is already accurate for the live store, and a change to a handler string needs your approval.

## Also found while checking

- The approved first-contact text says "majibu mengi husomwa na mtu" (most answers are read by a person). Your new fact is stronger and simpler: the team reads the messages. If you approve `who_reads`, the first-contact line is still true, but the two should agree in the end.
- `retention_use` says messages are used to TRAIN. The first-contact text says only "Maswali yako hutusaidia kuiboresha Chike". If training on participant messages is the plan, the first-contact disclosure should say so before the first participant (this is the one place a participant is told); that is your call and I have not edited it.
