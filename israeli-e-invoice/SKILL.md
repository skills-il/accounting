---
name: israeli-e-invoice
description: Generate, validate, and manage Israeli e-invoices (hashbonit electronit) per Tax Authority (SHAAM) standards. Use when user asks to create Israeli invoices, request allocation numbers, validate invoice compliance, or asks about "hashbonit", "e-invoice", "SHAAM", "allocation number", or Israeli invoicing requirements. Uses the official SHAAM document type codes including transaction invoice (300), tax invoice (305), periodic tax invoice (310), tax invoice/receipt (320), credit invoice (330), and proforma (332). Do NOT use for general accounting, bookkeeping, or non-Israeli invoice formats.
license: MIT
compatibility: Requires network access for SHAAM API calls. Works with Claude Code, Claude.ai, Cursor.
---

# Israeli E-Invoice

## Legal notice

This is a free information tool operated by an AI model. It explains the tax rules and helps you organise your own figures. All of its outputs are produced automatically by an AI model, with no involvement, review, or approval by a tax adviser or accountant. The output is not a tax opinion, not a return prepared by a licensed representative, and not professional advice, but a general calculation and explanation only: it does not examine the full extent of your income or your complete documents. An AI model may err, omit data, or present a wrong conclusion.

Any form or text this tool produces is an automatic draft for your personal preparation only, and is not a filed return. Responsibility for reporting and for paying the tax is yours, the binding computation is the Tax Authority's, and representation before the Tax Authority is reserved to those permitted by law. This tool is not a substitute for advice that takes account of the particular circumstances and needs of each person. Consult a tax adviser or accountant before filing or paying. All use of its output is the user's sole responsibility.


## Instructions

### Step 1: Determine Invoice Type
Ask the user what type of document they need:

These are the official SHAAM "Israel Invoice" document type codes (Table 2.5 of the Tax Authority API spec). Do NOT guess codes; the numbers below are the canonical ones.

| Code | Hebrew | English | Allocation # | When to Use |
|------|--------|---------|--------------|-------------|
| 300 | heshbon / heshbon iska | Transaction Invoice | No | Demand for payment, not a tax invoice |
| 305 | hashbonit mas | Tax Invoice | Yes (above threshold) | B2B sales, services |
| 310 | hashbonit mas tkufatit | Periodic Tax Invoice | Yes (above threshold) | Aggregated periodic billing |
| 320 | hashbonit mas / kabala | Tax Invoice / Receipt | Yes (above threshold) | Sale with immediate payment |
| 330 | hashbonit mas zikui | Credit Invoice | No | Refunds, corrections, returns |
| 332 | heshbon iska / proforma | Proforma Invoice | Yes (cash-basis, see references) | Quotes, pre-billing |

A plain payment receipt (kabala) is not part of the allocation document set and never needs an allocation number. The v2 spec adds reservation tax invoice (340), agent tax invoice (345), and the log command (348). There is no code 400 and no "self-billing" code in this taxonomy.

### Step 2: Collect Required Fields
For all invoice types, gather:
- **Seller details:** Business name, TIN (mispar osek), address, phone
- **Buyer details:** Business name (or individual), TIN (if B2B), address
- **Transaction:** Date, item descriptions, quantities, unit prices
- **Payment:** Method (cash, transfer, check, credit card), terms

### Step 3: Calculate VAT
- Standard Israeli VAT rate: **18%** (unchanged for 2026)
- VAT calculation: `vat_amount = net_amount * 0.18`
- Total: `gross_amount = net_amount + vat_amount`
- The rate follows the tax point, not the day the document is typed. A credit invoice uses the rate of the charge it corrects: a credit for a charge billed at 17% (until 31 December 2024) is also issued at 17%, on its own document, even today (Tax Authority interpretation instruction 01/2025)
- For an osek patur there is no VAT line. Issue a plain receipt (kabala). Do NOT use 320: that code is "tax invoice / receipt", a tax-invoice type that requires an allocation number, and an osek patur may not issue a tax invoice at all

