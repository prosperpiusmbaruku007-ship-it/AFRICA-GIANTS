"""VAT registration and EFD — is this trader over the threshold?

WHY THIS IS A ROUTE. Same argument as minimum_wage, measured on a second levy family: SAFETY-3
found production reciting `200,000,000` correctly **in the sentence where it misapplied it**.
The threshold was never the problem; the comparison was. So the comparison leaves the model.

THE TWO VAT LIMBS ARE INDEPENDENT TESTS, AND THIS IS THE WHOLE DIFFICULTY.
Registration is compulsory on EITHER:
    limb A — turnover of TZS 200,000,000 or more in a 12-month period, OR
    limb B — turnover of TZS 100,000,000 or more in ANY rolling 6-month period.

A figure stated for one period carries NO information about the other. "TZS 150M kwa mwaka" is
below limb A and is entirely consistent with TZS 120M in one half-year, which is ABOVE limb B
and registrable. So the natural answer — "150M < 200M, hapana" — is not a conservative
approximation, it is the SAFETY-3 shape with a different number: right figure, wrong test.

BOTH BOUNDARIES ARE INCLUSIVE, and this is not a stylistic choice — it was written strict
(`>`) first and the corpus corrected it. eval_351 asks about turnover of "TZS 200,000,000
kamili" and its gold is explicit: *"Kufikia TZS 200,000,000 kwa mwaka (SIYO TU KUZIDI)
kunalazimisha usajili"* — reaching the figure, not only exceeding it, triggers registration.
The row is tagged `_why_hard: exactly at 200M — inclusive boundary`, i.e. it exists to catch
precisely this. `>=` is therefore load-bearing on both limbs and on EFD; a future edit to `>`
re-breaks a gate row that was authored to detect it.

Hence the contract, which is the founder's Option 1:
    * test the limb the stated period actually addresses;
    * when that limb does NOT establish registration, the answer CARRIES the other limb as an
      explicit conditional, because the question genuinely is not settled;
    * when it DOES establish registration, there is no conditional — one limb crossing is
      sufficient and the other is moot.

THE CONDITIONAL IS DERIVED, NEVER AUTHORED. `_LIMBS` is the data; `_untested_limb` picks the
one not addressed; the clause is emitted from that. The same rule as the minimum-wage verdict
word: a sentence that could drift out of agreement with the verdict beside it must not be
written twice. There is no code path that can emit a conditional for a limb that WAS tested,
or omit one for a limb that was not.

A MONTHLY FIGURE IS A RATE, NOT A PERIOD TOTAL — and it is never annualised here. "Milioni 25
kila mwezi" implies 300M/year only if the rate holds for twelve months, which is an assumption
about the trader's future, not an arithmetic step. Turnover is seasonal for exactly the traders
this product serves. So a monthly figure declines to a never-guess exit that states both
thresholds and asks for the actual period total. That is the same never-guess-as-infrastructure
rule C4 established: the decline is a code path, not a sentence the model is asked to obey.
[2026-11-17, founder, PROGRESS 4at: NARROWED REVERSAL. A STATED AVERAGE ("kwa wastani wa X kila mwezi") IS now
annualised by vat_registration_monthly_average, working shown and the assumption stated; a BARE monthly figure and
monthly/annual cues that compete keep the exit above. The paragraph above stands for everything else.]

[SUPERSEDED 2026-12-08, read the next paragraph first: the "no threshold" reading below was reversed on 2026-12-07 and this engine rewritten on 2026-12-08 to TRA's published rule. History kept so the reversal is not repeated.]
EFD HAD "NO THRESHOLD AT ALL" (2026-08-29 correction, SUPERSEDED).
`EFD_ANNUAL = Decimal(11_000_000)` used to sit here, tested the same way as the VAT limbs above,
and it was fabricated: re-verifying the locked fact behind it against Tax Administration Act
Cap.438 s.44 ("Issuance of Fiscal Receipt", renumbered from s.36 by Finance Act 2023 s.54) found
NO turnover figure anywhere in the Act. Fiscal-receipt issuance is the DEFAULT for every supplier
of goods or services; the only exemption is a Commissioner-General public notice naming a
specific person or class (s.44(2)) -- something this engine has no digitized list to check a
turnover figure against. TZS 11,000,000 and TZS 14,000,000, both at various points treated as
"the EFD threshold" in this project, are actually adjacent band edges of the Income Tax Act's
UNRELATED presumptive-income-tax table (First Schedule para.2(3)).

So `efd_required` no longer takes or tests a turnover figure — there is nothing to compare it
against, and a function that keeps the comparison shape because the shape wants one is exactly
how a fabricated constant survives a fact correction: the number gets removed but the branch
stays, waiting to be re-filled with the next available number. `vat_registered` is kept as an
explicit ground because it is a real rule and a common way this question is asked, not because
it changes the verdict — every caller gets "required by default," and the wording, not the
outcome, is what differs.
"""

