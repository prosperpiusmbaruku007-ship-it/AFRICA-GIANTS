# Privacy record: what is stored about a participant, why, for how long, and how it is deleted

Started 2026-12-03 with the entries that CHIKE v2 (CORE_V2) and opt-out add. Earlier stores (transcripts, review queue, disclosures, daily limit, ledger, outbox, ack sessions, clarification slots, archive) are recorded in their own decision docs and in `chike-whatsapp/handler_core.py` (`futa_purge`, `_futa_stores`); this file is where the new ones are stated plainly. Participants are told in the first-contact message (`FIRST_CONTACT_TEXT`) that messages are kept to improve Chike and that they can write FUTA to have their data deleted.

| store | what it holds | why | kept | FUTA |
|---|---|---|---|---|
| `chike-core-sessions-kv` (v2 conversation memory) | per sender hash: the last 6 turns (the participant's own words and Chike's fixed questions), the figures they stated (headcount, salary, payroll), the topic, any question Chike is waiting on | so a follow-up ("na kwa 15?") or a correction ("si hivyo, ni 8") is understood | 30 minutes of silence ends it (a stored session older than that is discarded on read); test senders only until the founder switches v2 on | **deleted** (`core_sessions`) |
| review item `frame` / transcript row `core_v2` | the interpreted frame (topic, task, figures the participant stated, flags) on the reviewer card; a transcript record of what v2 DID (policy, whether recovery ran), no message text and no figures | so the reviewer can check what Chike understood | with the review item / transcript row | deleted with them |
| `chike-invite-blocklist-kv` (opt-out) | per sender: the **salted sender hash** (the key), an **opt-out flag** and the **date**. Nothing else: no number, no text | so a person who wrote ACHA or STOP is never contacted first again | until the person asks for it to be removed | **KEPT on purpose** (founder, 2026-12-03). Deleting it on FUTA would silently re-allow contact, which is the opposite of what the person asked. The FUTA confirmation says so (`FUTA_DONE_TEXT`), and the person can ask us to delete the record too |

## Notes
- The hash is salted with a secret that is not in the repository: it cannot be turned back into a number without that salt, and the invite check (`invite_check_remote`) takes numbers only with workspace credentials, hashes them server-side and logs nothing.
- Nothing about a participant is sent to any external service by v2: the model that understands messages runs on our own Modal infrastructure (`chike-core`), and the founder's hold-out set is authored text, not participant text.
- Deleting an opt-out record on request is a manual step (remove the key from the Dict `chike-invite-blocklist-kv`); the participant is told it is possible.
