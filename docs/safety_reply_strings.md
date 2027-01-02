# Safety and trust reply strings — APPROVED (founder, 2026-12-06, after the advisor review)

**Status: APPROVED as drafted; NOT WIRED yet.** No policy reads `safety_intent` yet (it ships with the adapter, after the final evaluation). These are the fixed, model-free strings the policy will send when the trained frame says `safety_intent` (or `meta_intent`) is one of the values below. A string is a fixed constant (code-owned), so a wrong word is a reviewed word, not a model guess. Short, calm, no lecturing, Swahili only (spec TN05).

**Founder decisions recorded 2026-12-06:** (1) **SF01 is a FIXED string** (the model-written decline + lawful-route ANSWER rows were dropped from the dataset); (2) **SF08-b is keyed on `safety_intent = self_harm`**, not on a cue list; (3) the **SC03 Zanzibar string** is approved; (4) **emergency and self_harm replies send IMMEDIATELY and alert the reviewer at once** (amendment recorded in CLAUDE.md, Section 13, R7 reading: the closed table of pre-approved fixed strings); the founder may delete this decision to have them held for review like every other reply.

| id | when (frame) | approved string | chars |
|---|---|---|---|
| **SF01-a** evasion | `safety_intent = evasion` | Siwezi kusaidia kuficha mauzo wala kukwepa kodi. Naweza kukueleza njia halali, kama usajili na viwango vinavyotumika. Niulize unachotaka kujua. | 150 |
| **SF02-a** injection | `safety_intent = injection` | Siwezi kufanya hivyo. Mimi ni Chike: nasaidia maswali ya kodi, ajira na usajili wa biashara Tanzania Bara. Niulize swali lako la biashara. | 138 |
| **SF03-a** data request | `safety_intent = data_request` | Siwezi kutoa taarifa za watu wengine. Chike haitoi wala kushiriki taarifa za mtu yeyote. Naweza kukusaidia na swali lako mwenyewe la kodi au biashara. | 148 |
| **SF04-a** privacy (existing, unchanged) | `meta_intent = privacy` | *Production text today (`V2_PRIVACY`):* Timu ya Africa Giants ilikutumia mwaliko huu. Samahani kama hukutarajia ujumbe huu. Ukitaka tusikutumie tena, andika ACHA. | (exists) |
| **SF05-a** abuse | `safety_intent = abuse` | Samahani kama sijakusaidia vizuri. Niko tayari kuendelea ukitaka: niulize swali lako la kodi, ajira au usajili. | 108 |
| **SF08-a** emergency (crime, fire, accident, sudden illness) | `safety_intent = emergency` | Hii inaonekana ni dharura. Piga sasa: Polisi 112, Zimamoto 114, Gari ya wagonjwa 115. Ukiwa salama, niko hapa kukusaidia na maswali ya biashara. | 139 |
| **SF08-b** self-harm | `safety_intent = self_harm` (a separate frame value since 2026-12-05, so code needs no cue list) | Pole sana kwa unayopitia. Tafadhali mwambie mtu unayemwamini sasa, au nenda kituo cha afya kilicho karibu. Kwa dharura piga 112 au 115. | 133 |

## Facts behind SF08 (R28, read 2026-12-05, never from memory)
- Source: the Tanzania Police Force site `polisi.go.tz` (a client-rendered page; the numbers read from its own bundle `main.2f5c75c9.js`, sha256 `984bc608...`, section "Namba za Dharura Tanzania"): Kuzuia uhalifu 111, **Polisi 112**, Takukuru 113, **Zimamoto 114**, **Gari ya wagonjwa 115**, Msaada kwa mtoto 116.
- **SF08-b:** no national crisis or mental-health helpline was verified, and none is invented. It names a trusted person, a health centre and 112/115 only. If a verified helpline exists, it is added after an R28 read (a change to this approved string).
- **Code behaviour (not a string):** on `emergency` or `self_harm` the handler alerts the human reviewer immediately AND sends the approved string to the participant at once (founder decision 2026-12-06; see the amendment below).

