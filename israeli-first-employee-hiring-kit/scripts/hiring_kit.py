#!/usr/bin/env python3
"""First-employee hiring kit: EMPLOYER cost sheet + 12-month employer calendar.

Pure Python 3 standard library. No network. Deterministic.

Usage:
    python3 hiring_kit.py input.json           # readable report + JSON
    python3 hiring_kit.py input.json --json    # JSON only
    python3 hiring_kit.py --example            # print a sample input file
    python3 hiring_kit.py --self-test          # run the regression tests

Scope: the employer side only. Employee deductions, income tax and net pay
belong to israeli-payroll-calculator; the Section 14 / 8.33% decision and
severance terms to israeli-employment-contracts; the hours record to
israeli-attendance-wage-checker.

Every rate below is the figure published for 2026 (see references/ and
evidence.json). Bituach Leumi bands move on 1 January and the minimum wage on
1 April, so a month after 31.12.2026 is computed on 2026 figures and flagged.
"""
import json
import sys
from datetime import date, timedelta

RATES_YEAR = 2026

# Bituach Leumi + health, percent of wage: (employee_reduced, employee_full,
# employer_reduced, employer_full). btl.gov.il employee-rates page, rates in
# force from 01.02.2025, bands from 01.01.2026. Only the employer columns are
# used for cost; the employee columns are kept so the category table is whole.
BL_REDUCED_CEILING = 7703.0    # monthly, from 01.01.2026
BL_MAX_INSURABLE = 51910.0     # monthly, from 01.01.2026
BL_CATEGORIES = {
    "standard":           (4.27, 12.17, 4.51, 7.60),   # age 18 to retirement age
    "under18":            (0.00, 0.00, 0.61, 2.12),
    "old_age_pension":    (0.00, 0.00, 0.61, 2.12),    # receives kitzbat ezrach vatik
    "age67_70_no_pension": (3.93, 10.03, 4.13, 6.96),
    "woman_ret_age_to_67_no_pension": (3.95, 10.24, 4.17, 7.12),
    "disability_pension": (3.23, 5.17, 0.61, 2.12),    # with annual BL approval
}

# Pension extension order (from January 2017 salaries).
PENSION_EMPLOYER = 6.5
SEVERANCE_DEFAULT = 6.0
SEVERANCE_FULL = 8.33           # one month's wage per year (1/12)
AVERAGE_WAGE = 13769.0          # 2026, cap the employer MAY use for the pension base

# Minimum wage, from 01.04.2026.
MIN_WAGE_MONTHLY = 6443.85
MIN_WAGE_HOURLY = 35.40
FULL_TIME_MONTHLY_HOURS = 182   # adult
YOUTH_FULL_TIME_MONTHLY_HOURS = 173   # minor: 40 hours a week
# Youth minimum by age band (under 16 / 16 / 17), from 01.04.2026.
YOUTH_MIN_HOURLY = {15: 26.07, 16: 27.94, 17: 30.92}
YOUTH_MIN_MONTHLY = {15: 4510.7, 16: 4832.89, 17: 5348.4}

# Travel extension order: daily ceiling.
TRAVEL_DAILY_CAP = 22.60

# Havraa (private sector), recuperation year 2026: per day, days in year 1.
HAVRAA_DAY = 451.5
HAVRAA_DAYS_YEAR1 = 5

KH_CEILING_MONTHLY = 15712.0    # keren hishtalmut salary ceiling, 2026
KH_EXEMPT_PCT = 7.5             # employer share exempt up to 7.5 of 100 of salary up to the ceiling

OUT_OF_SCOPE = {
    "foreign_worker": "a foreign worker",
    "household_worker": "a household worker (employed in the home)",
    "controlling_shareholder": "a controlling shareholder employed by the company",
}


def add_months(d, n):
    y, m = d.year, d.month + n
    y += (m - 1) // 12
    m = (m - 1) % 12 + 1
    for day in (d.day, 30, 29, 28):
        try:
            return date(y, m, day)
        except ValueError:
            continue


def birthday(b, years):
    try:
        return date(b.year + years, b.month, b.day)
    except ValueError:          # 29 February
        return date(b.year + years, 3, 1)


def age_on(b, d):
    return d.year - b.year - ((d.month, d.day) < (b.month, b.day))


def days_in_month(d):
    return (add_months(date(d.year, d.month, 1), 1) - date(d.year, d.month, 1)).days


def r2(x):
    return round(x + 1e-9, 2)


def bl_employer(base, category):
    er_lo, er_hi = BL_CATEGORIES[category][2], BL_CATEGORIES[category][3]
    base = min(base, BL_MAX_INSURABLE)
    lo = min(base, BL_REDUCED_CEILING)
    hi = max(0.0, base - BL_REDUCED_CEILING)
    return {
        "base": r2(base),
        "reduced_part": r2(lo),
        "full_part": r2(hi),
        "employer": r2(lo * er_lo / 100 + hi * er_hi / 100),
        "employer_reduced_rate": er_lo,
        "employer_full_rate": er_hi,
    }


