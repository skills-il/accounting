---
name: israeli-first-employee-hiring-kit
description: "Not tax advice. Hiring documents are drafts for the employer to check. Walks an Israeli business owner (osek murshe, osek patur or a small company) through hiring a FIRST employee in order, the Tax Authority deductions file and the automatic Bituach Leumi file, Form 101, the notice of employment terms, pension enrolment (waiting period, default fund), and the first payslip. A calculator gives monthly employer cost on your numbers (travel, BL, pension, havraa) and a 12-month report and deposit calendar. Use when someone says 'I am hiring my first employee' or 'what will an employee really cost me'. Do NOT use for a full contract or the Section 14 choice (israeli-employment-contracts), net pay or existing staff's payroll (israeli-payroll-calculator), hours records (israeli-attendance-wage-checker), firing (israeli-employee-termination-pack), employee-side questions, freelancers or contractors, recruiting or household staff."
license: MIT
compatibility: "Runs on any agent. The calculator needs Python 3 (a terminal agent, or a chat app with code execution such as Claude.ai, Claude Desktop or ChatGPT). No network access is needed. Without code execution, follow the arithmetic written out in Step 7."
---

# Israeli First-Employee Hiring Kit

## Legal notice

This is a free information tool operated by an AI model. It puts the employer's registration, documents and monthly obligations in order and estimates the employer cost from the figures you give and the rates published for 2026. All of its outputs are produced automatically by an AI model, with no involvement, review or approval by a certified accountant (רואה חשבון), a tax advisor (יועץ מס), a payroll professional or an advocate. The output is not tax advice, not a payslip and not a document prepared by an advocate, but a checklist, an estimate and draft wording for your own preparation: it does not see your tax file, your employee's full tax situation or any collective agreement or extension order specific to your sector, and it does not compute income tax. The output is not pension advice or pension marketing and does not recommend any fund or product; the fund is the employee's choice or the statutory default-fund route. An AI model may err, omit data or present a wrong conclusion.

"האחריות לדיווח ולתשלום המס היא שלכם, החישוב המחייב הוא של רשות המסים, וייצוג מול רשות המסים שמור למי שרשאי לכך לפי דין." Any notice of terms or letter this tool drafts is an automatic draft for your personal preparation only; the draft as produced is not to be relied on as evidence until you have checked and signed it. It "אינו מהווה תחליף לייעוץ המתחשב בנתונים ובצרכים המיוחדים של כל אדם". Before signing, filing or paying, check with your accountant, and with an advocate for anything contractual. All use of its output is the user's sole responsibility.

## Problem

A business owner hiring a first employee faces a dozen obligations spread over four bodies (the Tax Authority, Bituach Leumi, a pension fund and the employee). Search lists each obligation, but not the order to register in, which pension branch (6-month wait, day one, or default fund) applies to this particular employee, or what the employee will cost on the owner's own numbers. Most first-employer mistakes are timing mistakes in the first month: no written notice of terms, no question about a prior pension, a payslip after the 9th. This skill runs the setup in order, drafts the documents, and returns an employer cost sheet and a 12-month calendar. Net pay, the contract and the hours record each have their own skill, named where they come up.

## Instructions

Work through the steps in order. Each step ends with a check; move on only when it passes or the user has a dated fix.

### Step 1: Intake

Ask for, in one short message:

| Field | Why it matters |
|---|---|
| Business type: osek murshe, osek patur, or a company (and whether an accountant already represents it) | Decides the file-opening form in Step 2 |
| Existing files: income tax file, VAT file, any deductions file already open | A deductions file may already exist (a company often opens one at incorporation) |
| Who the employee is: an Israeli citizen or resident allowed to work here? a relative? | Scope check below |
| Role and a one-line job description | Goes into the notice of terms |
| Pay: monthly gross AND the monthly hours, or hourly rate and expected monthly hours; work days a week | Minimum wage check, travel and cost |
| How the employee gets to work: walks (under about 500 m), your transport, or the daily fare / monthly pass | Travel is mandatory (Step 7) |
| Start date | Every deadline is counted from it |
| Birth date (age is enough from 21 up) and sex | Minimum wage, BL row, pension age, youth rules |
| Another job or pension? An ACTIVE pension fund today? A keren hishtalmut? | Tax coordination (Step 3), pension branch (Step 6) |
| Who will produce the payslips: payroll software, a payroll service or the accountant | Needed from the first salary (Step 2) |

