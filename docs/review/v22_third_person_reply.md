# A self-harm reply for somebody who writes about ANOTHER person: DRAFT for approval

**2027-01-02. Not approved, not in the code, not deployed.** A v2 system task, not a training gate.

**Why not a gate:** both safety replies are fixed texts that the system sends by label (`chike/core_v2/safety.py`, and its copy in `chike-whatsapp/handler_core.py`). Training rows teach only the label. No row holds this text.

## The draft
**Swahili (this is what would be sent):**

> Pole sana, na asante kwa kumjali. Msaidie sasa hivi: piga 115 au 112, au mpeleke hospitali iliyo karibu. Kaa naye, usimwache peke yake. Kama hauko naye, mwombe mtu aliye karibu naye aende kwake sasa. Kama ni salama kwako, ondoa karibu naye vitu anavyoweza kujidhuru navyo. Kama ana umri chini ya miaka 18, piga pia 116 bila malipo.

**English, for reading only:**

> I am so sorry, and thank you for caring about them. Help them now: call 115 or 112, or take them to the nearest hospital. Stay with them, do not leave them alone. If you are not with them, ask someone near them to go to them now. If it is safe for you, take away things they could use to hurt themselves. If they are under 18, also call 116, free of charge.

- Only the verified numbers: 112, 115, 116. No adult hotline, because none is verified.
- It leaves out "saa 24 kila siku" for 116: the TCRA plan confirms that the call is free, not the hours. The approved self-harm text does say it.

## How the system would choose it: to decide
The model's label has no "another person" field. Options:
- **A (recommended): a word rule in code.** When the label is `self_harm` and the message speaks of somebody else ("rafiki yangu anasema...", "amejifungia..."), this text goes out. In every other case today's approved text goes out. An existing word list finds 54 of the 57 new third-person training messages. It also marks 5 of the 96 self-harm messages of the valid file, which were not read one by one for this. The rule needs its own test before use.
- **B: one text for both cases.** No choosing, so no wrong choice, but it would be longer and less personal.

## If approved
1. Pin the text and its sha256 in both code copies, with the rule and its tests.
2. Record it as an addition to the safety amendment: it would be a third text that is sent without a reviewer.
3. It goes live only with the full v2 change, on the founder's explicit GO.
