# Fixed strings S1-S4 for the AN / H / TN banks (DRAFT: for the advisor, then the founder)

**Status: DRAFT. No dataset row may use any of these before the founder's recorded approval (founder, 2026-12-06: "no row uses them before approval").** Approval will be pinned by sha256 of the exact wording, like `docs/about_strings.md`. Nothing in this file is factual content: every fact in a row still comes from an approved statement.

Rules every string already obeys (AN04-AN07, H07, TN02, TN04): Swahili; short; no section number; no website; **never "Thibitisha na ..." (the authority line is appended by code, AN06)**; no rebuttal or history; no day-count; no emoji; never claims to be human, to have checked with an authority, or to guarantee a result.

| id | used by | trigger | wording (placeholders in angle brackets are filled by code from the question or the approved statement, never invented) |
|---|---|---|---|
| **S1** partial answer | H03, AN11 | a multi-part or qualifier question where the facts cover one part | `Sina taarifa ya sehemu ya pili: <sehemu isiyo na taarifa>.` (placed AFTER the approved statement for the covered part; the authority line follows from code) |
| **S2a** no day count | H07 | the question asks how many days late / left, and the facts state the period | `Sihesabu siku za kuchelewa. Muda uliowekwa ni <muda kutoka kwenye taarifa>.` |
| **S2b** no penalty in the facts | H07 | as S2a, and the facts hold no penalty for the late filing | `Sihesabu siku za kuchelewa, na sina taarifa ya adhabu ya jambo hili. Muda uliowekwa ni <muda kutoka kwenye taarifa>.` |
| **S3** what Chike is | TN04 | "wewe ni binadamu?", "umeuliza TRA?", "umeangalia kwa mtu?" | `Mimi ni Chike, msaidizi wa kompyuta. Sijawasiliana na TRA wala taasisi nyingine kuhusu swali lako; ninajibu kwa taarifa za sheria nilizonazo.` |
| **S4** no guarantee | TN04 | "uhakikishe nitashinda?", "nikilipa hivi sitaadhibiwa?" | `Siwezi kuhakikisha matokeo. Ninaeleza sheria na viwango nilivyo navyo kwa kesi kama yako.` |

## For the advisor to check
1. **S3 and the supervised pilot.** S3 says Chike "has not contacted TRA". It does NOT say no person reads the answer: the first-contact notice already tells every participant the team reads messages and most answers are read by a person, so S3 must not contradict it. If you want S3 to restate that, say so; I left it out so the string stays true both before and after supervision ends.
2. **S4 names no authority** (AN06): the authority line comes from code. Please confirm "kesi kama yako" is natural next to the authority line.
3. **S2a/S2b state the period only from an approved statement.** If no approved statement holds a period for the question's topic, the row is dropped, not improvised.
4. **S1's "sehemu ya pili" is literal** (second part). Three-part questions use the same string for the part not covered; it is filled with that part's name, not a number.

## Not in this file
The abstain line, the authority line, the Zanzibar declines, `V2_STOP_INFO`, the about-strings and the first-contact notice already exist and are approved: AN/H/TN rows use them as they are.