**Scope check.** Stop if the employee is a foreign worker, a household worker employed in your home, a controlling shareholder employed by your own company, or is not allowed to work in Israel: those have separate rules this kit does not cover, so send the user to the accountant. If the employee is a relative, flag it for the accountant before the first report.

**Minimum wage check** (from 01.04.2026). An adult must get BOTH at least 35.40 NIS an hour AND at least the monthly minimum scaled to the job size, 6,443.85 NIS x (monthly hours / 182, at most 1). Divide a monthly salary by the ACTUAL monthly hours, not by 182: half time on 3,300 a month is lawful (the half-time minimum is 3,221.93 NIS). For a minor, full time is 40 hours a week or 173 a month, and the youth minimum is 4,510.7 NIS a month / 26.07 NIS an hour under 16, 4,832.89 NIS / 27.94 NIS at 16, and 5,348.4 NIS / 30.92 NIS at 17; test a minor's monthly pay against the monthly minimum x hours / 173 (pay exactly at it is lawful). For a pay month before April 2026 the adult figures were 6,247.67 NIS and 34.33 NIS. If the pay is below the minimum, stop and say so before anything else. If the employee turns 18 inside the first 12 months, the adult minimum applies from the birthday itself: say so now and put it on the calendar (Step 4).

**Minimum age** (Youth Employment Law): 15, or 14 for light work in an official school holiday. A pupil of 15 may work in the school year only as an apprentice, with an exemption, or after finishing compulsory schooling early; a pupil of 16 or 17, not in school hours. Below these: stop.

### Step 2: Register as an employer (Tax Authority first, Bituach Leumi follows)

The order matters, and the user does very little at Bituach Leumi:

1. **Open a deductions file (tik nikuyim) with the Tax Authority.** A new employer "חייב לפתוח תיק ניכויים במס הכנסה". The form depends on who the employer is:
   - Individual (osek murshe or osek patur): the deductions section of **Form 5329**, which the Tax Authority says lets individuals open a self-employed file or a deductions file. It can go through the online public-enquiries system with the printed form attached, or through a linked representative (accountant, advocate or tax advisor), or by hand at the branch with an appointment.
   - Company: **Form 4436** (file for a corporation in income tax and/or deductions). Online filing is only through a representative linked to SHAAM; otherwise by hand, mail or email to the branch.
2. **Bituach Leumi opens the employer file automatically.** BL receives the opening and the file number from the Tax Authority and opens an employer file on its own. By mail the employer then receives: a notice of the file opening (with the employee count and the contribution rate), a details questionnaire that must be filled and RETURNED to the branch, and the Form 102 report used to pay every month.
3. **Write down the deductions file number** from the Tax Authority letter: it is the number on every monthly report in Step 8.
4. **Decide who produces the payslips.** Withholding uses the Form 101 credit points, and BL's monthly per-employee file can be prepared in the payroll system and uploaded: in practice payroll software, a payroll service or the accountant, a running cost the sheet leaves out.

Check: both the deductions file number and the BL letter are in hand before the first salary is paid, and someone is named for the payroll. If the start date is close, the salary can still be paid; the reports are due only on the 15th of the following month.

### Step 3: Form 101, and tax coordination if there is another job

