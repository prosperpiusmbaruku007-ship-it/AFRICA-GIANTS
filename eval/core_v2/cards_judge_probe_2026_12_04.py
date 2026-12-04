import json
import sys

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import selection as SEL
from chike.core_v2.client import ModalCore

cards = {c["id"]: c for c in json.load(open("chike/core_v2/cards_served.json", encoding="utf-8"))["cards"]}
cases = [("SDL inalipwa tarehe ngapi?", ["card_001", "card_003", "card_002"]), ("kiwango cha SDL kwa mwajiri ni kipi?", ["card_001", "card_003", "card_002"]),
         ("SDL inakatwa kwenye mshahara wa mfanyakazi?", ["card_003", "card_001", "card_002"]), ("adhabu ya kuchelewa kulipa NSSF ni ipi?", ["card_009", "card_010", "card_007"]),
         ("adhabu ya kuchelewa kulipa NSSF ni ipi?", ["card_010", "card_009", "card_007"]), ("sehemu ya mwajiri ya NSSF ni asilimia ngapi?", ["card_007", "card_008", "card_009"]),
         ("mshahara wa chini wa sekta ya madini ni kiasi gani?", ["card_018", "card_019", "card_021"]), ("likizo ya mwaka ni siku ngapi?", ["card_014", "card_015", "card_017"])]
core = ModalCore()
for q, ids in cases:
    raw = core.phrase_json(SEL.build_messages(q, [cards[i]["text_sw"] for i in ids]), SEL.SELECT_SCHEMA, 40)
    print(repr(q), ids, "->", " ".join(raw.split()))