### Step 4: Check Allocation Number Requirement
Determine if an allocation number is needed:
- **Required if ALL FOUR conditions hold** (Tax Authority API spec, section 1.2; in the statute, VAT Law s.47(a2)(1) obliges the dealer to request one "לפי דרישת הקונה", at the buyer's demand, and not for a zero-rated transaction): (1) the amount BEFORE VAT is above the current threshold; (2) the invoice includes a NON-ZERO VAT component, so a zero-rated invoice or one covering only exempt transactions needs no number; (3) the customer is an osek murshe (licensed dealer); (4) the customer has requested an allocation number. The document type must also be one that carries allocation: tax invoice (305), periodic tax invoice (310), tax invoice/receipt (320), proforma (332), and the v2 codes (340, 345, 348). A number MAY still be requested for any amount and any customer, including credits, but none is given for a zero-rated or wholly exempt invoice.
- **Test the amount BEFORE VAT, as the statute does.** Both the duty to request a number (VAT Law s.47(a2)(1): a transaction "שסכומה, בלא המס, עולה" on the threshold) and the bar on deducting input VAT (s.38(a1)) are measured on the amount before VAT, not on the VAT amount. Do not convert the threshold into a VAT-amount figure and test that instead: on a mixed invoice with an exempt component the two give different answers, and the statute uses only the amount before VAT. The Tax Authority's own FAQ (questions 45 and 48, read 2026-12-23) is more lenient on a mixed invoice: it says a number is needed only when the VAT is above 900 NIS (from 1 June 2026; 1,800 NIS from January 2026 and 3,600 NIS in 2025), and that below this the buyer may deduct without one. The statute does not say this, and the Tax Authority directive of 7 December 2025 repeats the before-VAT test. Tell the user both: a supplier should request a number, which is always allowed; a buyer holding such an invoice without one should show the FAQ answer to their accountant before giving up the deduction. Always ask whether a quoted figure includes VAT, since a VAT-inclusive figure can sit above the threshold while the amount before VAT does not.
- **Threshold timeline** (set by the Economic Arrangements Law 2023-2024 and brought forward by the 2025 budget law; the API spec still prints the old table with 15,000 for 2026, do not use it):
  - From 5 May 2024 to Dec 2024 (an invoice dated up to and including 4 May 2024 needs no number): net > 25,000 NIS
  - Jan 2025 to Dec 2025: net > 20,000 NIS
  - Jan 2026 to May 2026: net > 10,000 NIS
  - **June 1, 2026 onwards (in effect): net > 5,000 NIS**
  - No further reduction is in the statute (checked 23 December 2026). The press reports that the Finance Ministry is considering a requirement for every B2B invoice "from the first shekel". That is a proposal, not law, so do not tell a user a further cut is scheduled. For an invoice dated 2027 or later, re-check section 38(a1) first.
- **Not required for:** transaction invoices (300), credit invoices (330), plain receipts (kabala), and any invoice at or below the threshold. The ITA has confirmed several cases that trip people up:
  - Credit notes (330) never need one, at any amount and for any reason.
  - An ordinary self-invoice (heshbonit atsmit) does not need one.
  - Debit notes (hoda'at hiyuv) that the customer issues to the supplier do not need one, because they reduce the input-VAT claim.
  - A cancellation document for a payment demand does not need one.
  - A customer who does not deduct input VAT (a private individual, or a malkar or financial institution that is not offsetting) does not oblige the supplier to request one. You may still request one for such a customer, and the Tax Authority recommends requesting on every invoice for process uniformity; in that case put the sentinel 999999998 in the customer-number field.
  - Invoices between members of the same dealers' union (ichud oskim) are NOT exempt. Since 1 July 2026 they need a number under the same conditions. Until 1 July 2027, members who have not finished the technical changes may instead issue each member one consolidated monthly tax invoice, with full VAT, one allocation number and an attached list of the transactions. After that date every invoice needs its own request.
  - A zero-rated or wholly exempt invoice carries no duty. The one zero-rated invoice that DOES carry a number is the reverse-charge replacement issued inside the refusal procedure (see below), which receives a SPECIAL allocation number; do not generalise it to ordinary zero-rated sales.

**Do not split an invoice to stay under the threshold.** The Tax Authority treats splitting one transaction with one tax point into several invoices as a breach of the VAT Law and the bookkeeping rules (FAQ, question 54). Do not help a user do it.

**June 2026 transition warning:** The threshold dropped from 10,000 NIS to 5,000 NIS on June 1, 2026. Any allocation-required invoice (305/310/320/340/345/348) issued on or after June 1, 2026 whose amount before VAT is above 5,000 NIS, where the buyer is an osek murshe who requests a number, MUST carry one, otherwise the buyer cannot deduct input VAT (s.38(a1)). The date of the invoice decides, not the date of the deal: the 2025 law applies the new steps to tax invoices issued from 1 January 2026, and the Tax Authority words the earlier steps by the date the invoice bears. The date is not a free choice, because the invoice must be issued within 14 days of the tax point.

If allocation number IS required:
1. Tell the user to request it from SHAAM before issuing. A late request is possible (see Request timing), but the buyer cannot deduct until the number arrives
2. Most users need no code. Up-to-date invoicing software sends the request by itself. Otherwise the Tax Authority's web application issues the number after registration in its personal area (ezor ishi): enter the invoice number, the customer's number, the amount before VAT, the VAT and the date. An employee or bookkeeper needs an authorisation for "Israel Invoice" there
3. For a user who builds software, provide the API call structure (see references/shaam-api-reference.md)
4. The allocation number must appear on the printed/sent invoice

### Step 5: Generate Invoice Document
Prepare a draft with all fields formatted per Israeli standards. It is a draft to enter into the user's invoicing software or invoice book, not a document to send as the invoice:
- On a tax invoice (305/310/320/340/345): the title "חשבונית מס", the words "עוסק מורשה" with the seller's registration number, and the word "מקור" on the original only. A receipt, a transaction invoice (300) and a preliminary document (332) never carry the title "חשבונית מס"
- Date as DD/MM/YYYY (a Hebrew date can be added if the user wants one)
- Amounts in NIS (New Israeli Shekel)
- VAT breakdown as separate line
- The buyer's registration number on a tax invoice (VAT Law s.47(b))
- Sequential invoice number from seller's series
- Allocation number (if applicable)

### Step 6: Validate
Run validation checks:
1. All required fields present
2. TIN format valid (9 digits with check digit)
3. VAT calculation correct
4. Invoice number sequential
5. Date is parseable and consistent with the transaction
6. Allocation number present where all four conditions hold (amount before VAT above the threshold, non-zero VAT, an osek murshe customer who requested one)

If validation fails, report specific errors and how to fix them.

## When the request fails or is refused

The allocation number is returned immediately in the normal case. Two failure modes have documented procedures, and they are handled differently.

**The Tax Authority refuses (substantive refusal).** Under VAT Law s.47(a2)(3) the Tax Authority may refuse a request where there is reasonable ground to suspect the invoice would be issued unlawfully. The issuer then has four documented alternatives: cancel the request; continue the transaction WITHOUT an allocation number; continue and offer the buyer a reverse charge (available only where the buyer is a registered osek murshe); or apply to the control unit and set a hearing. Warn before a cancellation: after the invoice is cancelled a hearing can no longer be requested, while continuing without a number or choosing the reverse charge keeps that right. The reverse-charge route has a specific mechanic. The supplier cancels the held invoice by storno and re-requests with a zero-rate invoice that keeps the SAME invoice_id as the original, a different reference number, and the value 3 in the action field; that request returns a special allocation number, and the printout carries the caption "בגין חשבונית זו לקוח חייב לדווח חשבונית עצמית" (the customer must self-report this invoice) (API spec s.2.2.2). In the statute's terms (s.47(a3)), the buyer issues a tax invoice in its own name bearing that number and reports the transaction, while the supplier's zero-rate invoice states that it was issued under that subsection. If you continue without a number instead, the invoice must carry the prominent sentence "אין לנכות מס תשומות בגין חשבונית זו" (no input tax may be deducted on this invoice). Report cancel, continue or hearing through the invoice-decision service (Cancel / Continue / FurtherObjection); the reverse charge is not reported there, because it goes through the Approval service with action 3. If a hearing ends in approval, send a new allocation request with the same invoice_id to receive the number. The hearing timetable is set by statute (VAT Law s.47(a2)(3)(b) and s.47(a4)): the hearing is set within 2 business days of the online notice; if the applicant chooses not to attend, the preliminary refusal becomes the decision, and the 30 days for an objection run from the date set for the hearing; a decision not given within 1 business day of the hearing counts as approval; a refusal can be objected to within 30 days of the hearing; the director must decide the objection within 21 business days or it counts as accepted; the decision on the objection can be appealed to the District Court. Explain these alternatives and dates only: do not draft hearing arguments, an objection or an appeal, and suggest contacting a tax adviser, accountant or lawyer before the deadline.

**The system is down (technical failure).** The emergency-number arrangement covers a significant failure of the Tax Authority's own systems, NOT a local connectivity problem. For a local failure the issuer has three options: request the number through the standalone web application; wait for the fault to clear, within the period the law allows for issuing the invoice; or issue the invoice without a number and request one retroactively once the fault is fixed. The waiting option is bounded by the period the law allows for issuing the invoice, up to 14 days from the tax point.

**Request timing.** According to the Tax Authority FAQ (questions 10 and 41, read 2026-12-23), a number can be requested for an invoice dated up to 30 days after the request, and retroactively up to one year after the invoice date. The API rejects a date further ahead with error 435 and one that is too old with error 434. A number can also be requested after the invoice is issued (VAT Law s.47(a2)(4)), but that does not change the deadline in s.38(a) for the buyer to deduct the input VAT within six months of the invoice date. After six months the buyer must first ask the VAT office to extend the period (s.116(a)), which is at its discretion. For a late number do not issue a new original: send a copy marked "העתק" (copy) that shows the number. With an invoice book, give the buyer the number to write on the original. The buyer keeps both documents.

**Cash-basis dealers: approval before payment.** A dealer who issues the tax invoice only once paid can request approval on the preliminary document (332). That document shows the number with the note "לא ניתן לקזז מס תשומות בגין מסמך זה" (input tax cannot be offset on this document). When payment arrives, send a separate request for each tax invoice with action 4 and the invoice_id of the preliminary document. One 332 can cover several tax invoices up to its approved amount, but one tax invoice that combines several 332 documents counts as a new request, not as already approved. If the final amount differs, for example because of the exchange rate, the FAQ (question 27) allows up to 5% above the approved amount, but the buyer deducts no more VAT than the amount registered in the system. A refused 332 has the same alternatives, except the reverse charge.

## Integration details that commonly break

- **Customer number is mandatory.** Omitting the customer's osek or company number returns error 432 ("מספר הלקוח אינו תקין"). The same error is returned if the supplier's own number is placed in the customer field.
- **Customers who do not deduct input VAT** are represented by the sentinel value `999999998` in the customer-number field.
- **The operator must be identified.** Every allocation request needs `user_id` or `user_name` (at least one); without both it fails with error 446.
- **The lookup service moved.** Version 2 (June 2026 addendum) runs on `ita-api.taxes.gov.il` in production too, and requires the issuer's `vat_number`. Code that still calls the v1 lookup on `openapi.taxes.gov.il` is out of date.
- **460 is not an HTTP status.** The Approval service returns HTTP 200 when the data is valid but the invoice is not approved. Check the `approved` field and the `confirmation_number`: an application error code such as 460 means the data was well-formed but the invoice was not approved. Treating 460 as a transport error will make an integration retry a request that will never succeed.
- **Print the last 9 digits.** The confirmation number returned is long; what goes on the invoice is the shortened allocation number, its 9 right-most characters, under a clear heading.
- **The allocation number's real destination is the PCN 874 detailed report**, on both the output and the input side. Printing it on the invoice is necessary but not sufficient.

## Examples

### Example 1: Simple B2B Tax Invoice
User says: "Create a tax invoice for a web development project, 15,000 NIS to ABC Ltd"
Actions:
1. Identify: Tax Invoice (type 305). Confirm the 15,000 is before VAT; it is above the 5,000 threshold, so an allocation number is needed if ABC Ltd is an osek murshe and asks for one, which a business customer usually does
2. Collect: Seller and buyer details
3. Calculate: Net NIS 15,000 + VAT NIS 2,700 = Total NIS 17,700
4. Guide: Request allocation number from SHAAM
5. Generate: Draft for the user's invoicing software
Result: A checked draft with the required fields and allocation number guidance

### Example 2: Small B2C Receipt
User says: "I need a receipt for a 500 NIS cash payment"
Actions:
1. Identify: a plain receipt (kabala) confirming payment. Receipts are not part of the allocation document set, so no allocation number is needed (and the 320 tax-invoice/receipt code is only for a combined tax-invoice-plus-receipt, not a standalone receipt).
2. Collect: Seller and buyer details
3. Generate: Receipt document
Result: Simple receipt, no allocation number required

### Example 3: Credit Invoice for Refund
User says: "I need to issue a credit note for invoice #1234, partial refund of 3,000 NIS"
Actions:
1. Identify: Credit Invoice (type 330)
2. Reference: Original invoice #1234
3. Calculate: ask whether the 3,000 includes VAT and which rate invoice #1234 used, then reverse VAT at that same rate. At 18%, 3,000 before VAT is 540 VAT and 3,540 in total
4. Note: credit invoices (330) do not require an allocation number, but they must reference the original invoice
Result: Credit invoice referencing original, with correct VAT reversal

## Bundled Resources

### Scripts
- `scripts/validate_invoice.py` -- Validates Israeli e-invoice JSON against SHAAM requirements: checks required fields, TIN (mispar osek) format and check digit, invoice type codes, VAT and total arithmetic, allocation number thresholds, tax invoices wrongly issued by an exempt dealer (`seller_is_exempt_dealer`), and, when a number is required, invoice dates more than 30 days ahead. Also referenced in Troubleshooting below. Run: `python scripts/validate_invoice.py --help`

### References
- `references/shaam-api-reference.md` -- SHAAM (Tax Authority) API endpoints for requesting allocation numbers, OAuth2 authentication setup, and request/response formats. Consult when integrating with the SHAAM e-invoice API. Also referenced in Step 4 above.
- `references/invoice-types.md` -- Complete listing of the SHAAM document type codes (300, 305, 310, 320, 330, 332, and the v2 codes 340/345/348) with required fields per type, VAT applicability, and allocation number requirements. Consult when determining which invoice type to use.
- `references/compliance-timeline.md` -- Progressive e-invoice mandate timeline under the Economic Arrangements Law 2023-2024 (amending the VAT Law), showing the threshold reductions from 25,000 NIS down to 5,000 NIS. Consult when checking current allocation number thresholds.

## Gotchas

- Israel's e-invoice system is managed by SHAAM (the Tax Authority's technology arm), which assigns allocation numbers (mispar haktzaa). Agents may skip the number on an invoice that meets the four conditions in Step 4, and the buyer then cannot deduct the input VAT.
- Israeli TIN (Tax Identification Number) for individuals is 9 digits with a check digit algorithm. Agents may not validate the check digit and accept invalid TINs.
- The distinction between cheshbonit mas (tax invoice, type 305) and cheshbonit mas/kabala (tax invoice-receipt, type 320) is critical. Agents may use them interchangeably, but they have different legal implications for payment timing.
- The allocation service takes a JSON request in SHAAM's own format, not a Peppol or UBL document. Agents may build a European e-invoice file that the service does not read.
- Credit notes (cheshbonit zikui) in Israel must reference the original invoice number. Agents may generate standalone credit notes without the required linkage.


## Reference Links

| Source | URL | What to Check |
|--------|-----|---------------|
| Israel Tax Authority - Israel Invoice API spec v2.0 (PDF) | https://www.gov.il/BlobFolder/generalpage/israel-invoice-160723/he/vat_software-houses-180724-en.pdf | Allocation conditions, document type codes, refusal alternatives, endpoints |
| SHAAM API (sandbox + production) | https://ita-api.taxes.gov.il | Allocation-number API endpoints |
| Tax Authority Israel-Invoice FAQ | https://www.gov.il/he/pages/faq_israel_invoice | Authoritative answers on thresholds, refusals, exemptions |
| VAT Law (Nevo) | https://www.nevo.co.il/law_html/law00/72813.htm | Sections 38(a1) and 47(a2) to (a4): the threshold, the duty at the buyer's demand, refusals, hearings |
| Tax Authority - software-house documents | https://www.gov.il/he/pages/israel-invoice-160723 | Newer API addenda and updates |

## Troubleshooting

### Error: "Invalid seller TIN format" / "Invalid buyer TIN format"
Cause: Israeli TIN (mispar osek) must be exactly 9 digits with valid check digit
Solution: Verify the number with the check digit algorithm. Run scripts/validate_invoice.py for validation.

### Error: "Allocation number required"
Cause: the invoice's amount before VAT exceeds the current threshold for mandatory allocation, and the other conditions also hold (non-zero VAT, a licensed-dealer customer who requested a number)
Solution: Request allocation number from SHAAM API before issuing invoice. See Step 4.

### Error: "VAT mismatch" / "VAT overstated"
Cause: Using incorrect VAT rate (rate changes periodically)
Solution: Verify current rate at the Tax Authority website. Standard rate is 18% from 1 January 2025 (17% until 31 December 2024), unchanged for 2026. For a credit of a 17% charge, or a January 2025 invoice whose tax point was in 2024, 17% is correct: pass `vat_rate_date` to the script.

### Wrong invoice type chosen
Cause: Wrong invoice type selected for the transaction
Solution: Review the invoice type table in Step 1. Common mistake: using type 305 (tax invoice) when 320 (tax invoice/receipt) is needed for immediate payment.