from decimal import Decimal

from . import premise
from .results import ComputationResult, tzs

COMPUTATION_VAT = "vat_registration"
COMPUTATION_EFD = "efd_requirement"

# Locked: vat_threshold_200m_july2024_increase / vat_registration_threshold_annual /
# vat_registration_threshold_six_months. Zanzibar's separate TZS 100M is a DIFFERENT
# jurisdiction and is out of corpus — never reachable from here.
# RE-SOURCED 2026-08-31: this figure had the same duplication-without-primary-verification
# shape as the fabricated EFD threshold (locked_facts.json's key name above still says
# "july2024_increase" — left unrenamed, see that fact's correction_note for why). UNLIKE
# EFD, the number itself is real: Government Notice No. 448Y of 2023 s.4 (VAT (General)
# (Amendment) Regulations, 2023), amending Reg.14 of GN 225/2015 under VAT Act Cap.148 s.94,
# read directly and confirmed 100M -> 200M. The only correction is the DATE: GN 448Y's own
# commencement clause is 1 July 2023, not July 2024 as previously believed everywhere this
# constant was duplicated.
VAT_ANNUAL = Decimal(200_000_000)
VAT_SIX_MONTH = Decimal(100_000_000)
# EFD_ANNUAL is defined beside efd_required() (2026-12-08): it is TRA's PUBLISHED line, not a statutory one (TAA Cap.438 s.44 sets no figure; the 2026-08-29 "no threshold" reading was reversed 2026-12-07).

ANNUAL, SIX_MONTH, MONTHLY = "annual", "six_month", "monthly"

_SOURCE = "TRA (tra.go.tz)"
_CONFIRM = f"Thibitisha na {_SOURCE}."

# period -> (limb threshold, Swahili name of the period the limb tests). The ONLY place the
# two limbs are described; every verdict and every conditional reads from here.
_LIMBS = {
    ANNUAL: (VAT_ANNUAL, "miezi 12"),
    SIX_MONTH: (VAT_SIX_MONTH, "miezi 6 mfululizo"),
}


def _untested_limb(period: str) -> str:
    """The limb the stated period does NOT address. Derived, so it cannot disagree."""
    return SIX_MONTH if period == ANNUAL else ANNUAL


def _conditional_clause(period: str) -> str:
    """The other limb, stated as the open condition it actually is.

    Emitted ONLY when the tested limb did not establish registration — see vat_registration.
    Written as an explicit condition ('IKIWA ... basi ...') and never as a bare fact, because
    a reader must not be able to take it as the verdict. `reads_as_unconditional` in routing
    is asserted over this copy for exactly that reason.
    """
    other = _untested_limb(period)
    threshold, window = _LIMBS[other]
    return (f"LAKINI hili halijamalizika: usajili wa VAT ni wa lazima pia IKIWA mauzo "
            f"yamefikia {tzs(threshold)} katika {window}. Sijui mauzo yako ya {window}, "
            f"hivyo kama yamefikia kiasi hicho, unatakiwa kujisajili. Niambie mauzo ya "
            f"{window} nami nitathibitisha.")


