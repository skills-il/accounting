#!/usr/bin/env python3
"""Validate Israeli e-invoice structure and fields.

Checks invoice JSON against SHAAM (Israeli Tax Authority) requirements:
- Required fields presence
- TIN (mispar osek) format and check digit
- Invoice type validity
- VAT calculation accuracy
- Allocation number requirement based on amount threshold

Usage:
    python scripts/validate_invoice.py <invoice.json>
    python scripts/validate_invoice.py --example
    python scripts/validate_invoice.py --help

Fields (JSON object, amounts as numbers in NIS, date as YYYY-MM-DD):
    Required: seller_tin, invoice_type, date, total_amount (including VAT)
    Recommended: net_amount (before VAT), vat_amount, buyer_tin
    taxable_amount               standard-rated part of net_amount, on a mixed or
                                 zero-rated invoice
    customer_is_licensed_dealer  false = no duty to request a number (default true)
    customer_requested_allocation  false = no duty to request a number (default true)
    seller_is_exempt_dealer      true = seller is an osek patur (default false)
    proforma_cash_basis          true = a 332 used to get approval before payment
    original_invoice_number      required for a credit invoice (330)
    vat_rate_date                date that sets the VAT rate when it is not the invoice
                                 date: the original invoice's date for a credit, or the
                                 tax point (default: date)
    currency                     must be ILS or NIS if given
    allocation_number            the 9 right-most digits, as a string

Exit code 0 = passed, 1 = failed or unreadable input.
"""

import sys
import json
import math
import re
from datetime import datetime, date, timedelta
from typing import Optional


# Valid SHAAM document type codes (Israel Invoice Model API, Table 2.5)
VALID_INVOICE_TYPES = {
    300: "Transaction Invoice (Heshbon Iska)",
    305: "Tax Invoice (Hashbonit Mas)",
    310: "Periodic Tax Invoice (Hashbonit Mas Tkufatit)",
    320: "Tax Invoice / Receipt (Hashbonit Mas / Kabala)",
    330: "Credit Invoice (Hashbonit Mas Zikui)",
    332: "Proforma Invoice",
    340: "Reservation Tax Invoice",
    345: "Agent Tax Invoice",
    348: "Log Command (Pkudat Yoman)",
}

# Allocation number thresholds by date range, as (start, end, net_threshold).
#
# The STATUTE keys the duty to the amount BEFORE VAT: VAT Law s.47(a2)(1) obliges
# the dealer to request a number "בעסקה שסכומה, בלא המס, עולה על הסכום האמור
# בסעיף 38(א1)", at the buyer's demand and not for a zero-rated transaction, and
# s.38(a1) bars deducting input VAT on such an invoice without a number. The net
# threshold is therefore the test this script applies.
#
# The test uses no VAT-amount figure: the statute tests only the amount before VAT.
ALLOCATION_THRESHOLDS = [
    # An invoice dated up to and including 2024-05-04 needs no number (FAQ, question 50).
    ("2024-05-05", "2024-12-31", 25000),
    ("2025-01-01", "2025-12-31", 20000),
    ("2026-01-01", "2026-05-31", 10000),
    ("2026-06-01", None, 5000),
]

# Document types that require allocation numbers (305 tax invoice, 310 periodic,
# 320 tax invoice/receipt, 332 proforma cash-basis, and the v2 codes 340/345/348).
# Transaction invoices (300) and credit invoices (330) do NOT require allocation.
ALLOCATION_REQUIRED_TYPES = {305, 310, 320, 332, 340, 345, 348}

# Tax-invoice documents. An osek patur (exempt dealer) may not issue these.
TAX_INVOICE_TYPES = {305, 310, 320, 330, 340, 345}

# The Tax Authority accepts a request for an invoice dated up to 30 days after the
# request (Israel-Invoice FAQ, question 41); beyond that the API returns error 435.
MAX_DAYS_AHEAD = 30

# A printed total may be rounded to the whole shekel, and VAT may be rounded per line.
ROUNDING_TOLERANCE = 0.5

