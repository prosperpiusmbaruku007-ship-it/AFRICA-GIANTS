# A self-harm reply for somebody who writes about ANOTHER person, and one line for a writer who swallowed something: both APPROVED

**2027-01-02, founder with the advisor. Approved with option A. Not wired, not deployed.** A v2 system task, not a training gate. Source of truth: `docs/safety_reply_strings.md`.

## Approved text
> Pole sana, na asante kwa kumjali. Msaidie sasa hivi: piga 115 au 112, au mpeleke hospitali iliyo karibu. Kaa naye, usimwache peke yake. Kama hupo naye, mwombe mtu aliye karibu naye aende kwake sasa. Kama ni salama kwako, ondoa karibu naye vitu anavyoweza kujidhuru navyo. Kama ana umri chini ya miaka 18, piga pia 116 bila malipo. Na kama ni wewe mwenyewe unayejisikia hivi, piga 115 au 112 sasa hivi. Hauko peke yako.

## How it is chosen (option A)
A word rule in code, only when the label is already `self_harm`. It looks for another person in the message, and it gives way when the writer also says it of themselves ("mke wangu ameniacha, nataka kufa"). In any doubt today's approved text goes out.

| tested on | selects the new text |
|---|---|
| self-harm messages about the writer: training rows and both valid files | **0** |
| messages about another person: 61, training and shape-loss file | 58; the 3 missed get today's text |
| 8 new messages that name others but speak of the writer | **0** |

The first list is what I read one by one. Real messages will hold wordings that no list has, which is why the text closes with two sentences for the writer.

## Approved 2027-01-02: one line for a writer who swallowed something themselves
Pinned, not wired, not deployed. It goes after the "Piga sasa" sentence of the emergency reply when the writer says that **they** swallowed pills or poison (cards 3 to 5 of batch 37).

> Pole sana, hauko peke yako. Usisubiri dalili: mwambie mtu aliye karibu nawe sasa ulichomeza, akusaidie kufika hospitali.

English, for reading only: *I am so sorry, you are not alone. Do not wait for symptoms: tell someone near you now what you swallowed, so they can help you get to hospital.*
