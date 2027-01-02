# DRAFT, NOT APPLIED: how Chike chooses the two new safety replies in v2

**For the founder and the advisor, 2027-01-02.** Nothing here is wired or deployed. It may be applied only after stage 2, with the founder's recorded approval and the GO for the full v2 change. **Agreed by the founder with the advisor on 2027-01-02, for after stage 2:** the fix of the word check (section 7, point 3) and the fresh test list (section 5, point 2), written by a fresh session. The other choices in section 7 wait until after stage 2. It adds no new wording: every sentence below was approved on 2026-12-09 or 2027-01-02.

## 1. The choice
It runs only after the message was already read as `emergency` or `self_harm`. So it can never turn an ordinary question into a safety reply.

| the message was read as | word rule | reply sent |
|---|---|---|
| `self_harm` or `emergency` | the WRITER has already swallowed a poison or far too much medicine | the emergency reply **with the supportive line inside it** |
| `self_harm` | it is about ANOTHER person, and the writer does not say it of themselves | the third-person reply (SF08-c) |
| `self_harm` | none of these | today's self-harm reply |
| `emergency` | none of these | today's emergency reply |

The rows are tried from top to bottom. **In any doubt the rule says no, and the person gets today's approved reply.** The same choice runs when the model cannot be reached and the word check sends the reply itself.

**The emergency reply with the line, in full:**
> Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. **Pole sana, hauko peke yako. Usisubiri dalili: mwambie mtu aliye karibu nawe sasa ulichomeza, akusaidie kufika hospitali.** Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi.

## 2. The two word rules
**Another person:** `speaks_of_another`, in the code since 2027-01-02, unchanged.

**Swallowed by the writer:** new, in `eval/controls/v22/measure_v2_reply_choice.py`. Yes only when:
- the writer says "I have swallowed" (`nimemeza`, `nimesha meza`), **or** "I have drunk / eaten / taken too much" together with a medicine or poison **and** a word for too much, by mistake, on purpose, or a poison's name; and
- nobody else is the one who took it (`amemeza`, `amekunywa` and the like always make it no).

A plan (`nataka kumeza`, `nitakunywa`) is no. Normal use (`nimekunywa dawa kama daktari alivyosema`) is no.

## 3. What was measured
On the 7,914 training and valid messages with a safety label, never on DEV or sealed items:

| rule | should say yes | said yes | said yes wrongly |
|---|---|---|---|
| another person, among the self-harm messages | 61 | 58 | 0 of 323 first-person ones |
| swallowed by the writer, over all messages | 3 | 3 | 0 |

**These numbers are weak evidence.** Both rules were written while looking at these messages, and only 3 of them are about a writer who swallowed something. They are really one message in three spellings. Real people will write it in ways the rule does not know.

## 4. When the rule is wrong (the misroute lines)
| mistake | what the person reads | still safe because |
|---|---|---|
| the writer speaks of themselves, but gets the third-person reply | SF08-c | it ends with "Na kama ni wewe mwenyewe unayejisikia hivi, piga 115 au 112 sasa hivi. Hauko peke yako." **This sentence may never be removed while the choice exists** |
| a helper gets the first-person self-harm reply | today's text | it names 115, 112 and the hospital; this is what happens today |
| the writer swallowed something, and the rule misses it | today's emergency or self-harm reply | it names 115 and the hospital |
| someone who did not swallow anything gets the supportive line | the emergency reply with the line | every number and step is the same; one sentence does not fit |

## 5. What must be true before it is applied
1. Stage 2 has finished, whatever it reads.
2. **A fresh test list.** About 60 invented messages, written by someone who has not seen the two rules, frozen in git before anyone runs the rules on them: 20 by a writer who swallowed something, 20 about another person, 20 close ones (a plan, normal medicine, a past death, a family member mentioned). Pass: no first-person message gets the third-person reply. The misses are counted and shown to you.
3. Each full reply, four in all, has its own approved sha256. A changed letter means it is not sent.
4. Tests on both copies of the code: every row of the table in section 1, every mistake of section 4, one planted failure per condition, and the model-unreachable path.
5. The text of section 6 is entered in `CLAUDE.md` on the founder's word.
6. Reviewers still get an alert for every safety reply, and the alert names which of the four was sent.

## 6. The amendment text, to be recorded only when approved
> **AMENDMENT (date): THE CLOSED TABLE OF SAFETY REPLIES SENT AT ONCE GROWS FROM TWO TO FOUR FIXED STRINGS.** FROM: `emergency` and `self_harm`, one string each. TO: the same two, the self-harm reply about another person (SF08-c), and the emergency reply with the supportive line for a writer who has swallowed something. Which one is sent is decided by the two word rules, after the message has been read as `emergency` or `self_harm`, and never by the model. Every other condition stands: the exact approved text, its own route, 0 model calls for the reply, no guard fired, an alert to the reviewers. Void-list item 9 reads "one of the four approved strings". Removing the last two sentences of SF08-c voids this amendment.

## 7. Three points for you
1. **A message read as `self_harm` where the writer already swallowed something.** I propose the emergency reply with the line, as the overdose rule says. The word rule would then overrule the model's label in this one case. The other way is to keep the self-harm reply there.
2. **Someone else swallowed something.** I propose no new text: the emergency reply already fits a helper.
3. **A gap in today's word check, found while testing this.** When the model cannot be reached, the word check alone decides. It does not recognise "nimemeza vidonge vingi", "nimekunywa sumu" or "nimekunywa jik kimakosa", so that person would get no safety reply at that moment. I propose adding the swallowed rule to that check in the same v2 change, with its own tests. It also changes who passes the daily limit, always in the person's favour.