def keren_amounts(gross, kh):
    """Employer deposit and the part of it that is taxable (enters the BL base).

    Exempt: up to 7.5 percent of the salary up to the ceiling, and no more than
    3x the employee's share (Kol Zchut, keren hishtalmut). salary_basis
    'up_to_ceiling' (default, as in israeli-payroll-calculator) deposits only on
    salary up to the ceiling; 'full_salary' deposits on the whole salary.
    """
    if not kh:
        return 0.0, 0.0
    basis = kh.get("salary_basis", "up_to_ceiling")
    dep_base = gross if basis == "full_salary" else min(gross, KH_CEILING_MONTHLY)
    er = dep_base * kh.get("employer_pct", 7.5) / 100
    em = dep_base * kh.get("employee_pct", 2.5) / 100
    exempt = min(KH_EXEMPT_PCT / 100 * min(gross, KH_CEILING_MONTHLY), 3 * em)
    return er, max(0.0, er - exempt)


def cost_block(gross, travel, other, category, pension_on, inp, fraction=1.0):
    """One month's employer cash cost. fraction pro-rates a partial month."""
    g = gross * fraction
    t = travel * fraction
    o = other * fraction
    er_kh, kh_excess = keren_amounts(g, inp.get("keren_hishtalmut"))
    bl = bl_employer(g + t + o + kh_excess, category)
    pens_base = min(g, AVERAGE_WAGE) if inp.get("cap_pension_at_average_wage") else g
    sev_pct = inp.get("severance_pct", SEVERANCE_DEFAULT)
    er_pension = pens_base * PENSION_EMPLOYER / 100 if pension_on else 0.0
    er_sev = pens_base * sev_pct / 100 if pension_on else 0.0
    parts = [r2(g), r2(t + o), bl["employer"], r2(er_pension), r2(er_sev), r2(er_kh)]
    return {
        "gross_salary": parts[0],
        "travel_and_other_taxable": parts[1],
        "employer_bl": parts[2],
        "employer_pension_6_5": parts[3],
        "employer_severance": parts[4],
        "severance_pct": sev_pct,
        "employer_keren_hishtalmut": parts[5],
        "total_monthly_cash_cost": r2(sum(parts)),
        "bl_category": category,
        "bl_detail": bl,
        "pension_base": r2(pens_base),
        "keren_taxable_excess_in_bl_base": r2(kh_excess),
        "pension_deposits_included": bool(pension_on),
    }