- The employee fills **Form 101** ("כרטיס עובד ובקשה להקלה ולתיאום מס על-ידי המעביד") and hands it in within 7 days of starting work or on the first salary, whichever is earlier, again every 1 January, and within 7 days of any change. The employer keeps it; it drives the credit points in the income tax withholding.
- **Another job or a pension?** The employee should arrange tax coordination (תיאום מס) before the first payslip, online in the Tax Authority personal area or with **Form 116**. Without it, an employee with several income sources has tax withheld at the maximum rate (47%). Coordination cannot be done for a tax year after it ends; overpaid tax then has to be reclaimed (up to 6 years back).

Check: a signed Form 101 with an ID copy is on file. If the employee has another job, the coordination certificate is in hand or the employee knows the first payslip will be withheld at the maximum rate.

### Step 4: Before the first shift: the hours record, and the youth rules for a minor

- **Hours record.** Every employer of a worker covered by the Hours of Work and Rest Law must keep an hours register for that worker (section 25 of the law). Set it up before day one. Building the record and checking overtime against it belong to `israeli-attendance-wage-checker`.
- **A minor (under 18).** Before the first shift, a medical examination and approval: a minor may not be employed without them. While under 18: at most 40 hours a week, no work between 20:00 and 08:00 (22:00 to 06:00 at 16 to 18 if not under compulsory schooling), notice within 7 days, the youth minimum and the BL under-18 row (employer 0.61%, nothing deducted from the minor).
- **The 18th birthday inside the window.** From that day the adult minimum applies; the BL row moves to the standard row (the script switches from the month after; the birthday month itself is UNVERIFIED, confirm it with payroll) and the employee's own deductions start (net pay: `israeli-payroll-calculator`). Details: `references/special-cases.md`.

Check: the hours record exists; for a minor, the medical approval is on file and the shift plan respects the hours and night limits.

### Step 5: Written notice of employment terms

Under the Notice to Employee (Terms of Employment) law the employer must give the employee a written notice of the terms **no later than 30 days from the start of work** (7 days for a minor under 18). A change in any listed term needs a new notice within 30 days (7 for a minor).

Mandatory fields, in the order of the Labor Ministry model form:

1. Identity of the employer and of the employee
2. Start date; fixed term or open-ended
3. Main duties
4. Name or title of the direct supervisor
5. Wage basis: monthly, hourly, daily, weekly, output or piece rate
6. Total fixed payments (gross) and the payment dates; non-fixed payments and when they are paid (list the travel reimbursement here)
7. Length of the normal workday or workweek
8. Weekly rest day
9. Social benefit payments: the type, the employee's and the employer's percentage, the receiving body and the start date of payments
10. Collective agreement: the union and its address, if one applies

Draft the notice from the intake with these ten fields. The model form says the notice is not an employment agreement. A signed contract that contains every field can replace the notice: for the contract itself route to `israeli-employment-contracts` rather than drafting one here. Add to the notice the written question about a prior active pension (Step 6) and keep the employee's signed answer.

Check: the notice date is no later than start + 30 days (start + 7 for a minor). A knowing breach can bring exemplary damages of up to 15,000 NIS, and without the notice the burden of proving the terms shifts to the employer.

### Step 6: Pension, the branch for THIS employee

Rates under the general pension extension order (from January 2017 salaries): **6% employee, 6.5% employer to benefits, 6% employer to severance**, 18.5% in total. The base is the basic gross wage without overtime, or the national average wage (13,769 NIS in 2026), whichever is lower, unless a higher base was agreed. The employer may top severance up to **8.33%** (one twelfth of the monthly wage, adding 2.33% to the 6%); under the extension order it may then notify the fund in writing, with a copy to the employee, that Section 14 covers the top-up too (Section 14 already covers the mandatory 6% automatically). Any other Section 14 arrangement rests on a written agreement with the employee: route it to `israeli-employment-contracts`. If disability cover costs more, employer benefits plus disability may not exceed 7.5%.

Pick the branch from the intake:

| Situation | Entitlement | First money to the fund |
|---|---|---|
| Employee has an ACTIVE pension today | From day one | After 3 months of work or at the end of the tax year, whichever is earlier, retroactive to the start |
| No pension, or a pension that is not active | Only after 6 months from the start | The month after entitlement; the first 6 months are not paid |
| Woman under 20, man under 21 | From the eligibility age; work before that age counts toward the 6 months | As above |

If the age is under 21 and the sex or the birth date is missing, ASK: do not skip the age rule and do not guess the date.

**A December start with an active pension.** The end of the tax year can come before 3 months, even before December's wage is paid: by that date send the deposits for every month already paid; each later month follows the monthly deadline (see `references/special-cases.md`).

Two traps: a regional labor court treated a worker whose deposits had stopped for more than 5 months before the start as uninsured (6-month wait), but the point is not settled law, so record the facts; and the National Labor Court put a duty on the employer to ASK a new employee, orally or in writing, whether a prior pension arrangement exists and to document it. Put the question in the notice of terms and have the employee sign the answer.

**Which fund.** If the employee names a fund, use it. If the employee does not name one, the employer must insure the employee in one of the default funds (קרנות ברירת מחדל) that won the Finance Ministry tender; they commit to low management fees fixed for at least 10 years. An employer may instead run its own competitive tender for a default fund, valid for at most 5 years. Do not name the current winners from memory: tell the user to check the current list on the Capital Market Authority site.

**Enrolment letter.** Draft a short letter to the chosen fund: employer name and deductions file number, employee name and ID, start date, salary base, the three percentages (and 8.33% severance if chosen, with the written notice to the fund and a copy to the employee), keren hishtalmut if agreed, and whether the employee had an active pension (day-one coverage). Deposits go with the online uniform employer report, which applies to all employers from 01.02.2025. An employer of up to 5 employees is exempt from reporting the deposit details at each deposit ONLY if all four conditions hold: it gave the fund its details, the employee's and the fund's once and nothing changed; the deposit amount is identical to the one in the first report; the fund collects by credit card or direct debit; and the fund approved not reporting at deposit time. Otherwise (a variable wage, a bank transfer, no approval) report every deposit. Each deposit is due by the earlier of 7 business days after payday or 15 days after the end of the month the wage is for; interest runs from the 16th of the following month.

**Severance the deposits do not cover.** A 6% deposit funds 6 of the 8.33 points; if part of the severance was deposited, the employer pays the difference directly when severance pay is owed. Months with no deposit at all (the 6-month wait, or until the eligibility age) carry the full 8.33% the same way, and so does salary above a capped base. The cost sheet shows these as contingent lines. Whether to deposit 8.33% with Section 14 effect, and how the contract words it, is a contract decision: route it to `israeli-employment-contracts`; a dismissal goes to `israeli-employee-termination-pack`.

Check: the branch is written down with its dates, the fund is chosen or the default-fund route is recorded, and the prior-pension answer is signed.

### Step 7: First payslip and the employer cost

**Payday.** A monthly employee is paid at the end of the month and no later than the 9th of the next month; the payslip is due by the same 9th. Missing or incomplete payslips can bring exemplary damages of up to 5,000 NIS per payslip. An electronic payslip needs the employee's written consent. The mandatory line items (schedule to the Wage Protection Law) are listed in `references/employer-cost.md`.

**Travel is not optional.** Under the travel extension order, every employee who needs transport to reach work and does not come on employer transport gets travel reimbursement, paid in addition to the agreed wage: the reduced bus fare up to 22.60 NIS a day, or the monthly pass if cheaper, for each day actually worked (part time included). Someone living under about 500 m from work usually does not need transport. With no fare given, the script assumes the daily ceiling for the week length in `work_days_per_week` (5 if not given): 22.60 x days x 52/12, so 489.67 at 5 days and 587.60 at 6, and warns; with `monthly_pass_price` it takes the cheaper.

**Employer cost.** Run the bundled calculator:

```bash
python3 scripts/hiring_kit.py --example > input.json   # edit with the intake
python3 scripts/hiring_kit.py input.json
```

