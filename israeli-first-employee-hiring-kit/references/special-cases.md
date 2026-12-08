# Special cases

## Minimum employment age (Youth Employment Law)

- Under 15: may not be employed (section 2(a)). A 14-year-old may work only during an official school
  holiday, in light work that cannot harm health or development (section 2A); outside the holidays only
  with a compulsory-schooling exemption and a Labor Minister permit (section 2(c)).
- 15, under compulsory schooling: during the school year only as an apprentice, under an exemption
  order, or after an Education Ministry inspector confirmed compulsory schooling was completed early
  (section 2(b)). In an official school holiday the work is allowed.
- 16 and 17 (and 18 if still under compulsory schooling): not during school hours, and only once the
  employer holds the school's notice of the pupil's study hours (sections 2(b1), 28A).
- Script: under 14 is a stop; 14 is a stop unless `school_holiday_only` is true; 15 is an ASK unless
  `school_holiday_only` is true or `compulsory_schooling` is false; 16 and 17 get the school-hours note.

## A minor (under 18)

- **Before the first shift:** a medical examination and approval. A minor may not be employed without them.
- **Hours:** at most 40 hours a week, within the daily limit in the Youth Employment Law.
- **Night:** no work between 20:00 and 08:00; for a minor aged 16 to 18 who is not under compulsory
  schooling, no work between 22:00 and 06:00. A night permit exists only in narrow cases.
- **Notice of terms:** within 7 days of the start (30 for an adult).
- **Minimum wage:** full time is 40 hours a week or 173 a month; the hourly minimum is the 173rd part of
  the youth monthly minimum. Test monthly pay against the monthly minimum x (hours / 173): the published
  hourly figure is rounded, so pay exactly at the monthly minimum is lawful. From 01.04.2026: under 16, 4,510.7 NIS / 26.07 NIS; 16, 4,832.89 NIS /
  27.94 NIS; 17, 5,348.4 NIS / 30.92 NIS. In a birthday month the pay is split by age across the two
  parts of the month.
- **BL:** the under-18 row, employer only (0.61% up to 7,703 NIS, 2.12% above); nothing is deducted from
  the minor.
- **Leave:** 18 days a year.

## The 18th birthday inside the first year

A 17-year-old always turns 18 within 12 months, so this is the normal case for a 17-year-old hire.

- From the birthday the adult minimum applies (35.40 NIS an hour, 6,443.85 NIS a month full time). If the
  pay is below it, the script prints a stop line with the date.
- The youth rules (7-day notice, night limits, 40-hour week) end.
- BL moves to the standard row (employer 4.51% / 7.6%). The script switches from the month AFTER the
  birthday. Which row applies to the birthday month itself is UNVERIFIED: confirm it with the payroll
  provider or the BL employer branch.
- The employee's own BL and health deductions start. The kit does not show them; net pay goes to
  `israeli-payroll-calculator`.
- The script prints a "From age 18" cost block and puts the birthday on the calendar. Birthdays at 16
  and 17 are dated too, since the youth minimum steps up on each.

## Pension age gate

- Coverage under the extension order starts at 20 for a woman and 21 for a man; work before that age
  counts toward the 6-month wait.
- Entitlement = the later of (start + 6 months, or the start for an active pension) and the eligibility
  birthday.
- Under 21 with the sex unknown, or below the eligibility age with no birth date: the script marks the
  pension UNDETERMINED, prints a stop line and lists no deposits. Ask; do not guess.

## Active pension and a December start

The first transfer is due after 3 months of work or at the end of the tax year, whichever is earlier,
retroactive to the start. Kol Zchut's example: a start on 20.11.2025 with an active pension transfers by
31.12.2025. For a December start that date comes before December's wage is paid (by 9 January). Send by
31 December the deposits for every month already paid; December's deposit then follows the normal
monthly deadline in January. Kol Zchut also notes a reading under which the deposits are due within 3
months of the start, so do not delay past the earlier date.

## Mid-month starts

- The first month's cost is pro-rated by calendar days, as an estimate; payroll may pro-rate by work days.
- With no active pension, entitlement starts on a date inside a month (for example 03.07.2027 for a
  03.01.2027 start). That month's deposit covers the wage from that date only; the calendar line says so.

## Out of scope

Foreign workers, household workers employed in the home, and a controlling shareholder employed by their
own company each have separate rules (permits, BL rows, deposits). The script stops on
`employee_type` for these, and on `right_to_work: false`. A relative is not out of scope, but ask the
accountant how BL will treat the employment before the first report. Employer liability insurance is a
business decision for the user and the accountant; the kit only lists it as a question.