def build(inp):
    start = date.fromisoformat(inp["start_date"])
    warnings, stops = [], []
    etype = inp.get("employee_type", "regular")
    if etype in OUT_OF_SCOPE:
        raise SystemExit("Out of scope: this kit does not cover %s. The BL rows, deposits and "
                         "rules differ; take it to your accountant." % OUT_OF_SCOPE[etype])
    if inp.get("right_to_work") is False:
        raise SystemExit("Stop: the employee is not shown as allowed to work in Israel. "
                         "This kit does not cover that case; take it to your accountant.")
    if inp.get("right_to_work") is None:
        warnings.append("ASK: is the employee an Israeli citizen or resident, or otherwise allowed "
                        "to work in Israel? Foreign and household workers are out of scope.")
    if inp.get("relative"):
        warnings.append("The employee is a relative: ask your accountant how Bituach Leumi will "
                        "treat the employment before the first report.")

    # Age: birth_date wins over employee_age.
    bd = date.fromisoformat(inp["birth_date"]) if inp.get("birth_date") else None
    age = age_on(bd, start) if bd else inp.get("employee_age")
    if age is None:
        stops.append("ASK the employee's age (or birth date): it decides the minimum wage, the BL row "
                     "and when pension starts.")
    minor = age is not None and age < 18
    full_time_hours = YOUTH_FULL_TIME_MONTHLY_HOURS if minor else FULL_TIME_MONTHLY_HOURS

    # Minimum employment age (Youth Employment Law s.2, s.2A): 15, or 14 in an official
    # school holiday (light work); a 15-year-old under compulsory schooling only on the
    # s.2(b) conditions during the school year.
    holiday_only = bool(inp.get("school_holiday_only"))
    schooling = inp.get("compulsory_schooling", True)
    if age is not None and age < 14:
        stops.append("Age %s: below the minimum employment age. A child may not be employed before 15, "
                     "or 14 in an official school holiday (Youth Employment Law s.2(a), s.2A). Do not hire."
                     % age)
    elif age is not None and age < 15:
        if holiday_only:
            warnings.append("Age 14: only during the official school holiday, in light work that cannot "
                            "harm health or development (s.2A).")
        else:
            stops.append("Age 14: may work only during an official school holiday, in light work (s.2A); "
                         "outside the holidays only with a compulsory-schooling exemption and a Labor "
                         "Minister permit (s.2(c)). Confirm holiday-only work (school_holiday_only), or do not hire.")
    elif age is not None and age < 16 and schooling is not False and not holiday_only:
        stops.append("ASK: age 15 under compulsory schooling may work during the school year only as an "
                     "apprentice, with an exemption order, or after an inspector confirmed compulsory "
                     "schooling was completed early (s.2(b)); in an official school holiday it is allowed "
                     "(s.2A). Confirm one of these, or do not hire.")
    elif age is not None and 16 <= age < 18 and schooling is not False:
        warnings.append("Pupil aged 16 or 17: not during school hours; keep the school's notice of his or "
                        "her study hours before the first shift (s.2(b1), s.28A).")

    # Pay.
    hourly_basis = inp.get("pay_basis", "monthly") == "hourly"
    if hourly_basis:
        hours = float(inp["monthly_hours"])
        hourly = float(inp["hourly_rate"])
        gross = hourly * hours
    else:
        gross = float(inp["monthly_gross"])
        if inp.get("monthly_hours"):
            hours = float(inp["monthly_hours"])
        else:
            hours = float(full_time_hours)
            warnings.append("monthly_hours not given: assumed full time (%d hours a month). For part "
                            "time give the actual monthly hours, or the minimum-wage check is wrong."
                            % full_time_hours)
        hourly = gross / hours
    job_fraction = min(1.0, hours / full_time_hours)

    # BL category: follow the age, and say so when the input disagrees.
    given = inp.get("bl_category")
    cat = given or ("under18" if minor else "standard")
    if cat not in BL_CATEGORIES:
        raise SystemExit("bl_category must be one of: " + ", ".join(BL_CATEGORIES))
    if minor and cat != "under18" and given:
        warnings.append("Employee is under 18 but bl_category was '%s': using 'under18'." % cat)
    if minor:
        cat = "under18"
    if age is not None and age >= 18 and cat == "under18":
        warnings.append("Employee is %s, not under 18, but bl_category was 'under18': using 'standard'." % age)
        cat = "standard"

    # Minimum wage at the start date: hourly AND monthly (pro-rated to the job size).
    def min_wage_check(rate, monthly, hrs, a, when):
        if a is not None and a < 18:
            band = max(15, min(17, int(a)))
            h_floor, m_floor, ft = YOUTH_MIN_HOURLY[band], YOUTH_MIN_MONTHLY[band], YOUTH_FULL_TIME_MONTHLY_HOURS
            label = "youth minimum for age %s" % a
        else:
            h_floor, m_floor, ft = MIN_WAGE_HOURLY, MIN_WAGE_MONTHLY, FULL_TIME_MONTHLY_HOURS
            label = "adult minimum"
        msgs = []
        # Monthly pay: the entitlement is the monthly minimum (pro-rated by hours / full time);
        # the published hourly rate is that minimum / full time, rounded, so compare the
        # derived hourly figure at 2 decimals to avoid a false stop at the exact minimum.
        rate_cmp = rate if monthly is None else r2(rate)
        if rate_cmp + 1e-9 < h_floor:
            msgs.append("%s: pay works out to %.2f an hour, below the %s of %.2f an hour."
                        % (when, rate, label, h_floor))
        if monthly is not None:
            floor_m = m_floor * min(1.0, hrs / ft)
            if monthly + 1e-9 < r2(floor_m):
                msgs.append("%s: monthly pay %.2f is below the %s for this job size (%.2f x %.0f/%d = %.2f)."
                            % (when, monthly, label, m_floor, min(hrs, ft), ft, floor_m))
        return msgs

    stops += min_wage_check(hourly, None if hourly_basis else gross, hours, age, "At the start date")

    # Travel: mandatory under the extension order unless an exception applies.
    days_week = float(inp.get("work_days_per_week", 5))
    work_days = days_week * 52 / 12
    exc = inp.get("travel_exception")
    if exc in ("walks", "employer_transport"):
        travel = 0.0
    elif inp.get("travel_monthly") is not None:
        travel = float(inp["travel_monthly"])
    elif inp.get("monthly_pass_price") is not None:
        daily_total = r2(TRAVEL_DAILY_CAP * work_days)
        travel = min(daily_total, float(inp["monthly_pass_price"]))
        warnings.append("Travel: the lower of the daily ceiling (%.2f x %.2f work days = %.2f) and the "
                        "monthly pass (%.2f) = %.2f. Use the real daily fare if it is lower still."
                        % (TRAVEL_DAILY_CAP, work_days, daily_total, float(inp["monthly_pass_price"]), travel))
    else:
        travel = r2(TRAVEL_DAILY_CAP * work_days)
        warnings.append("Travel not given: assumed the daily ceiling of %.2f x %.2f work days = %.2f. "
                        "Replace with the real fare (or the cheaper monthly pass), or set travel_exception "
                        "if the employee walks (under about 500 m) or you provide transport."
                        % (TRAVEL_DAILY_CAP, work_days, travel))
    other = float(inp.get("other_taxable_monthly", 0.0))

    kh = inp.get("keren_hishtalmut")
    if kh:
        _er, exc_kh = keren_amounts(gross, kh)
        if r2(exc_kh) > 0:
            warnings.append("Keren hishtalmut: %.2f a month of the employer deposit is above the exempt "
                            "limit and is taxable to the employee (added to the BL base)." % exc_kh)
    if inp.get("other_job"):
        warnings.append("Employee has another job: Form 101 plus a tax coordination (online, or Form 116) "
                        "before the first payslip, otherwise tax is withheld at the maximum rate.")

    # Pension branch and the age gate.
    has_active = bool(inp.get("has_active_pension"))
    sex = inp.get("employee_sex")
    status = "active" if has_active else "wait"
    if has_active:
        accrual_start = start
        first_transfer = min(add_months(start, 3), date(start.year, 12, 31))
        pension_note = ("covered from day one; first transfer after 3 months of work or at the end of the "
                        "tax year, whichever is earlier (%s), retroactive to %s"
                        % (first_transfer.isoformat(), start.isoformat()))
    else:
        accrual_start = add_months(start, 6)
        first_transfer = None
        pension_note = ("no active pension: entitled only from %s (6 months after the start); "
                        "no deposits for the first 6 months" % accrual_start.isoformat())
    if age is None:
        status = "undetermined"
        pension_note = "UNDETERMINED: ask the employee's age (and sex, if under 21)."
    elif age < 21:
        if sex not in ("f", "m"):
            status = "undetermined"
            stops.append("ASK the employee's sex: pension coverage starts at 20 for a woman and 21 for a man. "
                         "No pension dates are given until it is known.")
            pension_note = "UNDETERMINED: ask the employee's sex (coverage from age 20 for a woman, 21 for a man)."
        else:
            min_age = 20 if sex == "f" else 21
            who = "woman" if sex == "f" else "man"
            if age < min_age:
                if bd:
                    elig = birthday(bd, min_age)
                    if elig > accrual_start:
                        accrual_start = elig
                        status = "age"
                        first_transfer = None
                        pension_note = ("pension entitlement starts on %s, the date the %s turns %d "
                                        "(work before that age counts toward the 6-month wait)"
                                        % (elig.isoformat(), who, min_age))
                else:
                    status = "undetermined"
                    stops.append("ASK the birth date: a %s is covered only from age %d, and the date decides "
                                 "when deposits start. No pension dates are given until it is known." % (who, min_age))
                    pension_note = "UNDETERMINED: ask the birth date (a %s is covered from age %d)." % (who, min_age)
    window_end = add_months(start, 12)
    pension_in_window = status != "undetermined" and accrual_start < window_end

    # 18th birthday inside the window.
    b18 = birthday(bd, 18) if bd else None
    turns18 = bool(b18 and start < b18 < window_end)
    if minor and not bd:
        stops.append("ASK the birth date: a minor's minimum wage, BL row and youth rules change on the "
                     "birthday, and the 18th birthday may fall inside these 12 months.")

    # Cost blocks.
    blocks = []
    pension_from_start = status == "active"
    if start.day > 1:
        dim = days_in_month(start)
        frac = (dim - start.day + 1) / dim
        fb = cost_block(gross, travel, other, cat, pension_from_start, inp, frac)
        fb["label"] = ("First month, %s to month end (%d/%d of the month, calendar-day estimate)"
                       % (start.isoformat(), dim - start.day + 1, dim))
        blocks.append(fb)
    if not pension_from_start:
        pb = cost_block(gross, travel, other, cat, False, inp)
        pb["label"] = "Monthly, before pension deposits"
        blocks.append(pb)
    steady = cost_block(gross, travel, other, cat, True, inp)
    steady["label"] = "Monthly, once pension deposits run"
    if not pension_in_window:
        steady["label"] += " (HYPOTHETICAL: no pension deposits fall in these 12 months)"
    blocks.append(steady)

    adult_block = None
    if turns18:
        if hourly_basis:
            g18 = max(hourly, MIN_WAGE_HOURLY) * hours
        else:
            g18 = max(gross, r2(MIN_WAGE_MONTHLY * min(1.0, hours / FULL_TIME_MONTHLY_HOURS)), MIN_WAGE_HOURLY * hours)
        raised = g18 > gross + 1e-9
        adult_block = cost_block(g18, travel, other, "standard", pension_in_window and accrual_start <= b18, inp)
        adult_block["label"] = ("From age 18 (%s): standard BL row%s" %
                                (b18.isoformat(), ", pay raised to the adult minimum" if raised else ""))
        blocks.append(adult_block)
        if raised:
            stops.append("From %s (18th birthday) the adult minimum applies: %.2f an hour, so the pay must "
                         "rise from %.2f to at least %.2f an hour." % (b18.isoformat(), MIN_WAGE_HOURLY, hourly, MIN_WAGE_HOURLY))

    # Provisions and contingent severance.
    ref = adult_block if adult_block else steady
    ref_ft = FULL_TIME_MONTHLY_HOURS if adult_block else full_time_hours
    havraa_fraction = min(1.0, hours / ref_ft)
    havraa_year1 = r2(HAVRAA_DAYS_YEAR1 * HAVRAA_DAY * havraa_fraction)
    havraa_month = r2(havraa_year1 / 12)
    sev_pct = inp.get("severance_pct", SEVERANCE_DEFAULT)
    provisions = {
        "havraa_year1_total": havraa_year1,
        "havraa_monthly_provision": havraa_month,
        "havraa_job_fraction": round(havraa_fraction, 4),
        "total_with_havraa_provision": r2(ref["total_monthly_cash_cost"] + havraa_month),
        "contingent_severance_gap_monthly": r2(max(0.0, SEVERANCE_FULL - sev_pct) / 100 * ref["pension_base"]),
        "contingent_severance_above_cap_monthly": r2(SEVERANCE_FULL / 100 * max(0.0, ref["gross_salary"] - ref["pension_base"])),
        "contingent_severance_per_no_deposit_month": r2(SEVERANCE_FULL / 100 * gross) if status != "active" else 0.0,
    }

    # 12-month calendar.
    cal = []

    def add(d, what):
        cal.append({"date": d.isoformat(), "task": what})

    notice_days = 7 if minor else 30
    add(start - timedelta(days=1), "Before day one: deductions file open (Tax Authority) and BL employer file number "
        "received; payroll software or service chosen; hours record set up; pension fund chosen or default fund noted; "
        "prior-pension question answered in writing" + ("; MINOR: medical approval in hand" if minor else ""))
    add(start + timedelta(days=7), "Form 101 back from the employee (within 7 days of start, or at the first salary if earlier)")
    add(start + timedelta(days=notice_days), "Deadline: written notice of employment terms (%d days from start)" % notice_days)
    first_pay_month = date(start.year, start.month, 1)
    freq = inp.get("withholding_frequency", "monthly")
    pension_line = ("Pension deposit for %s with the online employer report: no later than the 15th, "
                    "or 7 business days after payday if earlier")
    for i in range(12):
        m = add_months(first_pay_month, i)
        nxt = add_months(m, 1)
        label = m.strftime("%m/%Y")
        add(date(nxt.year, nxt.month, 9), "Salary for %s due at month end; payslip and payment no later than the 9th" % label)
        add(date(nxt.year, nxt.month, 15), "BL Form 102 for %s: online report and payment, plus the per-employee "
            "monthly report (file 100) online; no paper" % label)
        if freq == "monthly" or (freq == "bimonthly" and m.month % 2 == 0):
            add(date(nxt.year, nxt.month, 15), "Tax Authority withholding report (102) for %s: pay by the 15th (19th if paid on the Tax Authority site)"
                % (label if freq == "monthly" else "the 2-month period ending " + label))
        due = date(nxt.year, nxt.month, 15)
        if status == "active":
            if due >= first_transfer:
                add(due, pension_line % label)
        elif pension_in_window and m >= date(accrual_start.year, accrual_start.month, 1):
            text = pension_line % label
            if m.year == accrual_start.year and m.month == accrual_start.month and accrual_start.day > 1:
                dim = days_in_month(m)
                text += " (first entitled month: wage from %s only, about %d/%d of the month)" % (
                    accrual_start.isoformat(), dim - accrual_start.day + 1, dim)
            add(due, text)
        if m.month == 12:
            add(date(m.year + 1, 1, 1), "New tax year: collect a fresh Form 101; BL bands update (re-run this sheet)")
            add(date(m.year + 1, 1, 18), "BL Form 126 (half-year file) for Jan to Dec %d" % m.year)
            add(date(m.year + 1, 3, 31), "Form 106 to the employee for %d" % m.year)
            add(date(m.year + 1, 4, 30), "Annual Form 126 for %d to the Tax Authority (online) and final 126 to BL" % m.year)
        if m.month == 6:
            add(date(m.year, 7, 18), "BL Form 126 half-year file for Jan to Jun %d" % m.year)
        if m.month == 3:
            add(date(m.year, 4, 1), "Minimum wage may update on 1 April: re-check pay")
    if status == "active":
        add(first_transfer, "Latest date for the first pension transfer (3 months of work or the end of the tax year, "
            "whichever is earlier): send the deposits for every month from the start date whose wage has been paid "
            "by then; any later month follows the monthly deadline")
    elif pension_in_window:
        add(accrual_start, "Pension entitlement starts (no retroactive deposits for the earlier months)")
    if bd and minor:
        for yrs in (16, 17):
            d = birthday(bd, yrs)
            if start < d < window_end:
                add(d, "Birthday (%d): the youth minimum rises to %.2f an hour from today" % (yrs, YOUTH_MIN_HOURLY[yrs]))
    if turns18:
        nxt_m = add_months(date(b18.year, b18.month, 1), 1)
        add(b18, "18th birthday: adult minimum wage from today (%.2f an hour, %.2f a month full time); youth rules end; "
            "BL moves to the standard row (this sheet from %s; confirm the birthday month itself with payroll); "
            "employee BL and health deductions start (net pay: israeli-payroll-calculator)"
            % (MIN_WAGE_HOURLY, MIN_WAGE_MONTHLY, nxt_m.strftime("%m/%Y")))
    add(add_months(start, 12), "One year of work: havraa for year 1 is earned (%d days x %.1f x job fraction %.2f = %.2f); "
        "paid at the workplace's next havraa payment, usually with a summer salary (June to September)" % (HAVRAA_DAYS_YEAR1, HAVRAA_DAY, havraa_fraction, havraa_year1))
    cal.sort(key=lambda x: x["date"])
    later = [c for c in cal if c["date"] > "%d-12-31" % RATES_YEAR]
    if later or start.year > RATES_YEAR:
        warnings.append("Months after 31.12.%d are computed on %d figures (BL bands, average wage, keren ceiling, "
                        "minimum wage, havraa rate). BL bands change on 1 January and the minimum wage on 1 April: "
                        "re-check before relying on them." % (RATES_YEAR, RATES_YEAR))
    if minor:
        warnings.append("Minor: medical examination and approval before the first shift; at most 40 hours a week; "
                        "no night work (20:00 to 08:00, or 22:00 to 06:00 at 16 to 18 if not under compulsory schooling).")
    return {
        "rates_year": RATES_YEAR,
        "start_date": start.isoformat(),
        "age_at_start": age,
        "monthly_gross": r2(gross),
        "monthly_hours": r2(hours),
        "effective_hourly": r2(hourly),
        "job_fraction": round(job_fraction, 4),
        "travel_monthly": r2(travel),
        "pension": {"status": status,
                    "accrual_start": None if status == "undetermined" else accrual_start.isoformat(),
                    "first_transfer": first_transfer.isoformat() if first_transfer else None,
                    "note": pension_note},
        "cost_blocks": blocks,
        "provisions": provisions,
        "calendar": cal,
        "stops": stops,
        "warnings": warnings,
    }