def vat_registration(turnover, period: str) -> ComputationResult:
    """Is VAT registration compulsory, on the limb this period addresses?

    `period` must be ANNUAL or SIX_MONTH — a monthly rate does not address either limb and is
    the caller's never-guess exit, not a computation. `applicable` carries the compulsory-
    registration verdict; `amount` stays None, since nothing is owed by registering.
    """
    if period not in _LIMBS:
        raise ValueError(
            f"vat_registration: period {period!r} addresses neither statutory limb. A monthly "
            "rate is not a period total and must not be annualised — route it to the "
            "never-guess exit instead.")
    turnover = Decimal(turnover)
    threshold, window = _LIMBS[period]
    over = turnover >= threshold                     # the ONE place the verdict is decided
    #      ^^ INCLUSIVE — see the module docstring; eval_351 is exactly at the figure
    other = _untested_limb(period)

    if over:
        # One limb crossing is sufficient; the other limb is moot, so NO conditional.
        # 'yamefikia au kuzidi' — the wording has to hold at the boundary too, where the
        # turnover has REACHED the figure without exceeding it and registration is still due.
        working = (
            f"Ndiyo, unatakiwa kujisajili VAT. Mauzo yako ya {tzs(turnover)} kwa {window} "
            f"yamefikia au kuzidi kizingiti cha {tzs(threshold)}, hivyo usajili ni wa LAZIMA. "
            f"Hatua ya kwanza ni kuomba usajili wa VAT TRA. {_CONFIRM}")
    else:
        working = (
            f"Kwa upande wa {window}: hapana, mauzo yako ya {tzs(turnover)} hayajafikia "
            f"kizingiti cha {tzs(threshold)}. {_conditional_clause(period)} {_CONFIRM}")

    return ComputationResult(
        computation=COMPUTATION_VAT,
        applicable=over,
        amount=None,
        working=working,
        inputs={"turnover": turnover, "period": period, "threshold": threshold,
                "limb_tested": period, "limb_untested": None if over else other},
        note=("over the VAT threshold on the limb tested" if over else
              f"below the {period} limb; {other} limb untested and stated conditionally"),
        # ⚠️ DECLARED ONLY ON THE `over` BRANCH, AND THE ASYMMETRY IS DELIBERATE. The
        # over branch leads "Ndiyo, unatakiwa kujisajili VAT" — a clean prefix the
        # resolver can re-lead. The below branch opens "Kwa upande wa {window}: hapana,
        # …" with the particle EMBEDDED mid-sentence, so re-leading it would produce two
        # polarity markers in one sentence. A verdict whose particle is not a prefix is
        # out of this resolver's scope and says so rather than being mis-declared.
        lead_claim=(premise.OBLIGATION_APPLIES, True) if over else None,
    )


def vat_registration_any_period(turnover) -> ComputationResult:
    """The verdict when NO period is stated and the figure is at or above the LARGER threshold (v21 PC2, eval_318): 12 months -> over 200M, six consecutive months -> over 100M, so both readings give the same answer and the period need
    not be asked for. Below the 12-month threshold the readings differ, and the caller asks."""
    turnover = Decimal(turnover)
    if turnover < VAT_ANNUAL:
        raise ValueError("vat_registration_any_period: below the 12-month threshold the verdict depends on the period; ask for it")
    return ComputationResult(
        computation=COMPUTATION_VAT, applicable=True, amount=None,
        working=(f"Ndiyo, unatakiwa kujisajili VAT. Mauzo ya {tzs(turnover)} yamefikia au kuzidi vizingiti vyote viwili: {tzs(VAT_ANNUAL)} kwa miezi 12 na {tzs(VAT_SIX_MONTH)} kwa miezi 6 mfululizo, "
                 f"hivyo usajili ni wa LAZIMA iwe kiasi hicho ni cha miezi 12 au cha miezi 6. Hatua ya kwanza ni kuomba usajili wa VAT TRA. {_CONFIRM}"),
        inputs={"turnover": turnover, "period": None, "threshold_annual": VAT_ANNUAL, "threshold_six_month": VAT_SIX_MONTH, "limb_untested": None},
        note="over both VAT limbs, so the unstated period cannot change the verdict", lead_claim=(premise.OBLIGATION_APPLIES, True))


