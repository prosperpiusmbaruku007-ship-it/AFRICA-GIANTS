"""Builds docs/v19_index_coverage_matrix.md (round v19, index growth by topic).

Inputs (all allowed by the 2026-12-15 separation rules): the prospective served index
(`precompute_rag_embeddings.build_fact_texts()` = the 224 served rows + the held, approved
package), docs/chike_coverage_grid.md figures (copied below, labelled), and the law named per
cell. NO eval result, sealed item, diagnosis, judge400, holdout, conversation suite or valid
split is read here (see eval/sealed_v19/ACCESS_LOG.md, 2026-12-15 entry).

Cell status:  C covered | P partial (a row exists, a named sub-part is missing) | E empty |
              O open (cannot say whether the law has a rule until the instrument is read) | N not applicable.
Every E/O/P cell must carry `grid:` and `law:` justification (asserted below).
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import precompute_rag_embeddings as p  # noqa: E402  (script-style module, no side effects on import)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'v19_index_coverage_matrix.md')

texts, keys, _dropped = p.build_fact_texts()
ROWS = [{'row': i, 'key': k, 'text': t} for i, (k, t) in enumerate(zip(keys, texts))]


def english_key(r):
    head = r['text'].split(':')[0].strip().lower()
    return head == r['key'].lower().replace('_', ' ')


# grid: topic x ask_type understand-row counts (docs/chike_coverage_grid.md, "Topic x ask_type")
GRID = {
    'sdl': dict(rate=288, deadline=126, who_pays=69, penalty=81, threshold=440, how=24, other=75),
    'paye': dict(rate=815, deadline=162, who_pays=54, penalty=99, threshold=23, how=13, other=93),
    'nssf': dict(rate=474, deadline=132, who_pays=75, penalty=119, threshold=13, how=4, other=67),
    'wcf': dict(rate=576, deadline=176, who_pays=58, penalty=48, threshold=8, how=37, other=70),
    'vat': dict(rate=149, deadline=110, who_pays=39, penalty=41, threshold=266, how=6, other=62),
    'efd': dict(rate=7, deadline=2, who_pays=4, penalty=14, threshold=20, how=9, other=45),
    'minimum_wage': dict(rate=58, deadline=5, who_pays=10, penalty=2, threshold=3, how=3, other=31),
    'employment_terms': dict(rate=21, deadline=4, who_pays=4, penalty=4, threshold=127, how=4, other=29),
    'company_registration': dict(rate=23, deadline=25, who_pays=4, penalty=12, threshold=12, how=17, other=15),
    'tax_administration': dict(rate=4, deadline=68, who_pays=2, penalty=22, threshold=5, how=40, other=65),
    'income_tax': dict(rate=42, deadline=22, who_pays=8, penalty=8, threshold=13, how=5, other=18),
    'withholding_tax': dict(rate=39, deadline=8, who_pays=7, penalty=7, threshold=8, how=2, other=9),
    'business_licence_levies': dict(rate=9, deadline=14, who_pays=0, penalty=8, threshold=10, how=6, other=11),
    'non_citizen_rules': dict(rate=4, deadline=8, who_pays=4, penalty=29, threshold=18, how=9, other=44),
    'osha': dict(rate=2, deadline=13, who_pays=1, penalty=10, threshold=21, how=10, other=16),
    'trademarks_ip': dict(rate=6, deadline=8, who_pays=1, penalty=0, threshold=0, how=6, other=10),
}
GRID_THIN = {  # the grid's own list of thin topic x ask cells (<3 understand rows)
    ('efd', 'deadline'), ('minimum_wage', 'penalty'), ('tax_administration', 'who_pays'),
    ('withholding_tax', 'how'), ('business_licence_levies', 'who_pays'), ('osha', 'rate'),
    ('osha', 'who_pays'), ('trademarks_ip', 'who_pays'), ('trademarks_ip', 'penalty'),
    ('trademarks_ip', 'threshold'),
}


def g(topic, ask):
    n = GRID[topic][ask]
    return f"grid: {topic} x {ask} = {n} understand rows" + (" (named THIN in the grid)" if (topic, ask) in GRID_THIN else "")


NEEDS = [
    ('REG', 'registration / who must'), ('RATE', 'rate / amount'), ('THR', 'threshold'),
    ('DL', 'deadline'), ('HOW', 'how / where to pay, file, apply'), ('PEN', 'penalty'),
    ('EXM', 'exemptions'), ('DOC', 'documents / records'), ('PAYS', 'who pays'),
    ('RGT', 'employee rights'),
]

# Each topic: list of (need_code, label, status, [rows], note). Extras use codes X1, X2...
T = {}

T['paye'] = ('PAYE', [
    ('REG', 'Employer registers as withholding agent', 'P', [195, 230],
     "TIN duty is stated (rows 195, 230); the employer's separate duty to withhold and register for PAYE is not. " + g('paye', 'who_pays') + "; law: Income Tax Act Cap.332 R.E.2023 employment-income withholding provisions + Tax Administration Act Cap.438 R.E.2023 registration (both cached, editions declared)."),
    ('RATE', 'Bands and rates', 'C', [0, 42, 43, 64, 163, 222], ''),
    ('THR', 'Tax-free band', 'C', [2, 42, 64], ''),
    ('DL', 'Remit by; annual certificate by', 'C', [182, 3], ''),
    ('HOW', 'How to pay / file PAYE (channel, return)', 'E', [],
     "No row names a payment channel or return system (term search 'control number|ITax|portal|mtandao' hits rows 68, 79, 81, 108, none of which is a PAYE payment channel). " + g('paye', 'how') + " against 815 rate rows; law: Tax Administration Act Cap.438 R.E.2023 payment and return provisions; GN 101/2016 as amended by GN 352J/2025 (cached); TRA payment page `tra/tra_ulipaji_kodi_sw.html` is cached but edition UNDECLARED, to declare first."),
    ('PEN', 'Late payment penalty', 'C', [1, 205], ''),
    ('EXM', 'Employment payments exempt from PAYE', 'E', [],
     "Row 219 states the taxed base only; no row says what is excluded. " + g('paye', 'other') + "; law: Income Tax Act Cap.332 R.E.2023 employment-income and exempt-amount provisions, Finance Acts 2024, 2025, 2026 read forward (R29)."),
    ('DOC', 'Annual certificate; no P45', 'C', [3, 4], ''),
    ('PAYS', 'Employer withholds and remits', 'C', [182, 219], ''),
    ('RGT', 'Employee rights', 'N', [], "PAYE has no employee-rights limb beyond the annual certificate (row 3)."),
    ('X1', 'Benefits in kind (housing, vehicle, loan): how valued for PAYE', 'E', [],
     "Rows 216, 219 say benefits are taxable but state no valuation. grid: no separate count; law: Income Tax Act Cap.332 R.E.2023 employment-benefit valuation provisions (cached; section numbers to be read in step 2)."),
])

T['sdl'] = ('SDL', [
    ('REG', 'Who must pay SDL', 'C', [7, 214], ''),
    ('RATE', 'Rate and example', 'C', [5, 164], ''),
    ('THR', '10-employee threshold', 'C', [7], ''),
    ('DL', 'Due on the 7th; deemed month', 'C', [96, 220], ''),
    ('HOW', 'How to pay SDL', 'P', [108],
     "Row 108 says the return goes through IDRAS and the form name is unverified; no payment channel. " + g('sdl', 'how') + "; law: Vocational Education and Training Act Cap.82 R.E.2023 levy collection provisions (cached) + TAA payment provisions; TRA SDL page captured 2026-11-23 (cached, declared)."),
    ('PEN', 'Late SDL penalty / interest', 'E', [],
     "No row states the consequence of paying SDL late. " + g('sdl', 'penalty') + " (81 rows teach the question, none of the 8 SDL index rows answers it); law: Cap.82 R.E.2023 levy provisions + TAA Cap.438 R.E.2023 penalty and interest provisions (cached)."),
    ('EXM', 'Employers not charged', 'C', [172], ''),
    ('DOC', 'Payroll records', 'C', [203, 164], ''),
    ('PAYS', 'Employer only', 'C', [8, 5, 89, 216], ''),
    ('RGT', 'Employee rights', 'N', [], 'SDL is an employer levy with no employee entitlement.'),
])

T['nssf'] = ('NSSF', [
    ('REG', 'Employer / member registration', 'C', [84, 229], ''),
    ('RATE', 'Contribution rate and split', 'C', [9, 10, 78, 165], ''),
    ('THR', 'Employer-size threshold', 'N', [229], 'No size threshold: every covered employer contributes (scope row 229).'),
    ('DL', 'Pay within one month; registration; retirement notices', 'C', [63, 84, 154, 155], ''),
    ('HOW', 'How to register and pay (portal, control number, forms)', 'E', [],
     "Row 10 gives only the website. " + g('nssf', 'how') + " (thinnest NSSF ask); law: NSSF Act Cap.50 R.E.2023 registration and payment-of-contributions provisions (cached, edition asserted); `nssf/nssf_go_registration.html` captured and declared."),
    ('PEN', 'Late payment, fines', 'C', [11, 147, 148, 157, 158], ''),
    ('EXM', 'Who is not covered', 'C', [229], ''),
    ('DOC', 'Contribution returns, receipts, member number', 'E', [],
     "No row says what an employer files or keeps for NSSF. grid: no separate count; law: Cap.50 R.E.2023 returns and records provisions (cached)."),
    ('PAYS', 'Employer 10 + employee 10', 'C', [9, 10], ''),
    ('RGT', 'Retirement pension', 'C', [12, 149, 154, 155, 156], ''),
    ('X1', 'Maternity benefit', 'C', [151, 152, 153], ''),
    ('X2', 'Invalidity pension, survivors pension, retirement lump sum, early retirement', 'E', [],
     "Only retirement and maternity are in the index. " + g('nssf', 'other') + "; law: Cap.50 R.E.2023 Part V Benefits (classes of benefits, invalidity pension, survivors pension, retirement special lump sum, early retirement; visible in the Act's arrangement of sections)."),
    ('X3', 'How a member claims a benefit; what to do if refused', 'E', [],
     "grid: not counted separately; law: Cap.50 R.E.2023 Part IX 'Determination of claims to benefit and liability for contributions' (Director General's decision)."),
    ('X4', 'NSSF health insurance qualifying months', 'O', [150],
     "Row 150 records 'not settleable from Cap.50'. law: needs a primary instrument for NSSF health benefits; OPEN, do not state a figure."),
])

T['wcf'] = ('WCF', [
    ('REG', 'Employer registration', 'C', [45, 66, 68], ''),
    ('RATE', 'Rate and base', 'C', [67, 221], ''),
    ('THR', 'No minimum employer size', 'C', [66], ''),
    ('DL', 'Register in 30 days; report accident / disease', 'C', [45, 46, 51, 52], ''),
    ('HOW', 'How to register, pay, file the annual return', 'P', [51, 52],
     "Reporting steps are stated; registration and payment steps are not. " + g('wcf', 'how') + "; law: Workers Compensation Act Cap.263 R.E.2023 registration and contribution provisions; GN 185/2016 as amended by GN 668/2021 (cached); `wcf/wcf_contribution_2026_11_24.html` captured and declared."),
    ('PEN', 'Failure to register, pay or report', 'E', [],
     "No row states a WCF penalty. " + g('wcf', 'penalty') + "; law: Cap.263 R.E.2023 Part XII (penalties, false statements, compounding of offences) and the Regulations."),
    ('EXM', 'Any employer or employee class excluded', 'O', [],
     "Cannot say whether the Act excludes any class until its application provision is read. grid: not counted; law: Cap.263 R.E.2023 Part I application provisions."),
    ('DOC', 'Notification forms, employer records', 'E', [],
     "grid: not counted; law: GN 185/2016 (reporting forms in its schedules) and Cap.263 records provisions."),
    ('PAYS', 'Employer only', 'C', [67, 68], ''),
    ('RGT', 'What an injured or sick employee, or the family, receives', 'E', [],
     "Row 51 covers the reporting duty only. " + g('wcf', 'other') + "; law: Cap.263 R.E.2023 Part IV (right to compensation), Part V (disablement compensation, dependants' grants, funeral grants), Part VII (medical aid and rehabilitation)."),
    ('X1', 'Claim deadline and how to appeal a decision', 'E', [],
     "grid: not counted; law: Cap.263 R.E.2023 Part VIII (disputes settlement: review by the Director-General, appeal) and GN 185/2016 claim provisions (the 12-month claim limit is a locked fact, not in the index)."),
])

T['vat'] = ('VAT', [
    ('REG', 'Who must register; voluntary', 'C', [15, 104, 105, 199, 206, 62], ''),
    ('RATE', 'Standard, zero-rated, reduced', 'C', [13, 14, 16, 17, 224], ''),
    ('THR', 'Registration thresholds', 'C', [15, 104, 105, 71], ''),
    ('DL', 'Return, withholding, refund, certificate', 'C', [107, 61, 106, 80, 201], ''),
    ('HOW', 'How to register, file and pay VAT', 'E', [],
     "No row explains the channel or steps. " + g('vat', 'how') + "; law: VAT Act Cap.148 R.E.2023 registration and return provisions; GN 225/2015 as amended (GN 608/2018, GN 714/2021, GN 448Y/2023, GN 352K/2025, all cached); TRA VAT page captured 2026-11-16 (declared)."),
    ('PEN', 'Late registration, late return', 'C', [62, 205], ''),
    ('EXM', 'Exempt supplies', 'C', [217, 218, 223, 225, 226, 227, 228, 253], ''),
    ('DOC', 'Tax invoice contents and record rules', 'E', [],
     "No row says what a VAT invoice must show. " + g('vat', 'other') + "; law: VAT Act Cap.148 R.E.2023 tax-invoice provisions + GN 225/2015 (cached)."),
    ('PAYS', 'Charged to customer, collected by registered trader', 'C', [13, 90], ''),
    ('RGT', 'Employee rights', 'N', [], 'VAT has no employee-rights limb.'),
    ('X1', 'Input VAT claim', 'C', [90, 204], ''),
    ('X2', 'VAT refund', 'C', [200, 201], ''),
    ('X3', 'Cancelling VAT registration when turnover falls', 'E', [],
     "grid: not counted; law: VAT Act Cap.148 R.E.2023 cancellation-of-registration provisions + GN 225/2015 (cached)."),
    ('X4', 'VAT on digital services and non-resident suppliers', 'O', [],
     "Row 13 notes only the 16% B2C e-payment provision. law: VAT Act as amended by Finance Acts 2024-2026 (cached); read forward before any statement."),
])

T['efd'] = ('EFD', [
    ('REG', 'Who must use a device', 'C', [57, 58], ''),
    ('RATE', 'Rate', 'N', [], 'No statutory rate; device prices are set by suppliers.'),
    ('THR', 'Turnover test and listed sectors', 'C', [57, 58, 59], ''),
    ('DL', 'When to issue a receipt; daily or monthly device reports', 'E', [],
     "Row 59 says a receipt for any amount; no row gives the timing or reporting duty. " + g('efd', 'deadline') + "; law: Tax Administration Act Cap.438 R.E.2023 EFD provisions and GN 101/2016 as amended by GN 352J/2025 (cached); TRA EFD pages captured 2026-12-07 (declared)."),
    ('HOW', 'How to get a device (approved suppliers, registration)', 'P', [85, 57],
     "Row 85 verifies a supplier; the steps to obtain and register a device are not stated. " + g('efd', 'how') + "; law: TRA EFD and EFD/VFD suppliers pages captured 2026-12-07 (declared)."),
    ('PEN', 'Penalty amounts', 'P', [95],
     "Row 95 lists the powers (warning, fine, suspension, closure) but no amount. " + g('efd', 'penalty') + "; law: TAA Cap.438 R.E.2023 and GN 352J/2025 penalty provisions (cached)."),
    ('EXM', 'Classes exempted', 'C', [58], ''),
    ('DOC', 'What a valid EFD receipt shows; customer duty to take it', 'E', [],
     "grid: " + str(GRID['efd']['other']) + " 'other' understand rows; law: TRA EFD page and 'tra_efd_ukweli.html'/'tra_efd_makosa.html' (cached, editions UNDECLARED, to declare)."),
    ('PAYS', 'Who pays', 'N', [], 'No payment limb.'),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
    ('X1', 'Virtual fiscal devices (VFD)', 'O', [],
     "law: TRA EFD/VFD suppliers page captured 2026-12-07; whether VFD substitutes for an EFD for small traders is unread."),
])

T['minimum_wage'] = ('Minimum wage (GN 605A)', [
    ('REG', 'Who the Order covers; issuer', 'C', [73, 211], ''),
    ('RATE', 'Rates by sector, range', 'C', [74, 75, 194, 24, 47], ''),
    ('THR', 'Threshold', 'N', [], 'A wage floor has no threshold.'),
    ('DL', 'Effective date', 'C', [23, 72], ''),
    ('HOW', 'Where to complain about underpayment; how enforced', 'E', [],
     g('minimum_wage', 'how') + "; law: Labour Institutions Act Cap.300 (cached, but only the 30 Nov 2019 print, Act 3 of 2020 not applied: edition problem to solve first) and GN 605A (cached, edition asserted)."),
    ('PEN', 'Penalty for paying below the Order', 'E', [],
     "No row states one. " + g('minimum_wage', 'penalty') + "; law: Cap.300 offences for breach of a wage order (edition caveat above) and ELRA Cap.366 (cached, 14 Mar 2025 print)."),
    ('EXM', 'Whether an employer can be exempted', 'O', [],
     "law: GN 605A text must be read for any exemption provision; no claim made here."),
    ('DOC', 'Written particulars incl. wage', 'C', [183, 184], ''),
    ('PAYS', 'Who pays', 'N', [], 'Employer by definition.'),
    ('RGT', 'Daily, hourly, weekly equivalents for casual workers', 'P', [74, 194],
     "Index gives monthly rates only. " + g('minimum_wage', 'rate') + "; law: GN 605A Second Schedule carries hourly, daily, weekly, fortnightly and monthly rates (read directly 2026-11-17 per CLAUDE.md Section 11)."),
])

T['employment_terms'] = ('Employment terms (ELRA)', [
    ('REG', 'Who ELRA covers', 'C', [231], ''),
    ('RATE', 'Overtime, severance, leave pay', 'C', [186, 188, 190, 193, 212], ''),
    ('THR', 'Hours, six-month rules', 'C', [189, 236, 237], ''),
    ('DL', 'Notice, leave durations', 'C', [185, 187, 190, 192], ''),
    ('HOW', 'How to dispute a dismissal (where, within how many days)', 'E', [],
     "Term search 'CMA|Tume ya Usuluhishi' = 0 rows. " + g('employment_terms', 'how') + "; law: ELRA Cap.366 (cached, 14 Mar 2025 print) dispute-resolution provisions and Labour Institutions Act Cap.300 (Commission for Mediation and Arbitration; edition caveat)."),
    ('PEN', 'Employer offences', 'P', [193],
     "Compensation for unfair termination is stated; offences and fines are not. " + g('employment_terms', 'penalty') + "; law: ELRA Cap.366 offences provisions."),
    ('EXM', 'Who is excluded', 'C', [231], ''),
    ('DOC', 'Written particulars', 'P', [183, 184],
     "Particulars are covered; certificate of service and wage statement are not (term search 0 rows). grid: not counted; law: ELRA Cap.366 (cached) provisions on certificate of service and statement of earnings, to be read."),
    ('PAYS', 'Who pays', 'N', [], 'Employer by definition.'),
    ('RGT', 'Leave and family rights', 'C', [187, 190, 191, 192, 232, 233, 234, 235], ''),
    ('X1', 'Fair reason and procedure for termination (hearing)', 'E', [],
     "Row 186 mentions procedure in passing only. " + g('employment_terms', 'other') + "; law: ELRA Cap.366 termination provisions and the Code of Good Practice Rules (Rules not cached: OPEN source)."),
    ('X2', 'Types of contract (fixed term, open, specific task) and probation', 'E', [],
     "Term search 'fixed-term|probation' = 0 relevant rows. law: ELRA Cap.366 contract provisions (cached); probation rules may sit in the Code of Good Practice Rules (not cached)."),
    ('X3', 'Retrenchment (redundancy) procedure', 'E', [],
     "Term search 'retrench' = 0 rows. law: ELRA Cap.366 operational-requirements termination provisions (cached)."),
    ('X4', 'Minimum age for work (child labour)', 'E', [],
     "Term search 'child labour|miaka 14' = 0 rows. law: ELRA Cap.366 prohibition on employing children (cached); age figure to be read, not assumed."),
    ('X5', 'Repatriation / transport on termination', 'O', [],
     "law: ELRA Cap.366 (cached): whether it applies to an SME employee recruited from elsewhere must be read before any statement."),
])

T['company_registration'] = ('Company and business-name registration (BRELA)', [
    ('REG', 'Business name vs company; partners, directors, shareholders', 'C', [82, 81, 111, 112, 121], ''),
    ('RATE', 'Fees', 'C', [97, 98, 99, 100, 101, 116, 170, 179, 180], ''),
    ('THR', 'Minimum share capital', 'O', [],
     "Row 179 prices capital bands but no row says whether a minimum exists. " + g('company_registration', 'threshold') + "; law: Companies Act Cap.212 R.E.2023 (cached) incorporation provisions, to read."),
    ('DL', 'Annual return; certificate time; share transfer; striking off', 'C', [213, 113, 39, 44], ''),
    ('HOW', 'Registration steps (ORS portal)', 'E', [],
     "Rows 79 and 81 say steps must be verified at brela.go.tz. " + g('company_registration', 'how') + "; law: BRELA service pages captured 2026-12-07 (declared) and `brela_hatua_10.html` (UNDECLARED), Companies Act Cap.212 R.E.2023, Business Names Registration Act (not cached: OPEN source)."),
    ('PEN', 'Late filing, beneficial-owner, striking off', 'C', [99, 170, 115, 44], ''),
    ('EXM', 'Exemptions', 'N', [], 'No exemption limb at registration.'),
    ('DOC', 'Documents to register a company or business name', 'P', [81],
     "Row 81 lists partnership documents only. " + g('company_registration', 'other') + "; law: Companies Act Cap.212 R.E.2023 incorporation requirements; BRELA services pages (declared)."),
    ('PAYS', 'Who pays', 'N', [], 'Applicant by definition.'),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
    ('X1', 'Notifying changes (directors, address, share capital)', 'E', [],
     "No row. grid: not counted; law: Companies Act Cap.212 R.E.2023 return and notification provisions (cached)."),
    ('X2', 'Beneficial-ownership duty (who, when)', 'P', [115],
     "Row 115 states the maximum penalty only. law: Companies Act Cap.212 R.E.2023 beneficial-ownership provisions as amended; Finance Acts read forward."),
])

T['tax_administration'] = ('Tax administration (TRA)', [
    ('REG', 'TIN', 'C', [195, 230], ''),
    ('RATE', 'Rate', 'N', [], 'No rate limb.'),
    ('THR', 'Threshold', 'N', [], 'No threshold limb.'),
    ('DL', 'Objection, appeal, TIN', 'C', [28, 29, 30, 31, 195], ''),
    ('HOW', 'How to pay any tax (control number, bank, mobile money) and file (portal)', 'E', [],
     "No row (the payment-channel search matches no row about paying TRA). " + g('tax_administration', 'how') + " understand rows teach it; law: TAA Cap.438 R.E.2023 payment and return provisions; GN 352J/2025 (cached); TRA payment page cached, edition UNDECLARED."),
    ('PEN', 'Late return penalty', 'P', [205, 1],
     "Penalties covered; interest on unpaid tax is not (term search 'riba|interest' = 0 rows). " + g('tax_administration', 'penalty') + "; law: TAA Cap.438 R.E.2023 interest provision (cached; Finance Acts read forward)."),
    ('EXM', 'Exemptions', 'N', [], 'No exemption limb.'),
    ('DOC', 'Record keeping', 'C', [203], ''),
    ('PAYS', 'Who pays', 'N', [], 'Per-tax; see each topic. ' + g('tax_administration', 'who_pays') + '.'),
    ('RGT', 'Taxpayer rights', 'C', [28, 29, 30, 31], ''),
    ('X1', 'Tax clearance certificate (how to get one)', 'E', [],
     "Rows 39 and 240 only mention it is required. grid: not counted; law: TAA Cap.438 R.E.2023 (cached) provision on tax clearance, to be located."),
    ('X2', 'Paying in instalments / extension of time', 'E', [],
     "grid: not counted; law: TAA Cap.438 R.E.2023 payment-extension provisions (cached)."),
    ('X3', 'Tax audit and assessment: what notice, what to do', 'E', [],
     "grid: " + str(GRID['tax_administration']['other']) + " 'other' understand rows; law: TAA Cap.438 R.E.2023 assessment and audit provisions (cached)."),
])

T['income_tax'] = ('Income tax (business and individual)', [
    ('REG', 'Who is taxed on presumptive, individual, corporate basis', 'C', [167, 168, 169, 196, 209], ''),
    ('RATE', 'Corporate, DSE, AMT, presumptive', 'C', [36, 54, 27, 167, 212], ''),
    ('THR', 'Presumptive ceiling, instalment', 'C', [168, 167, 26], ''),
    ('DL', 'Provisional instalments; returns', 'C', [26, 196, 209], ''),
    ('HOW', 'How to file and pay (incl. when a presumptive taxpayer pays)', 'E', [],
     "Row 167 gives bands and a start-up relief but no payment timing or channel (term search 'robo|quarter' = 0). " + g('income_tax', 'how') + "; law: ITA Cap.332 R.E.2023 presumptive-tax payment provisions as replaced by Finance Acts 2022 and 2026 (cached); TRA individuals page captured 2026-12-04 (declared)."),
    ('PEN', 'Late return', 'P', [205],
     "General late-return penalty only. " + g('income_tax', 'penalty') + "; law: ITA Cap.332 R.E.2023 and TAA Cap.438 R.E.2023 (cached)."),
    ('EXM', 'Income exempt from tax', 'E', [],
     "No row. " + g('income_tax', 'other') + "; law: ITA Cap.332 R.E.2023 exempt-amount provisions, read forward through Finance Acts 2024-2026."),
    ('DOC', 'Records, bookkeeping effect on presumptive', 'C', [203, 167], ''),
    ('PAYS', 'Who pays', 'N', [], 'Taxpayer by definition.'),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
    ('X1', 'Deductible business expenses', 'E', [],
     "Term search 'deductible|allowable' hits row 78 only (NSSF). law: ITA Cap.332 R.E.2023 deduction provisions (cached); the most common SME income-tax question after rate."),
    ('X2', 'Capital allowances (depreciation) on equipment', 'E', [],
     "grid: not counted; law: ITA Cap.332 R.E.2023 depreciation provisions and Schedule (cached)."),
    ('X3', 'Carrying losses forward', 'C', [38], ''),
])

T['withholding_tax'] = ('Withholding tax', [
    ('REG', 'Who must withhold (withholding agents)', 'E', [],
     "Rows state rates per payment but not who is an agent. " + g('withholding_tax', 'who_pays') + "; law: ITA Cap.332 R.E.2023 withholding-agent provisions (cached)."),
    ('RATE', 'Rent, dividends, royalties, director fees, professional fees, construction', 'P', [25, 49, 50, 197, 198, 207],
     "Other payment classes (interest, insurance premium, goods supplied, non-resident services) are absent. " + g('withholding_tax', 'rate') + "; law: ITA Cap.332 R.E.2023 withholding provisions and Schedules, as amended by Finance Acts 2024-2026 (read forward; no figure stated here)."),
    ('THR', 'Payment size below which nothing is withheld', 'O', [],
     "Cannot say whether any minimum applies per class until the Schedules are read. " + g('withholding_tax', 'threshold') + "; law: ITA Cap.332 R.E.2023 (cached)."),
    ('DL', 'Remit within 7 days', 'C', [37], ''),
    ('HOW', 'How to remit and file', 'E', [],
     g('withholding_tax', 'how') + "; law: ITA Cap.332 and TAA Cap.438 R.E.2023 (cached); TRA WHT page `tra_withholding_tax_sw.html` cached, edition UNDECLARED."),
    ('PEN', 'Failure to withhold or remit', 'E', [],
     "No row. " + g('withholding_tax', 'penalty') + "; law: ITA Cap.332 R.E.2023 agent-liability provisions; TAA Cap.438 R.E.2023 penalties (cached)."),
    ('EXM', 'Payments not subject to withholding', 'E', [],
     "grid: not counted; law: ITA Cap.332 R.E.2023 exempt-payment provisions (cached)."),
    ('DOC', 'Withholding certificate to the payee', 'P', [3, 94],
     "Rows 3 and 94 concern the PAYE and VAT certificates; the income-tax withholding certificate is not stated. law: ITA Cap.332 R.E.2023 (cached)."),
    ('PAYS', 'Agent deducts from the payee', 'C', [50, 197], ''),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
])

T['business_licence_levies'] = ('Business licence and council levies', [
    ('REG', 'Who needs a licence; one per place', 'C', [238, 239, 244], ''),
    ('RATE', 'Service levy, hotel levy', 'C', [248, 252], ''),
    ('THR', 'Turnover threshold for the levy', 'C', [249], ''),
    ('DL', 'Validity; late penalty', 'C', [166, 241], ''),
    ('HOW', 'Where to pay and apply', 'C', [245, 244, 240], ''),
    ('PEN', 'Trading without a licence; late renewal', 'C', [241, 242, 243], ''),
    ('EXM', 'Who needs no licence; market dues exemptions', 'C', [238, 176, 175], ''),
    ('DOC', 'Documents; display', 'C', [240, 246], ''),
    ('PAYS', 'Who pays levy', 'C', [249], ''),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
    ('X1', 'Licence FEE amounts (Schedule)', 'O', [177],
     "Row 177 records that the amounts are local; the Schedule's amounts are amendable by the Minister's order which has not been located (batch note of 2026-12-12, decision 4). law: Business Licensing Act Cap.101 R.E.2023 Schedule (cached) and the Minister's amending order (not located). BLOCKED, not guessed."),
])

T['non_citizen_rules'] = ('Non-citizens (GN 487A, permits)', [
    ('REG', 'Who is a non-citizen; activities barred; permit classes', 'C', [91, 18, 33, 34, 35, 55] + list(range(131, 147)), ''),
    ('RATE', 'Permit and application fees', 'E', [],
     "No permit fee row. " + g('non_citizen_rules', 'rate') + "; law: Immigration Act and its fees regulations (NOT cached; `immigration/residence_permit_guidelines.pdf` cached, edition UNDECLARED); immigration.go.tz is a client-rendered page (R30)."),
    ('THR', 'Threshold', 'N', [], 'None stated in GN 487A.'),
    ('DL', 'Effective date; transition', 'C', [19, 56], ''),
    ('HOW', 'How to apply for or renew a permit', 'E', [],
     g('non_citizen_rules', 'how') + "; law: Immigration Act and Regulations (NOT cached: OPEN source); residence-permit guidelines cached, UNDECLARED."),
    ('PEN', 'Fines and imprisonment', 'C', [20, 21, 22, 60, 159, 160, 161], ''),
    ('EXM', 'Salon exception; marriage no exemption', 'C', [130, 93], ''),
    ('DOC', 'Documents for a permit', 'E', [],
     "grid: not counted; law: as for HOW; no row. OPEN source."),
    ('PAYS', 'Who pays', 'N', [], 'None.'),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
    ('X1', 'Validity period and renewal of each permit class', 'E', [],
     "Rows 33-35 name the classes; durations are absent. law: Immigration Act and Regulations (OPEN source)."),
])

T['osha'] = ('OSHA (workplace safety)', [
    ('REG', 'Who must register a workplace; before operating', 'C', [53, 70, 171, 69], ''),
    ('RATE', 'Registration / licence fee amounts', 'E', [],
     "Rows 122, 181 are an unconfirmed course fee and one electrical-test fee. " + g('osha', 'rate') + "; law: OSHA fees notice (`osha/osha_press_release_fees.pdf` cached, edition UNDECLARED, to declare); osha.go.tz served 'Account Suspended' on the last check, so currency is OPEN."),
    ('THR', 'Representative / committee thresholds', 'C', [87, 53], ''),
    ('DL', 'Renewal, inspection, registration before starting', 'C', [83, 86, 171], ''),
    ('HOW', 'How to register a workplace (steps, forms)', 'E', [],
     g('osha', 'how') + "; law: Occupational Health and Safety Act (NOT cached: OPEN source); `osha_faq_full.html` and `osha_maswali.html` cached, editions UNDECLARED."),
    ('PEN', 'Fine, prison, daily fine', 'C', [76], ''),
    ('EXM', 'Exemptions', 'N', [], 'Row 53: the Act applies to all workplaces without a headcount limit.'),
    ('DOC', 'Records: risk assessment, accident register', 'P', [103],
     "Risk assessment frequency only. grid: not counted; law: OSH Act (OPEN source)."),
    ('PAYS', 'Who pays', 'N', [], g('osha', 'who_pays') + ' (thin because there is no payer question).'),
    ('RGT', 'Employee safety rights (PPE, first aid, refusing dangerous work)', 'E', [],
     "grid: osha other = " + str(GRID['osha']['other']) + "; law: OSH Act (OPEN source, not cached)."),
    ('X1', 'Reporting a workplace accident to OSHA', 'E', [],
     "Rows 51-52 give the WCF report only; whether OSHA also needs notice is unread. law: OSH Act (OPEN source)."),
])

T['trademarks_ip'] = ('Trademarks and IP', [
    ('REG', 'Who registers what (BRELA vs COSOTA)', 'C', [88], ''),
    ('RATE', 'Fees', 'C', [178, 119], ''),
    ('THR', 'Threshold', 'N', [], g('trademarks_ip', 'threshold') + ' (no threshold limb).'),
    ('DL', 'Renewal period; patent term', 'P', [118, 120],
     "Row 118 is an unconfirmed English row; row 120 is the patent term. law: Trade and Service Marks Act (NOT cached: OPEN source); BRELA trademark fee page captured 2026-12-07 (declared)."),
    ('HOW', 'How to register a trademark (search, classes, steps)', 'E', [],
     g('trademarks_ip', 'how') + "; law: Trade and Service Marks Act (OPEN source); BRELA trade-and-service-marks fees page captured and declared; `brela_ada_alama.html` UNDECLARED."),
    ('PEN', 'Infringement / counterfeiting penalty', 'E', [],
     g('trademarks_ip', 'penalty') + "; law: Trade and Service Marks Act and the Merchandise Marks Act (OPEN sources, not cached)."),
    ('EXM', 'Exemptions', 'N', [], 'None.'),
    ('DOC', 'Documents for an application', 'E', [],
     "grid: not counted; law: as for HOW (OPEN source)."),
    ('PAYS', 'Who pays', 'N', [], g('trademarks_ip', 'who_pays') + ' (no payer question arises).'),
    ('RGT', 'Employee rights', 'N', [], 'None.'),
])

ORDER = ['paye', 'sdl', 'nssf', 'wcf', 'vat', 'efd', 'minimum_wage', 'employment_terms',
         'company_registration', 'tax_administration', 'income_tax', 'withholding_tax',
         'business_licence_levies', 'non_citizen_rules', 'osha', 'trademarks_ip']

# --- every P/E/O cell must carry a grid: line; where the grid has no count for the cell's own ask,
# the topic's "other" count is given and the note says the cell has no separate count.
for _t in ORDER:
    _fixed = []
    for _code, _label, _st, _rows, _note in T[_t][1]:
        if _st in 'PEO' and 'grid:' not in _note:
            _note = f"grid: {_t} 'other' = {GRID[_t]['other']} understand rows; this cell has no separate count. " + _note
        _fixed.append((_code, _label, _st, _rows, _note))
    T[_t] = (T[_t][0], _fixed)

# --- validation: every non-C/N cell carries grid: and law:; covered cells name rows
for t in ORDER:
    for code, label, st, rows, note in T[t][1]:
        assert st in 'CPEON', (t, code, st)
        if st == 'C':
            assert rows, (t, code)
        if st in 'PEO':
            assert 'law:' in note, (t, code, 'law:')
            assert 'grid:' in note, (t, code, 'grid:')
        for r in rows:
            assert 0 <= r < len(ROWS), (t, code, r)

# --- term searches, run now so the claims in the notes are re-derived, not remembered
SEARCHES = [
    ('CMA / Tume ya Usuluhishi (dispute forum)', r'CMA|Tume ya Usuluhishi'),
    ('control number / portal / ITax / mtandao (payment channel)', r'control number|ITax|portal|mtandao'),
    ('riba / interest (interest on unpaid tax)', r'riba|interest'),
    ('certificate of service / wage statement', r'cheti cha huduma|certificate of service|payslip|hati ya mshahara'),
    ('retrench (redundancy)', r'retrench'),
    ('child labour / miaka 14', r'miaka 14|child labour'),
    ('fixed-term / mkataba wa muda', r'fixed-term|mkataba wa muda'),
    ('robo / quarter (presumptive payment timing)', r'robo|quarter'),
    ('mazishi / funeral grant', r'mazishi|funeral'),
    ('deductible / allowable (business expenses)', r'deductible|allowable|gharama zinazokatwa'),
    ('Z report (EFD daily report)', r'Z report|Z-report'),
]
search_hits = []
for name, pat in SEARCHES:
    hits = [r['row'] for r in ROWS if re.search(pat, r['text'], re.I)]
    search_hits.append((name, pat, hits))

# --- counts
def counts(t):
    c = dict(C=0, P=0, E=0, O=0, N=0, eng=0)
    for code, label, st, rows, note in T[t][1]:
        c[st] += 1
        if st == 'C' and rows and all(english_key(ROWS[r]) for r in rows):
            c['eng'] += 1
    return c

lines = []
w = lines.append
w('# Round v19: index coverage matrix (STEP 1, for the founder\'s approval)')
w('')
w('**STATUS: DRAFT MATRIX. Nothing is authored, nothing enters the served index or training. Step 2 starts only after the founder approves this matrix.**')
w('')
w('Generated by `scripts/v19_index_coverage_matrix.py` (re-run to regenerate; the term searches below are recomputed on every run).')
w('')
w('## How this was built, and what it did not touch')
w('- **Baseline = the prospective served index: %d rows** = the 224 rows served today (`chike-inference/rag_facts_text.json`) + the approved package held for the next regen (`precompute_rag_embeddings.build_fact_texts()`, i.e. what the next regen will serve; the business-licence and coverage batches of 2026-12-12 are already in it). Row numbers below are positions in that list. "Covered" means a row states the thing; the term searches at the end show what the text does not say.' % len(ROWS))
w('- **Topics** are the 16 frame topics of `docs/chike_coverage_grid.md`. **Needs** are the ten an SME owner asks (registration, rate, threshold, deadline, how, penalty, exemption, documents, who pays, employee rights) plus topic-specific extras (X1...) where the law has a limb the ten do not name.')
w('- **Every non-covered cell carries `grid:` (the grid\'s topic x ask count, taken from its table) and `law:` (the instrument and part that states it, with whether it is cached).** Section numbers are not asserted here: consolidated Acts are renumbered (renumbering trap, R44), and step 2 reads each provision and asserts the edition before any statement is drafted. Statuses: **C** covered, **P** partial (a row exists, a named sub-part is missing), **E** empty, **O** open (cannot say whether the law has a rule until the instrument is read; no claim made), **N** not applicable.')
w('- **Not read, per the separation rules** (logged in `eval/sealed_v19/ACCESS_LOG.md` before work began): the private sealed repo, `eval/sealed_v19/*` beyond the manifest, any eval result, the stage-2 diagnosis and its controls, judge400, holdout_v1/v2, the conversation suites, the valid split, the sealed probes. Only the plan\'s items and rules were read. No empty cell is justified by an eval row.')
w('')
w('## Summary: cells per topic')
w('')
w('| topic | cells | covered | of which English-key rows only | partial | empty | open | n/a |')
w('|---|---|---|---|---|---|---|---|')
tot = dict(C=0, P=0, E=0, O=0, N=0, eng=0)
n_all = 0
for t in ORDER:
    c = counts(t)
    n = sum(c[k] for k in 'CPEON')
    n_all += n
    for k in tot:
        tot[k] += c[k]
    w(f"| {T[t][0]} | {n} | {c['C']} | {c['eng']} | {c['P']} | {c['E']} | {c['O']} | {c['N']} |")
w(f"| **Total** | **{n_all}** | **{tot['C']}** | **{tot['eng']}** | **{tot['P']}** | **{tot['E']}** | **{tot['O']}** | **{tot['N']}** |")
w('')
w(f"Step 2 work = **{tot['E']} empty + {tot['P']} partial + {tot['O']} open = {tot['E'] + tot['P'] + tot['O']} cells** (open cells need a reading before they become either a statement or an N/A; partial cells need only the missing sub-part). The cells are an upper bound on statements: one statement often fills several cells, and several cells are blocked on an instrument that is not cached (listed below).")
w('')

for t in ORDER:
    name, cells = T[t]
    w(f'## {name}')
    w('')
    w('| need | cell | status | covering rows (index row: key) | why empty / partial / open (grid + law) |')
    w('|---|---|---|---|---|')
    for code, label, st, rows, note in cells:
        needlabel = dict(NEEDS).get(code, 'extra')
        rowtxt = '; '.join(f"{r}: {ROWS[r]['key']}" + (' [EN]' if english_key(ROWS[r]) else '') for r in rows[:6])
        if len(rows) > 6:
            rowtxt += f'; +{len(rows) - 6} more'
        w(f"| {code} | {label} | **{st}** | {rowtxt} | {note.replace('|', '/')} |")
    w('')

w('## Term searches run against the prospective index (re-derived on every run)')
w('')
w('| what is searched | pattern | rows matching |')
w('|---|---|---|')
for name, pat, hits in search_hits:
    w(f"| {name} | `{pat}` | {len(hits)}" + (f" ({', '.join(map(str, hits[:8]))})" if hits else '') + ' |')
w('')
w('Hits are not assumed to answer the need; a hit is read before a cell is called covered (for example `portal` matches rows about BRELA, NSSF, SDL and WCF, none about paying TRA).')
w('')

eng_rows = [r for r in ROWS if english_key(r) and r['text'].strip() and not r['key'].startswith('_')]
w('## Existing rows that need everyday-wording aliases (step 2b candidates)')
w('')
w(f"{len(eng_rows)} of {len(ROWS)} rows are English `key: value` rows (R15: the key is the regulatory label, not the words an owner types). They are the alias batch's first population; rows with a Swahili ask-aligned lead still get aliases if the lead lacks the everyday term (\"kodi ya mshahara\", \"mashine ya risiti\", \"kiinua mgongo\"), decided row by row in that batch.")
w('')
w('| row | key |')
w('|---|---|')
for r in eng_rows:
    w(f"| {r['row']} | {r['key']} |")
w('')

w('## Instruments to cache and declare before step 2 can state anything on them (OPEN sources)')
w('')
w('Not cached at all: the Occupational Health and Safety Act; the Trade and Service Marks Act and the Merchandise Marks Act; the Business Names Registration Act; the Immigration Act and its fees regulations; the Employment and Labour Relations (Code of Good Practice) Rules; the EFD regulations if they are separate from GN 101/2016.')
w('')
w('Cached but edition UNDECLARED (`data/source_documents/MANIFEST.json`), to declare by reading the cover before use: `tra/tra_ulipaji_kodi_sw.html`, `tra/tra_withholding_tax_sw.html`, `tra/tra_efd_*.html`, `brela/brela_hatua_10.html`, `osha/osha_*`, `immigration/residence_permit_guidelines.pdf`.')
w('')
w('Cached with an edition caveat: Labour Institutions Act Cap.300 (30 Nov 2019 print; Act 3 of 2020 not applied), so a current print must be found before any statement rests on it. osha.go.tz served "Account Suspended" on its last check (PROGRESS.md 2026-12-08), so the OSHA instruments may have to come from a copy.')
w('')

w('## Topics outside the 16 (founder decision, nothing proposed for them)')
w('')
w('Owners also ask about stamp duty (one English row, 32, and the grid lists it PARTIAL), customs and import duty (out of scope by the OOS lists), food and health permits (TMDA, TBS) and fire certificates, the Tanzania Investment Centre, and Zanzibar-own taxes (ZRA). They are outside the grid\'s frame topics, so this matrix does not count them. Say if any should become a topic for v19.')
w('')

w('## Questions for the founder')
w('')
w('1. Approve the 16 topics x needs structure, or add/remove needs (for example "how to pay any tax" is one cross-cutting row in tax administration; should it also be repeated under each tax?).')
w('2. The OPEN-source cells (OSHA, trademarks, immigration, dispute resolution) cannot be drafted until the instrument is in hand. Authorise fetching them, or park those cells.')
w('3. Order of step-2 batches. My proposal: (1) tax-administration/payment channels and the VAT/PAYE/SDL/WHT "how" cells, because every tax topic shares them; (2) employment dispute, certificate of service, termination procedure; (3) WCF/NSSF entitlements and claims; (4) income-tax deductions and exemptions; (5) the OPEN-source topics once cached. About 20 statements per batch.')

with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')
print('wrote', OUT, 'cells', n_all, tot)