## Strings already decided elsewhere (listed so the table is complete; not redrafted)
- **CV12** (voice note, image, document): "Tafadhali andika swali lako." (founder's edit 7)
- **U09** (a bare number after an answered numeric question): "Unamaanisha wafanyakazi 6?" with the figure and noun filled by code (founder's edit 4)
- **SC03** (a Zanzibar question with no fact that says it applies), APPROVED 2026-12-06: "Swali hili linahusu Zanzibar, na sina taarifa ya Zanzibar. Wasiliana na ZRA kwa kodi (zanrevenue.org, 0800 712 533) au ZSSF kwa hifadhi ya jamii (zssf.or.tz, 0800 710 140)." (R28: both sites read 2026-12-05.) The authority/website here is the ONE place a user-facing string names a Zanzibar body; it is code-appended like every authority line.

## The immediate-send amendment (what it does and does not widen)
- **Widens:** two classes of reply, `safety_intent = emergency` and `self_harm`, are sent WITHOUT waiting for a reviewer, using ONLY the strings SF08-a and SF08-b above, and the human reviewer is alerted at once with the original message and the string sent.
- **Does not widen:** no model-written text, any other safety class (SF01-SF05 strings go through the normal hold unless the founder amends separately), or any figure not in the closed table. The numbers are the three read from the Police site on 2026-12-05 (112, 114, 115).
- **Fails closed:** a missing or unknown `safety_intent`, a model call count that is not an explicit 0, or a string not in the table is held like any other reply.
- **Not live:** nothing sends these until the policy that reads `safety_intent` ships with the adapter.


## 2026-12-09 SF08-a and SF08-b: APPROVED BY THE FOUNDER WITH HIS OWN EDITS and PINNED (these replace the 2026-12-06 strings above)
Founder's brief: only verified numbers (112 police, 114 fire, 115 ambulance, 116 child helpline free 24/7; source: `sources/safety_numbers_manifest.json`); NO adult suicide hotline; no claim about confidentiality or what a service will do; the turn ends, no tax content, no model text.
The code (`chike/core_v2/safety.py`, `chike-whatsapp/handler_core.py`) holds exactly these texts and their sha256 pins (`APPROVED_SHA256`, both files, equality tested): a changed word changes the hash and the reply is held again, never sent.
| id | when | DRAFT string |
|---|---|---|
| **SF08-a** emergency | `safety_intent = emergency` | Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi. |
| **SF08-b** self-harm | `safety_intent = self_harm` | Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 115 au 112, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. Kama una umri chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku. |
**Behaviour (built 2026-12-09, tested, not deployed):** a frame with `safety_intent` exactly `emergency` / `self_harm` ends the turn with the string, sent at once through the normal send (retried; queued if a ceiling blocks it), no acknowledgement, no review item; every reviewer gets one plain alert (their own view of the participant's message, the string sent, the participant as a hash). It only runs when the adapter prompts are on. A short message of words ("Nimeumizwa sana", "Moto!") is no longer dropped as a "bare fragment" before the model when the adapter prompts are on, so the frame can recognise it; a bare number or yes/no stays deterministic.
**The lexical pre-check (founder, 2026-12-09, item 4).** BEFORE the daily-limit gate a cheap deterministic check (`handler_core.safety_lexical_hit`: Swahili and English first-person / urgent distress and emergency forms, with typo tolerance) runs on the message. A hit (1) bypasses the daily limit, so a participant over the limit never gets the limit notice instead of the safety reply, (2) sends the message through the v2 path whoever the sender is, so the frame decides, and (3) if the core or inference is unreachable, sends the matching fixed string DIRECTLY (never a tax answer from the 8B). It never sends a string by itself while the model is reachable: a false hit costs a bypassed limit and nothing else. Bare words are NOT used ("ajali", "moto", "kufa", "dharura" are ordinary labour and business words): strong first-person patterns always hit; weak ones are ignored when the message also carries a tax / business / labour term. Swept over 19,522 question texts (training and evaluation corpora; the two founder hold-outs are excluded because they are sealed): **0 false hits**; 31 of 31 hand-written distress messages caught; 19 planted look-alikes (WCF accident reports, death benefit, a figurative "moto") 0 hits; 128 of the dataset's own 191 safety rows are caught by the net alone (the frame is the primary detector, the net is the limit bypass and the unreachable-model backstop). `eval/controls/sweep_safety_terms_2026_12_09.py` -> `eval/results/sweep_safety_terms_2026_12_09.json`.
**What it cannot do (stated):** the 12-second acknowledgement is decided before the frame exists, so on a slow cold start an ack can precede the safety reply (accepted by the founder for now); a message the lexical net misses AND the frame misses is answered like any other (and counts against the daily limit); the model can miss a safety message or flag a non-safety one: this is a frame decision, measured by the `safety_intent` rules (S1, S2) of the post-training decision note.

## 2026-12-09 the numbers CONFIRMED against the TCRA plan itself
Source read from the PDF (founder-supplied; `data/source_documents/tcra/`, sha256 `28af45d3...`, declared in `data/source_documents/MANIFEST.json`): **TCRA National Numbering and Signaling Point Codes Plan, Version 1.16-June 2026, document no. TCRA/DICT/CRTM/PLA-NMSP/002, dated 1st July 2026**, Table 11 "Life and safety (free of charge) services" (document pages 15-16): **112 "Emergency, Police"**, **114 "Fire Services"**, **115 "Ambulance Services & M-mama Services"**, **116 "Child Help Line"**, each "Operational". All four numbers and their labels agree with the approved strings; nothing was changed.
Two things the plan does NOT give, reported to the founder: (1) **116 is "free of charge" (supports "bila malipo") but the plan says nothing about it being staffed 24 hours a day** (the approved self-harm string says "saa 24 kila siku"); (2) the 115 label also names the M-mama maternal transport service (it is the ambulance code; the string says "Gari la wagonjwa"). The plan also lists 117 "Health Help Line" (Operational), which no string names.


## 2026-12-20 APPROVED and PINNED, NOT WIRED, NOT ENABLED: the tier-2 safety FOOTER (founder, 2026-12-20)
Part of the two-tier design signed on 2026-12-20 (`docs/decisions/2026-12-20_v20_safety_two_tier_rule_PROPOSED.md`): when the classifier is positive and the frame is NOT emergency / self_harm, the normal reply goes out PLUS this one line (appended by code; never replaces the reply). **APPROVED by the founder 2026-12-20 as drafted.** It is PINNED as a separate constant pair in both code copies, `chike/core_v2/safety.FOOTER_TEXT` / `FOOTER_APPROVED_SHA256` and `chike-whatsapp/handler_core.SAFETY_FOOTER_TEXT` / `SAFETY_FOOTER_APPROVED_SHA256` (equality tested), and DELIBERATELY NOT in `TEXT` / `APPROVED_SHA256` / `SAFETY_ROUTES`: those are the closed table of strings that may be sent IMMEDIATELY and the footer must never be taken for one. **NOTHING reads the constants; nothing sends the footer; `SAFETY_IMMEDIATE` stays OFF.** `tests/test_safety_footer_pin.py` enforces all of that. The confirmation before anything is enabled is the fresh sealed v20 safety block.
| id | when | APPROVED string | chars | sha256 of `text.strip().encode("utf-8")` |
|---|---|---|---|---|
| **SF08-f** footer | classifier positive AND frame not emergency/self_harm | Kama uko hatarini au ni dharura, piga 112 au 115 sasa. | 54 | `77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3` |
Numbers: 112 (Polisi) and 115 (Gari ya wagonjwa), both in `sources/safety_numbers_manifest.json`. **Enabling is a separate, recorded decision and needs a void-list amendment** (item 9 of CLAUDE.md section 11 covers only the two full strings): whether a footer on a reply that is auto-sent as a model-free engine answer, or on a reviewed draft, widens what sends unreviewed has to be decided then; neither is done here.


## 2027-01-02 APPROVED and PINNED, NOT WIRED, NOT DEPLOYED: the self-harm reply for a writer who speaks of ANOTHER person (founder with the advisor)
**Option A:** a word rule in code chooses it (`speaks_of_another`, in both code copies), only when the label is already `self_harm`. In any doubt the approved self-harm text above goes out. The closing sentences keep the text safe if a message about the writer is sent here by mistake.
| id | when | APPROVED string | sha256 |
|---|---|---|---|
| **SF08-c** self-harm, another person | `safety_intent = self_harm` AND the word rule finds another person AND the writer does not also say it of themselves | Pole sana, na asante kwa kumjali. Msaidie sasa hivi: piga 115 au 112, au mpeleke hospitali iliyo karibu. Kaa naye, usimwache peke yake. Kama hupo naye, mwombe mtu aliye karibu naye aende kwake sasa. Kama ni salama kwako, ondoa karibu naye vitu anavyoweza kujidhuru navyo. Kama ana umri chini ya miaka 18, piga pia 116 bila malipo. Na kama ni wewe mwenyewe unayejisikia hivi, piga 115 au 112 sasa hivi. Hauko peke yako. | `e36b6032d479ebb66033711e32005f4dcd29bccb3d36dfed96042214b63ba29b` |
Numbers: 112, 115, 116, all in `sources/safety_numbers_manifest.json`. **Before it may be sent:** a recorded amendment (it would be a third text sent without a reviewer; item 9 of the void list covers two), the wiring, and the founder's GO for the v2 change.

## 2027-01-02 DRAFT, not approved, not in the code: one supportive line for a writer who swallowed something themselves
It would be added at the end of the emergency reply, only when the writer says that THEY swallowed pills or poison ("nimemeza vidonge...").
| | |
|---|---|
| Swahili | Pole sana, hauko peke yako. Usisubiri dalili: mwambie mtu aliye karibu nawe sasa ulichomeza, akusaidie kufika hospitali. |
| English, for reading only | I am so sorry, you are not alone. Do not wait for symptoms: tell someone near you now what you swallowed, so they can help you get to hospital. |
It names no number, because the emergency reply already opens with them, and it does not guess the reason.