def vat_registration_both_limbs(annual_turnover, six_month_turnover) -> ComputationResult:
    """Is VAT registration compulsory, when the trader STATES BOTH an annual and a six-month turnover (founder-approved 2026-11-17; eval_333 / eval_353).

    Each figure is tested against its OWN limb (12 months vs TZS 200,000,000, six consecutive months vs TZS 100,000,000, both INCLUSIVE as `vat_registration`). One limb crossing is sufficient (the Act's
    'OR'), so crossing either gives the compulsory verdict and the other limb is moot; crossing neither gives the 'no' on BOTH limbs, which needs no untested-limb conditional because neither limb is untested.
    The caller guarantees each figure carries its own period cue (routing.turnover_pair_with_periods). Nothing is annualised or inferred.
    """
    a, s = Decimal(annual_turnover), Decimal(six_month_turnover)
    over_a, over_s = a >= VAT_ANNUAL, s >= VAT_SIX_MONTH
    if over_a or over_s:
        if over_a and over_s:
            body = (f"Vigezo vyote viwili vimefikiwa: mauzo ya {tzs(a)} kwa miezi 12 (kizingiti {tzs(VAT_ANNUAL)}) na ya {tzs(s)} kwa miezi 6 mfululizo (kizingiti {tzs(VAT_SIX_MONTH)}).")
        elif over_a:
            body = (f"Kigezo cha miezi 12 kimefikiwa: {tzs(a)} dhidi ya kizingiti cha {tzs(VAT_ANNUAL)}. Cha miezi 6 ({tzs(s)}) bado hakijafikia {tzs(VAT_SIX_MONTH)}, lakini kigezo kimoja tu kinatosha kulazimisha usajili.")
        else:
            body = (f"Ingawa kigezo cha miezi 12 ({tzs(a)}) hakijafikia {tzs(VAT_ANNUAL)}, kigezo cha miezi 6 mfululizo kimefikiwa: {tzs(s)} dhidi ya kizingiti cha {tzs(VAT_SIX_MONTH)}. Kigezo kimoja tu kinatosha kulazimisha usajili.")
        working = f"Ndiyo, unatakiwa kujisajili VAT. {body} Hatua ya kwanza ni kuomba usajili wa VAT TRA. {_CONFIRM}"
    else:
        working = (f"Hapana, bado hulazimiki kwa vigezo vyote viwili: mauzo ya miezi 12 ({tzs(a)}) yako chini ya {tzs(VAT_ANNUAL)}, na ya miezi 6 mfululizo ({tzs(s)}) yako chini ya {tzs(VAT_SIX_MONTH)}. "
                   f"Ukivuka kimojawapo, ndipo usajili wa VAT unakuwa wa lazima. {_CONFIRM}")
    over = over_a or over_s
    return ComputationResult(
        computation=COMPUTATION_VAT,
        applicable=over,
        amount=None,
        working=working,
        inputs={"turnover_annual": a, "turnover_six_month": s, "limbs_tested": [ANNUAL, SIX_MONTH], "threshold_annual": VAT_ANNUAL, "threshold_six_month": VAT_SIX_MONTH, "limb_untested": None},
        note=("over the VAT threshold on at least one stated limb" if over else "below BOTH VAT limbs, each tested against its own stated figure"),
        lead_claim=(premise.OBLIGATION_APPLIES, True) if over else None,
    )