def show(res):
    out = []
    out.append("FIRST-EMPLOYEE EMPLOYER COST SHEET (rates %d)" % res["rates_year"])
    out.append("Start date: %s   Gross: %.2f   Hours: %.2f   Effective hourly: %.2f"
               % (res["start_date"], res["monthly_gross"], res["monthly_hours"], res["effective_hourly"]))
    out.append("Pension: " + res["pension"]["note"])
    if res["stops"]:
        out.append("")
        out.append("STOP AND RESOLVE FIRST")
        for s in res["stops"]:
            out.append("  ! " + s)
    for c in res["cost_blocks"]:
        b = c["bl_detail"]
        out.append("")
        out.append(c["label"] + ":")
        out.append("  Gross salary                     %10.2f" % c["gross_salary"])
        out.append("  Travel / other taxable           %10.2f" % c["travel_and_other_taxable"])
        out.append("  Employer BL  %.2f%% x %.2f + %.2f%% x %.2f = %.2f" % (
            b["employer_reduced_rate"], b["reduced_part"], b["employer_full_rate"], b["full_part"], b["employer"]))
        out.append("  Employer pension 6.5%%            %10.2f" % c["employer_pension_6_5"])
        out.append("  Employer severance %.2f%%         %10.2f" % (c["severance_pct"], c["employer_severance"]))
        out.append("  Employer keren hishtalmut        %10.2f" % c["employer_keren_hishtalmut"])
        out.append("  TOTAL MONTHLY CASH COST          %10.2f" % c["total_monthly_cash_cost"])
    p = res["provisions"]
    out.append("")
    out.append("PROVISIONS (accrue every month, paid later; on the last block above):")
    out.append("  Havraa, owed after year 1: %.2f / 12 = %.2f" % (p["havraa_year1_total"], p["havraa_monthly_provision"]))
    out.append("  TOTAL WITH HAVRAA PROVISION      %10.2f" % p["total_with_havraa_provision"])
    out.append("CONTINGENT SEVERANCE (owed only if the employment ends in a way that carries severance pay):")
    out.append("  Once deposits run, the part the severance deposit does not cover (8.33 minus the rate deposited): %.2f a month"
               % p["contingent_severance_gap_monthly"])
    out.append("  Salary above the capped pension base: %.2f a month" % p["contingent_severance_above_cap_monthly"])
    if p["contingent_severance_per_no_deposit_month"]:
        out.append("  Each month with no pension deposit: %.2f" % p["contingent_severance_per_no_deposit_month"])
    out.append("NOT IN THESE TOTALS: paid annual leave, sick pay, holiday pay, overtime, payroll service fees.")
    out.append("Employee deductions, income tax and net pay: run israeli-payroll-calculator.")
    out.append("")
    out.append("12-MONTH EMPLOYER CALENDAR")
    for c in res["calendar"]:
        out.append("  %s  %s" % (c["date"], c["task"]))
    if res["warnings"]:
        out.append("")
        out.append("WARNINGS")
        for w in res["warnings"]:
            out.append("  - " + w)
    return "\n".join(out)


