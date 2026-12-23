# Israeli E-Invoice Mandate Timeline

## Legal Basis
The allocation-number requirement was enacted by the Economic Arrangements Law for budget
years 2023-2024 (Chok HaHitiyalut HaKalkalit, 5783-2023), which amended the VAT Law (Chok Maam):
section 47 governs the duty to obtain an allocation number on issuing a tax invoice, and section 38
makes the allocation number a condition for the buyer to deduct input VAT. It is a graduated
requirement that lowers the threshold year by year. (There is no "Amendment 157"; that citation was
incorrect.) The 10,000 and 5,000 steps of 2026 come from the 2025 budget law (Law for
Achieving the Budget Targets and Implementing the Economic Policy for the 2025 Budget Year,
5785-2025, sections 17-18), which applies to
tax invoices issued from 1 January 2026. The original plan reached 5,000 NIS only in 2028, and the
API spec v2.0 (section 1.2) still prints that superseded table.

In 2024 every request was approved automatically. Since 2025 the Tax Authority may refuse one.

## Progressive Threshold Reduction

| Effective Date | Threshold | Applies To |
|---------------|-----------|------------|
| May 5, 2024 | net > 25,000 NIS | Tax invoices (305, 310, 320, 340, 345, 348) |
| January 1, 2025 | net > 20,000 NIS | Tax invoices (305, 310, 320, 340, 345, 348) |
| January 1, 2026 | net > 10,000 NIS | Tax invoices (305, 310, 320, 340, 345, 348) |
| June 1, 2026 | net > 5,000 NIS | Tax invoices (305, 310, 320, 340, 345, 348) (in effect) |

NOTE: No further reduction is in the statute (VAT Law s.38(a1), read 2026-12-23). The
press reports that the Finance Ministry is considering allocation numbers for every B2B
invoice "from the first shekel". That is a proposal, so do not present a further cut as
scheduled. Re-check s.38(a1) for an invoice dated 2027 or later.

## Dealers' Unions (ichud oskim)

| Period | Rule for invoices between members of the same union |
|--------|------------------------------------------------------|
| From July 1, 2026 | A number is required under the same conditions as for any other customer |
| Until July 1, 2027 | A member that has not finished the technical changes may issue each other member one consolidated monthly tax invoice, with full VAT, one allocation number and an attached list of its transactions |
| After July 1, 2027 | A separate request for every tax invoice |

Source: Tax Authority notice of 29 June 2026, <https://www.gov.il/he/pages/pa290626-2>.

## What "Above Threshold" Means
- The statute tests the **amount before VAT** (VAT Law s.38(a1) for the deduction bar, s.47(a2)(1) for the duty to request at the buyer's demand): it is measured on the amount before VAT, not on the VAT amount. Do not convert the threshold into a VAT-amount figure. For a mixed invoice the Tax Authority FAQ (questions 45 and 48) says a number is needed only when the VAT is above 900 NIS (from 1 June 2026). That is administrative guidance the statute does not contain, so the safe course for a supplier is to request a number
- Credit invoices (330) do not require an allocation number
- Multiple items on one invoice: total is what matters

## Penalties for Non-Compliance
- Buyer cannot deduct the input VAT on an invoice that needed a number and has none
- The disallowed input VAT is deducted automatically from the inputs reported in the detailed report
- The Tax Authority FAQ (question 30) describes deducting input VAT on an invoice that needed a number and has none as an offence under the VAT Law
- (No published schedule of administrative fines specific to this requirement was found; do not quote a fine amount)

## Exemptions
- The duty applies only when four conditions ALL hold (Tax Authority API spec v2.0, section 1.2): the amount before VAT is above the threshold; the invoice includes a non-zero VAT component; the customer is a licensed dealer (osek murshe); and the customer has requested an allocation number. A number may still be requested for any amount and any customer, including credits, but none is given for a zero-rated or wholly exempt invoice.
- Zero-rated invoices, and invoices covering only exempt transactions: no allocation required (no VAT component). The special number on a reverse-charge replacement invoice arises only inside the refusal procedure.
- Plain payment receipts (kabala): Never require allocation (not part of the allocation document set)
- Transaction invoices (type 300): Never require allocation (a demand for payment, not a tax invoice)
- Credit invoices (type 330): Do not require allocation
- Transactions below current threshold: No allocation required