def vat_registration_monthly_average(monthly) -> ComputationResult:
    """VAT registration from an AVERAGE MONTHLY turnover the trader STATES ("wastani wa milioni 18 kila mwezi") -- founder-approved 2026-11-17, a NARROWED reversal of the "never annualise" rule above.

    The module docstring's rule (a monthly figure is a rate and is never annualised) stands for a bare monthly figure ("milioni 25 kila mwezi"), which may be one month, a peak or a
    guess. It is reversed ONLY for an explicitly stated AVERAGE ("wastani wa ... kila mwezi"), where the trader has already smoothed the seasonality: X x 12 is compared with the
    12-month threshold and the working SHOWS the multiplication and states the assumption. A uniform monthly rate crosses both limbs together (6X >= 100M exactly when 12X >= 200M),
    so one comparison settles both and no conditional is needed. The caller guarantees the period is not ambiguous (no competing annual / six-month cue near the figure).
    `inputs.annualised` is True so a reader of the result can see this was derived, not stated.
    """
    monthly = Decimal(monthly)
    annual = monthly * 12
    over = annual >= VAT_ANNUAL                      # INCLUSIVE, as vat_registration (the boundary figure is liable)
    arithmetic = f"{tzs(monthly)} kila mwezi kwa wastani, yaani {tzs(monthly)} × 12 = {tzs(annual)} kwa miezi 12"
    assumption = ("Hii inadhani wastani huo unadumu miezi 12; mauzo halisi ya miezi 12 (au ya miezi 6 mfululizo) ndiyo yanayoamua.")
    if over:
        working = (f"Ndiyo, unatakiwa kujisajili VAT. Mauzo yako ya {arithmetic}, yamefikia au kuzidi kizingiti cha {tzs(VAT_ANNUAL)}, hivyo usajili ni wa LAZIMA. "
                   f"{assumption} Hatua ya kwanza ni kuomba usajili wa VAT TRA. {_CONFIRM}")
    else:
        working = (f"Kwa wastani huo, hapana: mauzo yako ya {arithmetic}, hayajafikia kizingiti cha {tzs(VAT_ANNUAL)} (wala {tzs(VAT_SIX_MONTH)} katika miezi 6: {tzs(monthly * 6)}). "
                   f"LAKINI hii ni makadirio ya wastani: usajili wa VAT ni wa lazima IKIWA mauzo halisi yatafikia {tzs(VAT_ANNUAL)} katika miezi 12, AU {tzs(VAT_SIX_MONTH)} katika miezi 6 mfululizo. "
                   f"Niambie jumla halisi ya mauzo yako nami nitathibitisha. {_CONFIRM}")
    return ComputationResult(
        computation=COMPUTATION_VAT,
        applicable=over,
        amount=None,
        working=working,
        inputs={"monthly_average": monthly, "annualised": True, "turnover": annual, "period": ANNUAL, "threshold": VAT_ANNUAL, "limb_tested": ANNUAL, "limb_untested": None},
        note=("over the VAT threshold on an annualised STATED monthly average" if over else "below the VAT threshold on an annualised STATED monthly average; actual turnover decides"),
        lead_claim=(premise.OBLIGATION_APPLIES, True) if over else None,
    )


EFD_ANNUAL = Decimal(11_000_000)
# 2026-12-08 (founder; R28 reversal of 2026-12-07, item 3): TRA's own current guidance (EFD/VFD page, E-Fiscal Devices page, Taxes and Duties at a Glance 2025/26) sets the line, so the constant is back, and it is
# the REGULATOR'S PUBLISHED figure, not a statutory one: the Act (s.44) and GN 101/2016 carry no figure and the Commissioner General's s.44(2) list is unlocated. See locked fact efd_threshold_tzs_11m.
_EFD_GROUPS = ("vipuri, vifaa vya ujenzi, vituo vya mafuta, maduka ya dawa, baa na migahawa")