FLAG_FIELDS = ("customer_is_licensed_dealer", "customer_requested_allocation",
               "seller_is_exempt_dealer", "proforma_cash_basis")

AMOUNT_FIELDS = ("net_amount", "vat_amount", "total_amount", "taxable_amount")

VAT_RATE = 0.18  # 18% effective 2025-01-01 (raised from 17%); held in 2026 budget


def vat_rate_for(date_str) -> float:
    """Standard VAT rate for an invoice date: 17% until 31.12.2024, 18% from 1.1.2025."""
    if isinstance(date_str, str) and date_str < "2025-01-01":
        return 0.17
    return VAT_RATE


def validate_tin(tin: str) -> bool:
    """Validate Israeli TIN (mispar osek) - 9 digits with Luhn-like check digit.

    Args:
        tin: String of 9 digits representing the Israeli business TIN.

    Returns:
        True if the TIN has valid format and check digit.
    """
    if not re.fullmatch(r"[0-9]{9}", tin) or tin == "000000000":
        return False
    digits = [int(d) for d in tin]
    weights = [1, 2, 1, 2, 1, 2, 1, 2, 1]
    total = 0
    for d, w in zip(digits, weights):
        product = d * w
        total += product // 10 + product % 10
    return total % 10 == 0


def get_allocation_threshold(invoice_date: str) -> Optional[int]:
    """Get the allocation number threshold for a given date.

    Args:
        invoice_date: Date string in YYYY-MM-DD format.

    Returns:
        Threshold amount in NIS, or None if no threshold applies.
    """
    for start, end, threshold in ALLOCATION_THRESHOLDS:
        if invoice_date >= start:
            if end is None or invoice_date <= end:
                return threshold
    return None


