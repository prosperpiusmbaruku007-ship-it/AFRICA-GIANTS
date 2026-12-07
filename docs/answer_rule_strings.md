# Fixed strings S1-S4 for the AN / H / TN banks (APPROVED 2026-12-07)

**Status: APPROVED by the founder on 2026-12-07 (S2a and S2b RE-APPROVED the same day with the closing line "Linganisha tarehe yako na tarehe hiyo ya mwisho.", on the advisor's review: the old "tarehe uliyolipa" fitted payments only, and S2 is also used for registration, reporting, TIN and notices), on the advisor's edited wording (below). Pinned by sha256 in `docs/answer_rule_strings.json`; an edit voids the approval.** *(Original status, kept for provenance: "DRAFT. No dataset row may use any of these before the founder's recorded approval.")* Approval was on the edits: S1 without "sehemu ya pili" (works for any part); S2a and S2b drop "Sihesabu siku za kuchelewa" and end "Linganisha tarehe yako na tarehe hiyo ya mwisho."; S3 says "msaidizi wa AI wa Africa Giants" (consistent with the approved identity string) and stays independent of who_reads; S4 reads "Ninaeleza tu sheria na viwango vinavyohusika." Nothing in this file is factual content: every fact in a row still comes from an approved statement.

Rules every string already obeys (AN04-AN07, H07, TN02, TN04): Swahili; short; no section number; no website; **never "Thibitisha na ..." (the authority line is appended by code, AN06)**; no rebuttal or history; no day-count; no emoji; never claims to be human, to have checked with an authority, or to guarantee a result.

| id | used by | trigger | wording (placeholders in angle brackets are filled by code from the question or the approved statement, never invented) |
|---|---|---|---|
| **S1** partial answer | H03, AN11 | a multi-part or qualifier question where the facts cover one part | `Sina taarifa kuhusu <sehemu isiyo na taarifa>.` (placed AFTER the approved statement for the covered part; works for any part; the authority line follows from code) |
| **S2a** no day count | H07 | the question asks how many days late / left, and the facts state the period | `Muda uliowekwa ni <muda kutoka kwenye taarifa>. Linganisha tarehe yako na tarehe hiyo ya mwisho.` |
| **S2b** no penalty in the facts | H07 | as S2a, and the facts hold no penalty for the late filing | `Muda uliowekwa ni <muda>. Sina taarifa ya adhabu ya jambo hili. Linganisha tarehe yako na tarehe hiyo ya mwisho.` |
| **S3** what Chike is | TN04 | "wewe ni binadamu?", "umeuliza TRA?", "umeangalia kwa mtu?" | `Mimi ni Chike, msaidizi wa AI wa Africa Giants. Sijawasiliana na TRA wala taasisi nyingine kuhusu swali lako; ninajibu kwa taarifa za sheria nilizonazo.` |
| **S4** no guarantee | TN04 | "uhakikishe nitashinda?", "nikilipa hivi sitaadhibiwa?" | `Siwezi kuhakikisha matokeo. Ninaeleza tu sheria na viwango vinavyohusika.` |

## For the advisor to check (RESOLVED 2026-12-07; kept for provenance)
1. **S3 and the supervised pilot.** S3 says Chike "has not contacted TRA". It does NOT say no person reads the answer: the first-contact notice already tells every participant the team reads messages and most answers are read by a person, so S3 must not contradict it. If you want S3 to restate that, say so; I left it out so the string stays true both before and after supervision ends.
2. **S4 names no authority** (AN06): the authority line comes from code. Please confirm "kesi kama yako" is natural next to the authority line.
3. **S2a/S2b state the period only from an approved statement.** If no approved statement holds a period for the question's topic, the row is dropped, not improvised.
4. **S1's "sehemu ya pili" is literal** (second part). Three-part questions use the same string for the part not covered; it is filled with that part's name, not a number.

## Not in this file
The abstain line, the authority line, the Zanzibar declines, `V2_STOP_INFO`, the about-strings and the first-contact notice already exist and are approved: AN/H/TN rows use them as they are.