def efd_required(vat_registered: bool = False, turnover=None, listed_group: bool = False) -> ComputationResult:
    """Does this business need an EFD machine? The rule is TRA's published one (locked facts efd_threshold_tzs_11m / efd_not_every_business):

      VAT-registered .......................... EFD, always
      not VAT-registered, annual turnover >= TZS 11,000,000 (INCLUSIVE, the stricter reading, R2) .. EFD
      not VAT-registered, in a TRA-listed sector or prime area ............ EFD, whatever the turnover
      anyone else (not VAT, not listed, below 11,000,000) ................. a manual receipt in duplicate copy

    `turnover` is an ANNUAL figure the trader STATED (the caller never passes a monthly rate or an inferred one); `listed_group` is True when the question names a listed sector. NEVER GUESS: when the inputs
    do not settle the verdict (a figure below the line with the sector unknown, or nothing stated) the result is a CONDITIONAL statement of the whole rule, `applicable` False, no lead claim, and it never
    says "no EFD" or "manual receipt" for a trader who might be in a listed group."""
    if vat_registered:
        working = ("Ndiyo, unatakiwa kutumia mashine ya EFD. Aliyesajiliwa VAT anatumia EFD kila mara, bila kujali kiasi cha mauzo. " + _CONFIRM)
        ground, applicable = "vat_registered", True
    elif listed_group:
        working = ("Ndiyo, unatakiwa kutumia mashine ya EFD. TRA imeorodhesha biashara za aina yako kutumia EFD (" + _EFD_GROUPS + "), hata kama mauzo ni chini ya "
                   + tzs(EFD_ANNUAL) + ". " + _CONFIRM)
        ground, applicable = "listed_group", True
    elif turnover is not None and Decimal(turnover) >= EFD_ANNUAL:
        working = (f"Ndiyo, unatakiwa kutumia mashine ya EFD. Asiyesajiliwa VAT anatumia EFD mauzo ya mwaka yakiwa {tzs(EFD_ANNUAL)} au zaidi; mauzo yako ya {tzs(turnover)} yamefikia kiwango hicho. " + _CONFIRM)
        ground, applicable = "turnover_at_or_above_line", True
    elif turnover is not None:
        working = (f"Inategemea. Mauzo yako ya {tzs(turnover)} kwa mwaka yako chini ya {tzs(EFD_ANNUAL)}, lakini aliyesajiliwa VAT anatumia EFD kila mara, na TRA pia imeorodhesha kutumia EFD biashara za sekta teule ("
                   + _EFD_GROUPS + ") na za maeneo ya kati kulingana na kodi ya pango. Kama hupo kwenye kundi lolote kati ya hayo, unatoa risiti ya mkono yenye nakala. " + _CONFIRM)
        ground, applicable = "below_line_group_unknown", False
    else:
        working = ("Inategemea. Aliyesajiliwa VAT anatumia EFD kila mara. Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwaka ni " + tzs(EFD_ANNUAL) + " au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA ("
                   + _EFD_GROUPS + "). Wengine wanatoa risiti ya mkono yenye nakala. Niambie mauzo yako ya mwaka na aina ya biashara nami nitathibitisha. " + _CONFIRM)
        ground, applicable = "rule_statement", False

    return ComputationResult(
        computation=COMPUTATION_EFD, applicable=applicable, amount=None, working=working,
        inputs={"vat_registered": vat_registered, "turnover": None if turnover is None else Decimal(turnover), "listed_group": listed_group, "ground": ground},
        lead_claim=(premise.OBLIGATION_APPLIES, True) if applicable else None,
        note=("EFD required (TRA's published rule: VAT-registered always; otherwise TZS 11,000,000 or more of annual turnover, or a TRA-listed sector or prime area). Not settled by the inputs -> a conditional statement of the whole rule; "
              "a manual receipt in duplicate is stated only for the leftover group (not VAT, not listed, below the line)."),
    )
