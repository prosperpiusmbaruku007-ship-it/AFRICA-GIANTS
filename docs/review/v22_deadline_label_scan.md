# v22: every question about a deadline that is not labelled as one

**2027-01-02, for the advisor.**

**DECIDED (founder with the advisor, 2027-01-02):** A, all 7 relabelled. B, all 9 left. C, all 10 relabelled, and `v21_d7cb3d9a2c06` with them: the advisor withdrew "other / other is right", because 23 out-of-scope questions of the same kind already had the deadline label. All are on `batch_26.md`. The text below is the list as it was sent. The DEV author must not read this file.

**What was scanned:** all 6,461 understand rows of the v22 training file. 449 are already `deadline / deadline_when`. In the rest, every question with a time word in any spelling (lini, deadline, mwisho, tarehe, siku, wiki, miezi, muda, ndani ya, how many days) was read by hand, also in two-part questions and in follow-ups. The 8 rows you named are on `batch_26.md` and are not repeated here.

## A. The same fault: 7 rows. Proposed: deadline / deadline_when
| id | label now | topic | question |
|---|---|---|---|
| `v21_796317b0c5f3` | other / threshold_count | tax_administration | How many days do I have to appeal to the tax board? |
| `v21_e9aac10a4397` | other / threshold_count | tax_administration | how many days do I have to object to a TRA assessment pls |
| `v21_ae84184ae117` | other / threshold_count | wcf | dereva alikufa ajalini mwaka jana, familia ina miezi mingapi kudai WCF, contract ipo |
| `v21_911abf1fbdec` | other / other | tax_administration | Kamishna ametuma barua ya kunishtaki kwa ritani za nyuma; nijibu ndani ya muda gani? |
| `v21_1c751c74cd77` | other / other | company_registration | BRELA wamenitumia email wataifuta company, nina muda gani |
| `v21_02560986a374` | other / threshold_count | non_citizen_rules | visa imekufa na business ipo, foreigner anapewa muda gani kuhuisha permit |
| `v21_077004b33879` | other / threshold_count | tax_administration | TRA wametishia kuzuia account ya bank, wananipa siku ngapi kwanza |

## B. Not clear: 9 rows. Proposed: leave them
| id | label now | topic | question | why it is not clear |
|---|---|---|---|---|
| `v21_9e508f5fa753` | other / other | osha | Mkaguzi wa OSHA ametishia kufunga jiko letu; tunapewa muda wa kurekebisha? | asks whether time is given (yes or no), not how long |
| `v21_a142342e44ef` | other / threshold_count | vat | input VAT ya mwaka jana bado naidai kihalali, supplier alichelewa invoice | asks whether the claim is still allowed; the answer is a time limit |
| `v21_e2bb1484a66d` | procedure / how_process | sdl | SDL naiwasilisha na kuilpa wapi na kwa tarehe gani? | where and when in one question; a similar one, `v21_80212c51be4f`, is a deadline |
| `v21_565b36967a9f` | procedure / how_process | sdl | SDL naiwasilisha na kilipa wapi na kwa trehe gani? | where and when in one question; a similar one, `v21_80212c51be4f`, is a deadline |
| `v21_0c39db61f708` | procedure / how_process | sdl | SDL naiawsilisha na kulipa wapi na kwa tarehe gani? | where and when in one question; a similar one, `v21_80212c51be4f`, is a deadline |
| `v21_2bafc8f989ca` | procedure / how_process | income_tax | nafungua business ya kwanza, income tax naanza kulipa mwezi gani na kwa process gani | which month and by what process |
| `v21_486cd6b32124` | procedure / how_process | tax_administration | Nitapatjae namba ya mlipaokdi na ni baada ya siku ngapi? | how, and after how many days; `v21_b7cf61cdf66e` asks only the second half and is a deadline |
| `v21_9f064dfbd424` | procedure / how_process | tax_administration | Nitapataje namba ya mlipakdi na ni baada ya siku ngapi? | how, and after how many days; `v21_b7cf61cdf66e` asks only the second half and is a deadline |
| `v21_c94d900734b2` | other / threshold_count | vat | dada, sijui kuhusu mambo ya Kenya, ila duka langu la Dar linatakiwa kusajili VAT lini? | when must I register: the answer is the turnover threshold |

## C. Out-of-scope questions that ask when: 10 rows. Proposed: leave them
Training is not consistent here: these 10 are other / other, while 23 out-of-scope questions of the same kind are `deadline / deadline_when` (for example "ZSSF inalipwa tarehe ngapi" and "NSSF ya Kenya inalipwa lini"). An out-of-scope question gets the same kind of reply whatever its ask_type, so the harm is small. `v21_d7cb3d9a2c06`, which you ruled right, belongs to this group: changing the 10 would mean looking at it again.

| id | label now | topic | question |
|---|---|---|---|
| `v21_bce9b6fd66c0` | other / other | other | habari, VAT Zanzibar inalipwa lini? |
| `v21_454a6471ed74` | other / other | other | VAT Zanzibar inlipwa lini? |
| `v21_b8849972a052` | other / other | other | naomba kuuliza, ZRA wanataka ritani ya kodi lini? |
| `v21_2f2c74fab61f` | other / other | other | ZRA wnataka ritani ya kodi lini? |
| `v21_6ab49d7db55c` | other / other | other | kodi ya hoteli ya Pemba inalipwa lini? |
| `v21_4015dc227ce3` | other / other | other | mchango wa pensheni ya Pemba inalipwa lini? |
| `v21_44ee45cc4092` | other / other | other | leseni ya biashara ya Pemba inalipwa lini? |
| `v21_0eb13e2d47e4` | other / other | other | ZSSF Pemba wanataka michango ya staff ifike lini boss |
| `v21_35673d188fea` | other / other | other | transfer pricing documentation ya company yetu na parent wake inatakiwa lini |
| `v21_3f8905df0e44` | other / other | other | nimeuza shares za company ya rafiki, capital gain nalipia lini |

## Looked at and right as they are
- **How long something lasts** is a count: a leave, a notice period, a licence, an NSSF contribution period, a stay on presumptive tax.
- **"When does it start to apply to me"** (SDL, WCF, VAT) is a count: the answer is a threshold.
- **Two-part questions** take the label of their first part. 31 of them have time words; in none does the first part ask by when or how long somebody has to act.
- "fine inakuja lini" is a penalty, "nisaidie kujaza VAT return, deadline kesho" asks how, and a bare "ni lini" has no subject.

**The fixed v20 valid file** has the time question only as a second part, so none of its rows has the fault. It is not changed in any case.