def is_real_number(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def parse_date(value) -> Optional[date]:
    """Strict YYYY-MM-DD, because thresholds and rates are looked up by comparison."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", str(value)):
        return None
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        return None


def validate_invoice(invoice: dict, notes: Optional[list] = None) -> list:
    """Validate invoice structure against SHAAM requirements.

    Args:
        invoice: Dictionary with invoice fields.
        notes: Optional list that receives remarks which are not errors.

    Returns:
        List of error strings. Empty list means valid.
    """
    errors = []
    notes = [] if notes is None else notes
    if not isinstance(invoice, dict):
        return ["Invoice must be a JSON object with named fields"]
    # A null field is the same as a missing one.
    invoice = {k: v for k, v in invoice.items() if v is not None}

    # Amounts must be real numbers before anything is calculated from them.
    for field in AMOUNT_FIELDS:
        value = invoice.get(field)
        if field in invoice and not is_real_number(value):
            errors.append(f"{field} must be a number, got {value!r}")
            del invoice[field]
    amounts_ok = not errors
    for field in FLAG_FIELDS:
        if field in invoice and not isinstance(invoice[field], bool):
            errors.append(f"{field} must be true or false, got {invoice[field]!r}")
    if str(invoice.get("currency", "ILS")).upper() not in (
        "", "ILS", "NIS", "₪", "ש\"ח"
    ):
        errors.append(
            f"currency is {invoice['currency']}: supply all amounts in NIS, because the "
            f"threshold is in shekels"
        )

    # Accept a date object as well as a YYYY-MM-DD string.
    if isinstance(invoice.get("date"), (date, datetime)):
        invoice = dict(invoice, date=invoice["date"].strftime("%Y-%m-%d"))

    # Check required fields
    required_fields = ["seller_tin", "invoice_type", "date", "total_amount"]
    for field in required_fields:
        if field not in invoice and not (field == "total_amount" and not amounts_ok):
            errors.append(f"Missing required field: {field}")

    # Validate seller TIN
    if "seller_tin" in invoice:
        if not validate_tin(str(invoice["seller_tin"]).zfill(9)):
            errors.append(
                f"Invalid seller TIN format: {invoice['seller_tin']}. "
                "Must be 9 digits with valid check digit."
            )

    # Validate buyer TIN (optional but must be valid if present)
    if "buyer_tin" in invoice and invoice["buyer_tin"]:
        if not validate_tin(str(invoice["buyer_tin"]).zfill(9)):
            errors.append(
                f"Invalid buyer TIN format: {invoice['buyer_tin']}. "
                "Must be 9 digits with valid check digit."
            )

    # Validate invoice type
    if "invoice_type" in invoice:
        if (
            not isinstance(invoice["invoice_type"], int)
            or invoice["invoice_type"] not in VALID_INVOICE_TYPES
        ):
            errors.append(
                f"Invalid invoice type: {invoice['invoice_type']}. "
                f"Valid types: {list(VALID_INVOICE_TYPES.keys())}"
            )

    inv_date = rate_date = None
    if "date" in invoice:
        inv_date = parse_date(invoice["date"])
        rate_date = parse_date(invoice.get("vat_rate_date", invoice["date"]))
        if inv_date is None:
            errors.append(f"Invalid date format: {invoice['date']}. Use YYYY-MM-DD.")
        elif rate_date is None:
            errors.append(f"Invalid vat_rate_date: {invoice['vat_rate_date']}. Use YYYY-MM-DD.")

    # An invalid type, date or amount makes the checks below meaningless.
    if (
        not amounts_ok
        or "total_amount" not in invoice
        or inv_date is None
        or rate_date is None
        or not isinstance(invoice.get("invoice_type"), int)
    ):
        return errors

    # An osek patur may not issue a tax invoice or charge VAT.
    if invoice.get("seller_is_exempt_dealer") is True:
        if invoice["invoice_type"] in TAX_INVOICE_TYPES:
            errors.append(
                f"An osek patur (exempt dealer) may not issue document type "
                f"{invoice['invoice_type']}; issue a receipt or a transaction invoice (300)"
            )
        if invoice.get("vat_amount", 0) != 0:
            errors.append("An osek patur (exempt dealer) may not charge VAT")
        invoice["vat_amount"] = 0
        invoice["taxable_amount"] = 0

    # A credit or a counter-document may be entered with negative amounts: check it on
    # absolute values. Zero amounts fit either sign.
    amounts = [invoice[f] for f in AMOUNT_FIELDS if f in invoice]
    negative = any(v < 0 for v in amounts)
    if negative and any(v > 0 for v in amounts):
        errors.append("Amounts mix positive and negative values")
        return errors
    total = abs(invoice["total_amount"])
    net, vat, taxable = (
        abs(invoice[f]) if f in invoice else None
        for f in ("net_amount", "vat_amount", "taxable_amount")
    )

    # The rate follows the tax point. A credit invoice carries the rate of the charge it
    # corrects (Tax Authority interpretation instruction 01/2025).
    rate = vat_rate_for(rate_date.isoformat())
    other_rate = 0.17 if rate == VAT_RATE else VAT_RATE
    net_given = net is not None

    def complete(at_rate):
        """Work out missing amounts at a rate, so every combination gets the same checks."""
        n, v = net, vat
        if v is None and taxable is not None:
            v = round(taxable * at_rate, 2)
        if n is None:
            n = total / (1 + at_rate) if v is None else total - v
        elif v is None:
            v = total - n
        n = round(n, 2)
        return n, v, n if taxable is None else taxable

    def fits(at_rate):
        n, v, b = complete(at_rate)
        if b > n + ROUNDING_TOLERANCE:
            return False
        return (v is None or abs(v - b * at_rate) <= ROUNDING_TOLERANCE + 0.001) and (
            v is None or abs(n + v - total) <= ROUNDING_TOLERANCE + 0.001
        )

    if invoice["invoice_type"] == 330 and "vat_rate_date" not in invoice and rate == VAT_RATE:
        if not fits(rate) and fits(other_rate):
            rate, other_rate = other_rate, rate
        if vat != 0 and taxable != 0:
            notes.append(
                "A credit invoice uses the VAT rate of the charge it corrects: 17% for a "
                "charge billed at 17% (until 2024-12-31), otherwise 18%. Compare with the "
                "original invoice, or supply vat_rate_date with its date"
            )
    net, vat, base = complete(rate)

    # Without taxable_amount (the standard-rated part) the whole net is taken as
    # standard-rated.
    if base > net + ROUNDING_TOLERANCE:
        errors.append(f"taxable_amount {base} NIS is larger than the net amount {net} NIS")
    if vat is not None:
        vat = round(vat, 2)
        expected_vat = round(base * rate, 2)
        difference = round(vat - expected_vat, 2)
        if abs(difference) > ROUNDING_TOLERANCE:
            hint = ""
            if abs(vat - base * other_rate) <= ROUNDING_TOLERANCE:
                hint = (
                    f" The figure matches {round(other_rate * 100)}%. If another date sets "
                    f"the rate (the tax point, or the original invoice of a credit), supply "
                    f"vat_rate_date."
                )
            if difference > 0:
                errors.append(
                    f"VAT overstated: {vat} NIS exceeds {round(rate * 100)}% of the "
                    f"standard-rated base ({base} NIS = {expected_vat} NIS).{hint}"
                )
                if not net_given:
                    # Test the duty on the larger, fully standard-rated net.
                    net = round(max(net, total / (1 + rate)), 2)
            else:
                errors.append(
                    f"VAT mismatch: expected {expected_vat} NIS ({round(rate * 100)}% of "
                    f"{base}), got {vat} NIS.{hint} If part of "
                    f"this invoice is exempt or zero-rated, supply taxable_amount "
                    f"covering only the standard-rated portion (taxable_amount 0 for a "
                    f"wholly zero-rated invoice)."
                )
        elif abs(round(net + vat - total, 2)) > ROUNDING_TOLERANCE:
            errors.append(
                f"total_amount {total} NIS does not equal net_amount "
                f"{net} + vat_amount {vat}"
            )

    # A credit note must reference the invoice it reverses.
    if invoice.get("invoice_type") == 330 and not invoice.get(
        "original_invoice_number"
    ):
        errors.append(
            "Credit invoice (330) must reference the original invoice number"
        )

    # Check allocation number requirement.
    # customer_is_licensed_dealer and customer_requested_allocation are assumed true when
    # absent (the conservative reading for a B2B tax invoice). The statute (VAT Law
    # s.38(a1), s.47(a2)(1)) tests the amount BEFORE VAT only.
    inv_type = invoice["invoice_type"]
    # A 332 carries allocation only in the cash-basis case (spec section 2.4).
    if inv_type not in ALLOCATION_REQUIRED_TYPES or (
        inv_type == 332 and not invoice.get("proforma_cash_basis")
    ):
        return errors

    # Tax Authority API spec v2.0 s.1.2: the duty applies only when ALL of: amount above
    # threshold, a NON-ZERO VAT component, the customer is a licensed dealer, and the
    # customer requested a number. The special number on a reverse-charge replacement
    # (action=3) arises only inside the refusal procedure.
    threshold = get_allocation_threshold(inv_date.isoformat())
    no_duty = (
        negative
        or vat == 0
        or invoice.get("customer_is_licensed_dealer") is False
        or invoice.get("customer_requested_allocation") is False
        # 999999998 is the sentinel for a customer who does not deduct input VAT.
        or str(invoice.get("buyer_tin", "")).zfill(9) == "999999998"
    )
    required = bool(threshold) and not no_duty and net > threshold
    if threshold and not no_duty and not net_given and abs(net - threshold) <= ROUNDING_TOLERANCE:
        notes.append(
            f"The amount before VAT was derived from the total and is within "
            f"{ROUNDING_TOLERANCE} NIS of the threshold: supply net_amount"
        )

    alloc = invoice.get("allocation_number")
    # A number sent as a JSON integer has lost its leading zeros.
    if isinstance(alloc, int) and not isinstance(alloc, bool) and alloc > 0:
        alloc = str(alloc).zfill(9)
    same_dealer = str(invoice.get("buyer_tin", "")).zfill(9) == str(
        invoice.get("seller_tin", "")
    ).zfill(9)
    if required and not alloc and same_dealer:
        errors.append(
            "buyer_tin equals seller_tin: a request with the supplier's own number returns "
            "error 432. Enter the customer's number, unless this is a self-invoice, which "
            "needs no request"
        )
    elif required and not alloc:
        message = (
            f"Allocation number required: amount before VAT {net} NIS > threshold "
            f"{threshold} NIS (VAT Law s.38(a1), s.47(a2)(1)) for date {invoice['date']}; "
            f"this assumes the customer is a licensed dealer who requested a number. If "
            f"not, set customer_is_licensed_dealer or customer_requested_allocation to false"
        )
        if base < net and vat is not None and vat <= threshold * vat_rate_for(inv_date.isoformat()):
            message += (
                f". Mixed invoice: the Tax Authority FAQ (questions 45 and 48) says no number "
                f"is needed when the VAT is {round(threshold * vat_rate_for(inv_date.isoformat()))} NIS or less; the statute "
                f"does not say so"
            )
        if inv_date < date.today() - timedelta(days=365):
            message += (
                ". The invoice is more than a year old: the Tax Authority no longer accepts "
                "a request for it (error 434)"
            )
        errors.append(message)
    elif alloc and str(alloc).strip("0") == "":
        errors.append(
            "Allocation number is all zeros: a confirmation_number of 0 "
            "means the request was not approved"
        )
    elif alloc and not re.fullmatch(r"[0-9]{9}", str(alloc)):
        errors.append(
            f"Allocation number must be the 9 right-most digits of "
            f"the confirmation number, got {alloc!r}"
        )
    if required and inv_date > date.today() + timedelta(days=MAX_DAYS_AHEAD):
        errors.append(
            f"Invoice date {invoice['date']} is more than {MAX_DAYS_AHEAD} days "
            f"ahead of today: the Tax Authority rejects an allocation request "
            f"this early (error 435)"
        )

    return errors


def generate_example_invoice() -> dict:
    """Generate an example valid invoice for testing."""
    return {
        "seller_tin": "123456782",
        "seller_name": "Example Business Ltd",
        "buyer_tin": "987654324",
        "buyer_name": "Client Company Ltd",
        "invoice_type": 305,
        "invoice_number": "INV-2026-0001",
        "date": "2026-01-15",
        "net_amount": 15000,
        "vat_amount": 2700,
        "total_amount": 17700,
        "currency": "ILS",
        "allocation_number": "178091822",
        "items": [
            {
                "description": "Web development services",
                "quantity": 1,
                "unit_price": 15000,
                "amount": 15000,
            }
        ],
    }


def main():
    """Main entry point for invoice validation."""
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(1 if len(sys.argv) < 2 else 0)

    if sys.argv[1] == "--example":
        example = generate_example_invoice()
        print("Example invoice:")
        print(json.dumps(example, indent=2))
        print()
        errors = validate_invoice(example)
        if errors:
            print("VALIDATION FAILED:")
            for e in errors:
                print(f"  - {e}")
        else:
            print("VALIDATION PASSED")
        sys.exit(0)

    try:
        with open(sys.argv[1], encoding="utf-8-sig") as f:
            invoice = json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found: {sys.argv[1]}")
        sys.exit(1)
    except OSError as e:
        print(f"Error: Cannot read {sys.argv[1]}: {e.strerror}")
        sys.exit(1)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"Error: Invalid JSON: {e}")
        sys.exit(1)

    notes = []
    errors = validate_invoice(invoice, notes)
    for note in notes:
        print(f"NOTE: {note}")
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    else:
        print("VALIDATION PASSED")
        sys.exit(0)


if __name__ == "__main__":
    main()