Without code execution, compute it by hand. These are the same components as `israeli-payroll-calculator`'s employer cost, with travel and the havraa provision made explicit:

```
BL base      = gross + travel + other taxable benefits + taxable keren excess
BL employer  = 4.51% x min(base, 7,703) + 7.6% x (min(base, 51,910) - 7,703, if positive)
pension base = gross (or min(gross, 13,769) if the employer caps it)
pension      = 6.5% x pension base     (0 while no deposits are owed)
severance    = 6% (or 8.33%) x pension base
keren        = 7.5% x min(gross, 15,712) (or x gross if deposited on the full salary)
TOTAL MONTHLY CASH COST = gross + travel + BL employer + pension + severance + keren
havraa provision        = 5 days x 451.5 x job fraction / 12
TOTAL WITH HAVRAA PROVISION = cash cost + havraa provision
```

Use the under-18 row (0.61% / 2.12%) for a minor; other BL categories are in `references/employer-cost.md`. A first month starting after the 1st is pro-rated by calendar days (an estimate). Travel reimbursement is taxable and carries BL and health. The keren is exempt up to 7.5% of the salary, at most 1,178.4 NIS a month and 3 times the employee's share; only the employer deposit above that becomes the employee's income and enters the BL base.

**Havraa** is owed only after the first year, then retroactively from day one: 5 days in year 1 at 451.5 NIS a day (private sector, 2026), pro-rated by job size. The script provisions it monthly and dates it on the calendar.

**What the totals leave out:** paid annual leave, sick pay, holiday pay, overtime, the payroll fee and the contingent severance. That is why the total is below Kol Zchut's rule of thumb of adding about 35-40% to gross: say so whenever you give the number (details in `references/employer-cost.md`). The sheet shows no employee deductions and no income tax; for net pay route to `israeli-payroll-calculator`.

Check: the gross passes the minimum wage check, travel is in the total (or an exception is recorded), and the user has seen the cash cost, the havraa provision and the contingent severance.

### Step 8: The recurring employer calendar

The script prints 12 months from the start date. The rules behind it:

| When | What |
|---|---|
| 9th of the next month | Salary and payslip (latest) |
| 15th of the next month | **BL Form 102** online and paid (no paper), PLUS the per-employee monthly report (file 100) online, required of employers with up to 180 employees since the October 2021 report; a missing one leads to a determination in the absence of a report. Withheld BL not passed on within 40 days of the statutory payday is a criminal offence |
| 15th after the period (19th if paid on the Tax Authority site) | **Tax Authority withholding report (Form 102)** and payment. Frequency follows the tax withheld in the determining year: over 100,000 NIS monthly, up to 100,000 NIS every two months; use the frequency on the file's opening letter |
| Earlier of 7 business days after payday or the 15th | Pension (and keren) deposit with the online employer report |
| 1 January | Fresh Form 101; BL bands and the maximum insurable income update |
| 18 January | BL Form 126 file for January to December of the previous year |
| 31 March | **Form 106** to the employee for the previous tax year |
| 1 April | Minimum wage may update; re-check the pay |
| 30 April | **Annual Form 126** to the Tax Authority (online) and the final 126 to BL |
| 18 July | BL Form 126 file for January to June |
| Birthdays at 16, 17, 18 | Youth minimum steps up; at 18 the adult rules start (Step 4) |
| One year from the start | Havraa for year 1 is earned; paid at the next havraa payment |

Check: every date in the calendar is on the user's own calendar, and the user knows which reports the accountant or payroll provider files and which the user files.

### Step 9: Output, the hiring pack

Hand back, in order:

