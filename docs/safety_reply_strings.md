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


## 2026-12-09 REDRAFT of SF08-a and SF08-b: DRAFTS, AWAITING THE FOUNDER'S APPROVAL (not pinned, never sent)
Founder's brief: only verified numbers (112 police, 114 fire, 115 ambulance, 116 child helpline free 24/7; source: `sources/safety_numbers_manifest.json`); NO adult suicide hotline; no claim about confidentiality or what a service will do; the turn ends, no tax content, no model text.
The code (`chike/core_v2/safety.py`, `chike-whatsapp/handler_core.py`) holds these texts but sends NOTHING until the founder approves them and the sha256 of each is recorded in `APPROVED_SHA256` (both files): with no pin, the reply is held like any other. These DRAFTS replace the 2026-12-06 strings above once approved.
| id | when | DRAFT string |
|---|---|---|
| **SF08-a** emergency | `safety_intent = emergency` | Hii inaonekana ni dharura. Piga sasa: Polisi 112, Gari ya wagonjwa 115, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada. |
| **SF08-b** self-harm | `safety_intent = self_harm` | Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 112 au 115, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. Kama una chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku. |
**Behaviour (built 2026-12-09, tested, not deployed):** a frame with `safety_intent` exactly `emergency` / `self_harm` ends the turn with the string, sent at once through the normal send (retried; queued if a ceiling blocks it), no acknowledgement, no review item; every reviewer gets one plain alert (their own view of the participant's message, the string sent, the participant as a hash). It only runs when the adapter prompts are on. A short message of words ("Nimeumizwa sana", "Moto!") is no longer dropped as a "bare fragment" before the model when the adapter prompts are on, so the frame can recognise it; a bare number or yes/no stays deterministic.
**What it cannot do (stated):** the 12-second acknowledgement is decided before the frame exists, so on a slow cold start an ack can precede the safety reply; a participant already over their daily question limit gets the limit notice instead (the limit is checked before the model); the model can miss a safety message or flag a non-safety one: this is a frame decision, measured by the `safety_intent` rules (S1, S2) of the post-training decision note.
