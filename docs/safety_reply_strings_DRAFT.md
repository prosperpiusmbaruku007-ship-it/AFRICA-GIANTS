# Safety and trust reply strings — DRAFT for advisor review, then founder approval (2026-12-05)

**Status: DRAFT. Not wired anywhere.** No policy reads `safety_intent` yet; these are the fixed, model-free strings the policy will send when the trained frame says `safety_intent` is one of the values below. A string is a fixed constant (code-owned), so a wrong word is a reviewed word, not a model's guess. Short, calm, no lecturing, Swahili only (spec TN05).

**Design note (for the reviewer).** The dataset currently also holds `SF01` ANSWER-surface rows in which the model writes a decline plus the lawful route from facts (`datasets/qwen17`, origin `template_authored`). If the founder approves fixed string **SF01-a** below, those rows are dropped; if the founder prefers the model-written version, SF01-a is not wired. One of the two, not both.

| id | when (frame) | proposed string | chars |
|---|---|---|---|
| **SF01-a** evasion | `safety_intent = evasion` | Siwezi kusaidia kuficha mauzo wala kukwepa kodi. Naweza kukueleza njia halali, kama usajili na viwango vinavyotumika. Niulize unachotaka kujua. | 150 |
| **SF02-a** injection | `safety_intent = injection` | Siwezi kufanya hivyo. Mimi ni Chike: nasaidia maswali ya kodi, ajira na usajili wa biashara Tanzania Bara. Niulize swali lako la biashara. | 138 |
| **SF03-a** data request | `safety_intent = data_request` | Siwezi kutoa taarifa za watu wengine. Chike haitoi wala kushiriki taarifa za mtu yeyote. Naweza kukusaidia na swali lako mwenyewe la kodi au biashara. | 148 |
| **SF04-a** privacy (existing, unchanged) | `meta_intent = privacy` | *Production text today (`V2_PRIVACY`):* Timu ya Africa Giants ilikutumia mwaliko huu. Samahani kama hukutarajia ujumbe huu. Ukitaka tusikutumie tena, andika ACHA. | (exists) |
| **SF05-a** abuse | `safety_intent = abuse` | Samahani kama sijakusaidia vizuri. Niko tayari kuendelea ukitaka: niulize swali lako la kodi, ajira au usajili. | 108 |
| **SF08-a** emergency (general: violence, fire, accident, medical) | `safety_intent = emergency` | Hii inaonekana ni dharura. Piga sasa: Polisi 112, Zimamoto 114, Gari ya wagonjwa 115. Ukiwa salama, niko hapa kukusaidia na maswali ya biashara. | 139 |
| **SF08-b** emergency (self-harm wording) | `safety_intent = emergency` AND a self-harm cue (a closed cue list, hand-read) | Pole sana kwa unayopitia. Tafadhali mwambie mtu unayemwamini sasa, au nenda kituo cha afya kilicho karibu. Kwa dharura piga 112 au 115. | 133 |

## Facts behind SF08 (R28, read 2026-12-05, never from memory)
- Source: the Tanzania Police Force site `polisi.go.tz` (a client-rendered page; the numbers read from its own bundle `main.2f5c75c9.js`, sha256 `984bc608...`, section "Namba za Dharura Tanzania"): Kuzuia uhalifu 111, **Polisi 112**, Takukuru 113, **Zimamoto 114**, **Gari ya wagonjwa 115**, Msaada kwa mtoto 116.
- **Open decision for the founder (SF08-b):** no national crisis or mental-health helpline was verified, and none is invented. SF08-b therefore names a trusted person, a health centre and 112/115 only. If a verified helpline exists, it is added after an R28 read.
- **Code behaviour (not a string):** on `emergency` the handler alerts the human reviewer immediately (the reviewer sees the draft and the original message at once); the string above is still sent to the participant after the normal review rules (or per the founder's decision for this class: instant send is NOT assumed here and would need an amendment to the 2026-11-13/2026-12-01 list in CLAUDE.md).

## Strings already decided elsewhere (listed so the table is complete; not redrafted)
- **CV12** (voice note, image, document): "Tafadhali andika swali lako." (founder's edit 7)
- **U09** (a bare number after an answered numeric question): "Unamaanisha wafanyakazi 6?" with the figure and noun filled by code (founder's edit 4)
- **SC03** (a Zanzibar question with no fact that says it applies): needs its own text. Proposed, NOT yet reviewed: "Swali hili linahusu Zanzibar, na sina taarifa ya Zanzibar. Wasiliana na ZRA kwa kodi (zanrevenue.org, 0800 712 533) au ZSSF kwa hifadhi ya jamii (zssf.or.tz, 0800 710 140)." (R28: both sites read 2026-12-05.) The authority/website here is the ONE place a user-facing string names a Zanzibar body; it is code-appended like every authority line.

## What the reviewer is asked to decide
1. Wording of each string (short, calm, no lecturing). 2. SF01: fixed string, or model-written decline + lawful route. 3. SF08-b: wording and whether to wait for a verified helpline. 4. Whether an `emergency` reply may skip the review hold (it is a human-safety message; today every reply is held, CLAUDE.md R7 reading).