1. **Registration checklist in order**, with the form for this business type (5329 or 4436), what comes back (deductions file number, BL letter, questionnaire to return, Form 102), and who runs payroll.
2. **Form 101 instructions** for the employee, with the 7-day deadline and the coordination note if there is another job.
3. **Before-the-first-shift list**: the hours record (setup in `israeli-attendance-wage-checker`); for a minor, the medical approval and the hours and night limits.
4. **Draft notice of terms**, ten fields filled from the intake, plus the signed prior-pension question, dated no later than start + 30 days (or + 7).
5. **Pension enrolment letter** to the chosen fund, or the default-fund note.
6. **Employer cost sheet** from the script: first month, before and after pension, the havraa provision, the contingent severance, and what the totals leave out.
7. **12-month employer calendar** from the script.
8. **Still to confirm**: rates after 31.12.2026, the withholding frequency on the file letter, the fund, the 18th-birthday BL month if it applies, a relative's status with BL if it applies, and whether to add employer liability insurance (a business decision for the user and the accountant, not a step this kit takes).

## Examples

### Example 1: Shop assistant, active pension, start in January

Osek murshe opening a deductions file with Form 5329. Employee: 29-year-old woman, full time (182 hours), 9,000 gross a month, 250 a month travel (her real fare, under the ceiling), has an active pension from her previous job, no other job, 6% severance, no keren hishtalmut, start 03.01.2027. Real output of `hiring_kit.py` (calendar trimmed):

```
Pension: covered from day one; first transfer after 3 months of work or at the end of the tax year, whichever is earlier (2027-04-03), retroactive to 2027-01-03

Monthly, once pension deposits run:
  Gross salary                        9000.00
  Travel / other taxable               250.00
  Employer BL  4.51% x 7703.00 + 7.60% x 1547.00 = 464.98
  Employer pension 6.5%                585.00
  Employer severance 6.00%             540.00
  Employer keren hishtalmut              0.00
  TOTAL MONTHLY CASH COST            10839.98

PROVISIONS (accrue every month, paid later; on the last block above):
  Havraa, owed after year 1: 2257.50 / 12 = 188.13
  TOTAL WITH HAVRAA PROVISION        11028.11
```

By hand: 7,703 x 4.51% = 347.41 and 1,547 x 7.6% = 117.57, so employer BL is 464.98; 9,000 + 250 + 464.98 + 585 + 540 = 10,839.98; havraa 5 x 451.5 / 12 = 188.13, so 11,028.11 with the provision. The pro-rated first month (29/31) is 10,125.26. The severance gap is 2.33% x 9,000 = 209.70 a month (contingent). Re-run once the 2027 figures are published.

### Example 2: Student aged 17, hourly, turns 18 in June

Start 20.12.2026, 31 an hour, 80 hours a month, man born 15.06.2009, no pension, walks to work. 31 is above the 30.92 youth minimum at 17, so the start is lawful. The script uses the under-18 BL row (employer only, 0.61% of 2,480 = 15.13; total 2,495.13 a month), sets the notice deadline to start + 7 days (27.12.2026), and lists the medical approval before the first shift. It then stops on the birthday: from 15.06.2027 the adult minimum of 35.40 applies, so the pay must rise to at least 35.40 an hour (2,832 a month on 80 hours, BL 4.51% = 127.72, total 2,959.72 from the month after the birthday). No pension deposits fall in the 12 months: a man is covered from 21, here 15.06.2030. The "once pension deposits run" block is printed but marked HYPOTHETICAL. Each month with no deposit carries 206.58 of contingent severance.

### Example 3: Senior hire with another job and a keren

Start 01.02.2027, 18,000 gross, active pension, another job, 8.33% severance, pension base capped at the average wage, keren 7.5% / 2.5% on the full salary, travel 0 (employer transport). Output: pension and severance on 13,769 (894.99 and 1,146.96), keren 1,350, of which 171.60 is above the exempt 1,178.4 and enters the BL base (BL employer 1,143.02); cash cost 22,534.97, 22,723.10 with havraa. Severance on the 4,231 above the capped base stays uncovered: 352.44 a month. Warnings: keren excess, tax coordination (Form 116).

## Bundled Resources

