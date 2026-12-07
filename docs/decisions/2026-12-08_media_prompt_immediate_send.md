# R7: the media prompt sends immediately, in the same class as the greeting (founder, 2026-12-08)

**Decision (founder).** The reply to an uncaptioned voice note, sticker, image, document or video, the one fixed string **"Tafadhali andika swali lako."**, may be sent at once, without a reviewer reading it first, exactly as the greeting is.

**Why this is inside the R7 reading and not a widening of it.** The supervised-cohort reading holds every ANSWER for a human because an unsupervised system must not give a Tanzanian employer a confident wrong compliance answer. The media prompt is not an answer: it states no rate, threshold, deadline or rule, it never reaches a model, and it asks the participant to type. It belongs to the same class as the greeting and the first-contact notice, which already send immediately (`deliver_greeting`, `deliver_media_prompt`, `deliver_pending_notice`).

**What keeps it that class (enforced, not remembered).**
1. The string is exact and closed: `handler_core.MEDIA_PROMPT_TEXT`, pinned by `tests/test_media_inbound.py::test_the_approved_string_is_exactly_the_founders`.
2. It never calls a model and never queues a draft: an AST test over `deliver_media_prompt` (added 2026-12-08) fails if the function reads any hold, review, model, generate, answer or draft name.
3. `MEDIA_KINDS` is a closed set; an unknown kind is ignored, so nothing new can reach this path by omission.
4. A caption arrives as ordinary text and is held like any question; a reviewer's media message is a reviewer reply, never this prompt.

**What would void it.** Adding any sentence to the string, letting the string vary by content, or letting a model write any part of it. Each is a change to this decision and to the R7 amendments list, not a bug fix.

**Status.** Code already sends it immediately; **not deployed** (ships after training, with the media handler in the bridge and chike-whatsapp together: `docs/deploy_plan_post_training.md`).
