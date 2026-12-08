# Employer cost: components, rules and script fields

The kit computes the EMPLOYER side only. The components are the same as the employer-cost formula in
`israeli-payroll-calculator` (cash gross, employer BL on the taxable gross, employer pension and
severance on the pension base, keren hishtalmut if agreed), with travel and the havraa provision made
explicit. Employee deductions, income tax and net pay stay in `israeli-payroll-calculator`.

## Monthly cash cost

```
BL base      = gross + travel + other taxable benefits + taxable keren excess
BL employer  = reduced rate x min(base, 7,703) + full rate x (min(base, 51,910) - 7,703, if positive)
pension base = gross, or min(gross, 13,769) if the employer caps it at the average wage
pension      = 6.5% x pension base   (0 in months with no deposits owed)
severance    = 6% or 8.33% x pension base
keren        = employer % x min(gross, 15,712), or x gross when deposited on the full salary
TOTAL MONTHLY CASH COST = gross + travel + other + BL employer + pension + severance + keren
```

The total is summed from the rounded lines, so the lines always add up to it.

## Bituach Leumi rows (2026 BTL table, employer columns used for cost)

Bands from 01.01.2026: reduced band up to 7,703 NIS, maximum insurable income 51,910 NIS.

| Category | Employee | Employer |
|---|---|---|
| Standard, 18 to retirement age | 4.27% / 12.17% | 4.51% / 7.6% |
| Under 18 | 0 | 0.61% / 2.12% |
| Receiving old-age pension (קצבת אזרח ותיק) | 0 | 0.61% / 2.12% |
| Age 67 to 70, not receiving old-age pension | 3.93% / 10.03% | 4.13% / 6.96% |
| Woman between her retirement age and the men's retirement age, not receiving old-age pension | 3.95% / 10.24% | 4.17% / 7.12% |
| Work-injury or general disability pension, with annual BL approval | 3.23% / 5.17% | 0.61% / 2.12% |

Retirement age is 67 for men and 62 to 65 for women by birth date. The script picks the under-18 row
for anyone under 18 and the standard row for anyone 18 or over when the input says `under18`, with a
warning either way. Employer pension, severance and keren deposits up to the Income Tax Ordinance
ceiling are exempt from BL; above it they are imputed.

## Travel (general extension order from 11.08.2016)

- Owed to every employee who needs transport to reach work and does not come on employer transport,
  in addition to the agreed wage.
- Reduced bus fare up to 22.60 NIS a day, or the regional or national monthly pass if that is cheaper,
  for the days actually worked (sick, vacation and work-from-home days do not count). A part-time
  employee gets it for each day transport was needed.
- Someone living under about 500 m from work is usually treated as not needing transport.
- It is taxable and carries BL and health, so it sits in the BL base. It is not in the pension base.
- Script: `travel_monthly` (the real figure), or `travel_exception` = `walks` or `employer_transport`.
  With neither, it assumes 22.60 x work days (`work_days_per_week` x 52 / 12) and warns; with
  `monthly_pass_price` it takes the lower of that and the pass.

## Havraa (dmei havraa)

- Owed only after the first year of work (12 months of employment), then retroactively from day one.
- Year 1: 5 days. Private sector, recuperation year 2026: 451.5 NIS a day.
- Pro-rated by job fraction (Kol Zchut divides an hourly worker's monthly hours by 182).
- Usually paid with a summer salary (June to September); an employee who has not completed a year by
  that payment gets it at the next one.
- Script: monthly provision = 5 x 451.5 x job fraction / 12, and a calendar line at one year. Employer
  BL on havraa is paid in the month it is paid and is not in the provision.

## Keren hishtalmut

- The employer deposit is exempt up to 7.5% of the salary, at most 14,140.8 NIS a year (1,178.4 NIS a
  month), and not more than 3 times the employee's share. Only the part above that is the employee's
  income, and only that part enters the BL base.
- `salary_basis`: `up_to_ceiling` (default, as `israeli-payroll-calculator` models it) deposits on salary
  up to 15,712; `full_salary` deposits on the whole salary.
- A deposit below 7.5% (for example 5% on 20,000, which is 1,000) stays inside the exempt amount, so
  nothing is imputed.

## Contingent severance (shown, not added to the totals)

Severance pay is one month's wage per year (8.33% a month). If only part of it was deposited, the
employer pays the difference directly when severance is owed. The sheet shows three lines:

- Once deposits run: (8.33 minus the rate deposited) x pension base a month. Zero at 8.33%.
- Salary above a capped pension base: 8.33% x (gross - 13,769) a month.
- Each month with no pension deposit (the 6-month wait, or until the eligibility age): 8.33% x gross.

Whether severance is owed at all, and the Section 14 wording, belong to `israeli-employment-contracts`
and `israeli-employee-termination-pack`.

## Left out of the totals

- Paid annual leave: by seniority and job size; a minor gets 18 days a year.
- Sick pay: 1.5 days accrue each full month; day 1 unpaid, days 2 and 3 at 50%, from day 4 at 100%.
- Holiday pay for hourly or daily workers, overtime and rest-day premiums.
- The payroll software or service fee.

Kol Zchut's employer guide says it is common to add about 35-40% to gross for employment cost. The
sheet's cash total is narrower because it leaves these out; say so when quoting it.

## Payslip line items (schedule to the Wage Protection Law)

Employee and employer identity and address; start date and seniority; the period paid, with days and
hours worked; job percentage (monthly) or hours and rate (hourly); vacation and sick days used and left;
regular pay, overtime and its hours; havraa, sick and vacation pay with units; other additions and
travel; taxable totals and the year-to-date total; every deduction with its type and rate (income tax,
BL, health, pension naming the fund); employer pension and keren hishtalmut deposits; how the salary
was paid (bank account); and the minimum wage for the month and the hour (by age for a minor).

## Script input fields

`start_date`; `pay_basis` (monthly or hourly); `monthly_gross` or `hourly_rate`; `monthly_hours`
(give it for monthly pay too, or full time is assumed); `work_days_per_week`; `travel_monthly` or
`travel_exception`; `monthly_pass_price`; `other_taxable_monthly`; `birth_date` (preferred) or `employee_age`;
`employee_sex` (f or m); `school_holiday_only` and `compulsory_schooling` (minors); `right_to_work`; `employee_type` (regular, foreign_worker, household_worker,
controlling_shareholder: the last three stop the script); `relative`; `bl_category`;
`has_active_pension`; `other_job`; `severance_pct`; `cap_pension_at_average_wage`;
`keren_hishtalmut` ({employer_pct, employee_pct, salary_basis} or null); `withholding_frequency`
(monthly or bimonthly).