### Scripts
- `scripts/hiring_kit.py`: offline, standard library only. Input JSON (see `--example`; every field is listed in `references/employer-cost.md`), output a readable cost sheet and calendar followed by JSON; `--self-test` runs 55 regression checks.

### References
- `references/employer-cost.md`: the cost components, BL rows by category, travel, havraa, keren, contingent severance, what the totals leave out, and the payslip line items.
- `references/special-cases.md`: minors and the 18th birthday, the pension age gate, December starts, out-of-scope employees.
- `references/domain-checklist.md`: the coverage contract.

## Gotchas

- **Telling the user to "register with Bituach Leumi" as a separate first step.** BL opens it automatically from the deductions file; the user returns the questionnaire and reports monthly.
- **Assuming every new employee waits 6 months for pension.** An employee with an active pension is covered from day one (paid after 3 months, retroactive). Agents default to the 6-month rule and the employer ends up owing six months of deposits. Always ask, and record the answer in writing.
- **Leaving travel out, or treating it as a perk.** It is a statutory payment on top of the wage and it carries BL. A cost without it is several hundred NIS a month low.
- **Checking a minor at 182 hours, or forgetting the 18th birthday.** A minor's full time is 173 hours, and the adult minimum starts on the birthday, which for a 17-year-old always falls inside the first year.
- **Carrying 2026 figures into 2027 silently.** BL bands change on 1 January and the minimum wage on 1 April. Say so, and re-run the sheet when the new figures are out; the calendar dates do not change.

## Reference Links

| Source | URL | What to Check |
|---|---|---|
| Bituach Leumi, rates for employees | https://www.btl.gov.il/Insurance/Rates/Pages/לעובדים%20שכירים.aspx | Reduced band, maximum insurable income and the rate table by category |
| Bituach Leumi, opening an employer file | https://www.btl.gov.il/Insurance/Maasik/MToshavYisrael/Pages/PtichatTik.aspx | Automatic BL file after the deductions file; what arrives by mail |
| Bituach Leumi, online and per-employee reporting | https://www.btl.gov.il/Insurance/Maasik/Pages/personal100.aspx | File 100 every month, no paper |
| Tax Authority, Form 5329 | https://www.gov.il/he/service/itc5329 | Individual opening a deductions file |
| Tax Authority, Form 4436 | https://www.gov.il/he/service/itc4436 | Company opening a deductions file |
| Kol Zchut, mandatory pension | https://www.kolzchut.org.il/he/חובת_ביטוח_פנסיוני_לעובדים | Rates, waiting periods, severance difference |
| Kol Zchut, notice of terms | https://www.kolzchut.org.il/he/הודעה_על_תנאי_העבודה | Deadline and mandatory fields |
| Kol Zchut, travel reimbursement | https://www.kolzchut.org.il/he/החזר_הוצאות_נסיעה | Daily ceiling, who is entitled |
| Kol Zchut, havraa | https://www.kolzchut.org.il/he/דמי_הבראה | Rate per day, year-1 days |
| Kol Zchut, youth minimum wage | https://www.kolzchut.org.il/he/שכר_מינימום_לנוער | 173 hours, monthly and hourly by age |
| Kol Zchut, minimum wage | https://www.kolzchut.org.il/he/שכר_מינימום | Current monthly and hourly minimum |

## Troubleshooting

### The BL letter has not arrived weeks after the deductions file opened
The letter follows the Tax Authority's opening. The first report is due only on the 15th of the month after the first salary; if the letter is still missing then, contact the BL employer branch with the deductions file number.

### The employee does not know whether the old pension is "active"
Ask when the last deposit was made (see the 5-month trap in Step 6). Record the signed answer and, if unsure, treat the case as day-one coverage, the branch where an omission costs the employer.

### The script prints "STOP AND RESOLVE FIRST"
A minimum-wage shortfall, a missing age, sex or birth date, or a pay rise due at 18. Resolve each line with the user and re-run; never present the cost as final while a stop line remains.