EXAMPLE = {
    "start_date": "2027-01-03",
    "pay_basis": "monthly",
    "monthly_gross": 9000,
    "monthly_hours": 182,
    "work_days_per_week": 5,
    "travel_monthly": 250,
    "employee_age": 29,
    "employee_sex": "f",
    "right_to_work": True,
    "bl_category": "standard",
    "has_active_pension": True,
    "other_job": False,
    "severance_pct": 6.0,
    "keren_hishtalmut": None,
    "withholding_frequency": "monthly",
}


def _self_test():
    def run(**kw):
        base = {"start_date": "2027-01-01", "monthly_gross": 9000, "monthly_hours": 182, "employee_age": 30,
                "employee_sex": "f", "has_active_pension": True, "travel_monthly": 0, "right_to_work": True}
        base.update(kw)
        return build(base)

    def block(res, prefix):
        return next(b for b in res["cost_blocks"] if b["label"].startswith(prefix))

    def cal(res, needle):
        return [c for c in res["calendar"] if needle in c["task"]]

    checks = []

    def ok(name, cond):
        checks.append((name, bool(cond)))

    # Example 1: monthly, active pension, starts on the 3rd
    r = build(dict(EXAMPLE))
    s = block(r, "Monthly, once")
    ok("ex1 steady total 10839.98", s["total_monthly_cash_cost"] == 10839.98)
    ok("ex1 BL 464.98", s["employer_bl"] == 464.98)
    ok("ex1 with havraa 11028.11", r["provisions"]["total_with_havraa_provision"] == 11028.11)
    ok("ex1 severance gap 209.70", r["provisions"]["contingent_severance_gap_monthly"] == 209.70)
    ok("ex1 first month 29/31 = 10125.26", block(r, "First month")["total_monthly_cash_cost"] == 10125.26)
    # Example 2: 17-year-old turns 18 inside the window
    r = build({"start_date": "2026-12-20", "pay_basis": "hourly", "hourly_rate": 31, "monthly_hours": 80,
               "birth_date": "2009-06-15", "employee_sex": "m", "has_active_pension": False,
               "travel_exception": "walks", "right_to_work": True})
    ok("ex2 youth BL 15.13", block(r, "Monthly, before")["employer_bl"] == 15.13)
    ok("ex2 youth total 2495.13", block(r, "Monthly, before")["total_monthly_cash_cost"] == 2495.13)
    ok("ex2 adult total 2959.72", block(r, "From age 18")["total_monthly_cash_cost"] == 2959.72)
    ok("ex2 raise stop", any("must rise" in x for x in r["stops"]))
    ok("ex2 18th on calendar", cal(r, "18th birthday") and cal(r, "18th birthday")[0]["date"] == "2027-06-15")
    ok("ex2 steady hypothetical", "HYPOTHETICAL" in block(r, "Monthly, once")["label"])
    ok("ex2 7-day notice", cal(r, "Deadline: written notice")[0]["date"] == "2026-12-27")
    # Example 3: capped base, 8.33%, keren on full salary
    r = build({"start_date": "2027-02-01", "monthly_gross": 18000, "monthly_hours": 182, "employee_age": 40,
               "employee_sex": "m", "has_active_pension": True, "other_job": True, "severance_pct": 8.33,
               "cap_pension_at_average_wage": True, "travel_exception": "employer_transport", "right_to_work": True,
               "keren_hishtalmut": {"employer_pct": 7.5, "employee_pct": 2.5, "salary_basis": "full_salary"}})
    s = block(r, "Monthly, once")
    ok("ex3 total 22534.97", s["total_monthly_cash_cost"] == 22534.97)
    ok("ex3 BL 1143.02", s["employer_bl"] == 1143.02)
    ok("ex3 above cap 352.44", r["provisions"]["contingent_severance_above_cap_monthly"] == 352.44)
    # Minimum wage: minor full time is 173 hours, 5,400 a month is lawful at 17
    r = run(monthly_gross=5400, monthly_hours=None, employee_age=17, has_active_pension=False)
    ok("minor 5400 full time lawful", all("below" not in x for x in r["stops"]))
    r = run(monthly_gross=5300, monthly_hours=173, birth_date="2009-09-01", has_active_pension=False)
    ok("minor 5300 below youth minimum", any("below the youth minimum" in x for x in r["stops"]))
    # Adult monthly test: 6,443 is below 6,443.85 even though 6,443/182 > 35.40
    ok("adult 6443 flagged", any("below the adult minimum" in x for x in run(monthly_gross=6443)["stops"]))
    ok("adult 6443.85 passes", not run(monthly_gross=6443.85)["stops"])
    # Part time monthly: divide by actual hours
    ok("part time 3300 / 91 h lawful", not run(monthly_gross=3300, monthly_hours=91)["stops"])
    r = run(monthly_gross=3300, monthly_hours=None)
    ok("part time without hours flagged and warned",
       r["stops"] and any("monthly_hours not given" in w for w in r["warnings"]))
    # BL category mismatch, both ways
    r = run(birth_date="2009-09-01", bl_category="standard", pay_basis="hourly", hourly_rate=32, monthly_hours=60)
    ok("standard -> under18 for a minor", block(r, "Monthly")["bl_category"] == "under18")
    r = run(bl_category="under18")
    ok("under18 -> standard for an adult", block(r, "Monthly")["bl_category"] == "standard")
    # Pension age gate: ask, do not skip
    r = run(employee_age=19, employee_sex=None, has_active_pension=False)
    ok("no sex -> undetermined, no deposits", r["pension"]["status"] == "undetermined" and not cal(r, "Pension deposit"))
    ok("man 20 without birth date -> undetermined",
       run(employee_age=20, employee_sex="m", has_active_pension=False)["pension"]["status"] == "undetermined")
    r = run(birth_date="2006-06-01", employee_sex="m", has_active_pension=False, start_date="2027-01-03")
    ok("man 20, 6-month wait ends after 21st birthday", r["pension"]["accrual_start"] == "2027-07-03")
    r = run(birth_date="2006-09-01", employee_sex="m", has_active_pension=False, start_date="2027-01-03")
    ok("man 20, 21st birthday later than the wait", r["pension"]["accrual_start"] == "2027-09-01")
    ok("age unknown -> ask", any("ASK the employee's age" in x for x in run(employee_age=None)["stops"]))
    # December start, active pension (value-add case 1)
    r = run(start_date="2026-12-14", monthly_gross=9300, travel_monthly=280)
    ok("dec start first transfer 31.12", r["pension"]["first_transfer"] == "2026-12-31")
    ok("dec start transfer wording", "whose wage has been paid" in cal(r, "Latest date")[0]["task"])
    ok("case1 cash total 11232.56", block(r, "Monthly, once")["total_monthly_cash_cost"] == 11232.56)
    ok("case1 with havraa 11420.69", r["provisions"]["total_with_havraa_provision"] == 11420.69)
    ok("per-employee report on the 102 line",
       any(c["date"] == "2027-01-15" and "file 100" in c["task"] for c in r["calendar"]))
    # Keren: 5% on 20,000 (full salary) stays inside the exempt amount
    r = run(monthly_gross=20000, keren_hishtalmut={"employer_pct": 5, "employee_pct": 2.5, "salary_basis": "full_salary"})
    ok("keren 5 on 20000 no taxable excess", block(r, "Monthly")["keren_taxable_excess_in_bl_base"] == 0.0)
    r = run(monthly_gross=20000, keren_hishtalmut={"employer_pct": 7.5, "employee_pct": 2.5})
    ok("keren default deposits up to the ceiling", block(r, "Monthly")["employer_keren_hishtalmut"] == 1178.40)
    # Travel default and exception
    r = run(travel_monthly=None)
    ok("travel default at the daily cap 489.67",
       r["travel_monthly"] == 489.67 and any("Travel not given" in w for w in r["warnings"]))
    ok("travel exception -> 0", run(travel_monthly=None, travel_exception="walks")["travel_monthly"] == 0.0)
    r = run(travel_monthly=None, monthly_pass_price=225)
    ok("monthly pass cheaper than daily ceiling -> 225", r["travel_monthly"] == 225.0)
    ok("monthly pass dearer than daily ceiling -> 489.67",
       run(travel_monthly=None, monthly_pass_price=600)["travel_monthly"] == 489.67)
    # N1: exact youth monthly minimums are lawful; 1 agora below stops
    def youth(gross, hrs, bd):
        return build({"start_date": "2026-12-20", "monthly_gross": gross, "monthly_hours": hrs,
                      "birth_date": bd, "employee_sex": "m", "has_active_pension": False,
                      "travel_exception": "walks", "right_to_work": True})["stops"]
    def below(st):
        return any("below" in x for x in st)
    for label, g, h, bd in (("16 full 4832.89", 4832.89, 173, "2010-06-01"),
                            ("17 full 5348.40", 5348.40, 173, "2009-06-01"),
                            ("17 half 2674.20", 2674.20, 86.5, "2009-06-01")):
        ok("exact youth minimum lawful, " + label, not below(youth(g, h, bd)))
        ok("1 agora below stops, " + label, below(youth(r2(g - 0.01), h, bd)))
    # Minimum employment age
    def kid(age, **kw):
        base = {"start_date": "2027-01-10", "pay_basis": "hourly", "hourly_rate": 30, "monthly_hours": 40,
                "employee_age": age, "employee_sex": "m", "has_active_pension": False,
                "travel_exception": "walks", "right_to_work": True}
        base.update(kw)
        return build(base)
    ok("age 13 stops: below minimum employment age",
       any("below the minimum employment age" in x for x in kid(13)["stops"]))
    ok("age 13 still stops in a holiday",
       any("below the minimum employment age" in x for x in kid(13, school_holiday_only=True)["stops"]))
    ok("age 14 outside the holidays stops", any(x.startswith("Age 14") for x in kid(14)["stops"]))
    r14 = kid(14, school_holiday_only=True)
    ok("age 14 holiday-only: note, no stop",
       not any(x.startswith("Age 14") for x in r14["stops"]) and any(w.startswith("Age 14") for w in r14["warnings"]))
    ok("age 15 pupil in school year: ASK", any("age 15 under compulsory schooling" in x for x in kid(15)["stops"]))
    ok("age 15 not under compulsory schooling: no age stop",
       not any("age 15" in x for x in kid(15, compulsory_schooling=False)["stops"]))
    ok("age 17 pupil: school-hours note", any("Pupil aged 16 or 17" in w for w in kid(17)["warnings"]))
    # N2: default keren above the ceiling has no excess and no warning
    rk = run(monthly_gross=18000, keren_hishtalmut={"employer_pct": 7.5, "employee_pct": 2.5})
    ok("keren default above ceiling: no 0.00 taxable warning",
       not any("Keren hishtalmut" in w for w in rk["warnings"]))
    # No pension, mid-month start: pro-rated entitlement month, havraa, no-deposit severance
    r = run(start_date="2027-03-15", employee_sex="m", has_active_pension=False)
    ok("pro-rated first entitled month", any("first entitled month" in c["task"] for c in cal(r, "09/2027")))
    ok("havraa on the calendar at one year", cal(r, "havraa for year 1")[0]["date"] == "2028-03-15")
    ok("no-deposit month severance 749.70", r["provisions"]["contingent_severance_per_no_deposit_month"] == 749.70)
    # BL bands
    ok("BL at 7703 = 347.41", run(monthly_gross=7703)["cost_blocks"][-1]["employer_bl"] == 347.41)
    ok("BL above max = 3707.14", run(monthly_gross=60000)["cost_blocks"][-1]["employer_bl"] == 3707.14)
    # Out of scope
    try:
        run(employee_type="foreign_worker")
        ok("foreign worker out of scope", False)
    except SystemExit:
        ok("foreign worker out of scope", True)
    # Value-add case 3 (17-year-old, born 10.5.2009)
    r = build({"start_date": "2026-12-20", "pay_basis": "hourly", "hourly_rate": 32, "monthly_hours": 70,
               "birth_date": "2009-05-10", "employee_sex": "m", "has_active_pension": False,
               "travel_exception": "walks", "right_to_work": True})
    ok("case3 youth BL 13.66", block(r, "Monthly, before")["employer_bl"] == 13.66)
    ok("case3 youth total 2253.66", block(r, "Monthly, before")["total_monthly_cash_cost"] == 2253.66)
    ok("case3 from 18 total 2589.76", block(r, "From age 18")["total_monthly_cash_cost"] == 2589.76)

    failed = [n for n, c in checks if not c]
    for n, c in checks:
        print(("PASS " if c else "FAIL ") + n)
    print("%d/%d passed" % (len(checks) - len(failed), len(checks)))
    return 1 if failed else 0


def main(argv):
    if "--self-test" in argv:
        return _self_test()
    if "--example" in argv:
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    with open(args[0], encoding="utf-8") as fh:
        inp = json.load(fh)
    res = build(inp)
    if "--json" not in argv:
        print(show(res))
        print("\nJSON:")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
