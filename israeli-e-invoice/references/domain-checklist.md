# Domain Coverage Checklist, israeli-e-invoice

Generated: 2026-09-15 (update-skill Phase 5.8 bootstrap). Reviewed again 2026-12-23: the statute, the API spec with its two addenda, the Tax Authority FAQ (all 59 questions, read in a browser) and the dealers' union notice were read. Rows not confirmed on a primary source are marked (unverified). The FAQ is administrative guidance; where it differs from the statute, the skill follows the statute.

## Must cover (core)

### Threshold schedule (VAT Law s.38(א1), accelerated schedule)

- [ ] M1 In 2024 every request was approved automatically; refusals are possible since 2025. Source: ITA FAQ 2. In compliance-timeline.md.
- [ ] M2 From May 2024: invoice amount before VAT above NIS 25,000 (first invoice date 5 May 2024: ITA FAQ 50). Source: API doc s.1.2; ITA FAQ 1.
- [ ] M3 From 1 Jan 2025: above NIS 20,000. Source: API doc s.1.2; ITA FAQ 1.
- [ ] M4 From 1 Jan 2026: above NIS 10,000 (accelerated). The API doc's original 2026/2027/2028 table (15,000 / 10,000 / 5,000) is SUPERSEDED and must not be used. Source: ITA FAQ 1.
- [ ] M5 From 1 Jun 2026 (in force): above NIS 5,000 before VAT. Source: VAT Law s.38(א1) on Nevo; Grant Thornton Israel; Ziv-Weinstein CPA.
- [ ] M6 Test basis: the statute (s.38(א1), s.47(א2)(1)) tests the amount before VAT only. The ITA FAQ (45, 48) is more lenient on mixed invoices, by VAT amount. The skill states both and keeps the statute as the default.
- [ ] M7 Temporal rule: the date of the invoice selects the threshold. Source: 2025 budget law s.18 (tax invoices issued from 1.1.2026); ITA FAQ 50; ITA directive VAT 01/2025.
- [ ] M8 Conditions for the duty (API doc s.1.2): amount before VAT above the threshold; non-zero VAT; the customer is an osek murshe; the customer requested a number. A number may be requested for any amount.
- [ ] M9 No lawful allocation number means the buyer cannot deduct input tax. Source: s.38(א1).

### Document types (API doc Table 2.5)

- [ ] M10 300 transaction invoice: no number.
- [ ] M11 305 tax invoice, 310 periodic, 320 tax invoice/receipt, 340 reservation: number.
- [ ] M12 330 credit tax invoice: no number.
- [ ] M13 332 pro forma: approval before payment for cash-basis dealers only; the tax invoice then sends action=4 with the same invoice_id; total capped at the approved amount, 5% tolerance. Source: API doc s.2.4; ITA FAQ 27, 28, 39.
- [ ] M14 345 agent tax invoice and 348 log command: allocation Yes. Source: ITA API spec v2.0 Table 2.5 (evidence shaam-document-type-codes-table-2-5, verified 2026-09-15).
- [ ] M15 Receipts, self-invoices, exempt-dealer documents: no number (secondary source).

### SHAAM API

- [ ] M16 v2 sandbox and production Approval endpoints on ita-api.taxes.gov.il; v1 ended 31/12/2024. Source: API doc s.1.1.2, s.2.3.
- [ ] M17 OAuth2 "User Restricted". Token lifetime and renewal: refresh token valid up to three months, single use. Source: ITA Open API guide.
- [ ] M18 Mandatory v2 fields, lowercase names (API Table 2.1), including invoice_reference_number; reverse charge sends action=3 with VAT 0.
- [ ] M19 Print the 9 right-most digits under "Allocation Number"; report them in PCN874. Source: API doc s.2.2.1.

- [ ] M19a Lookup v2 on ita-api in production too, issuer vat_number mandatory. Source: addendum 2.0 / 6.2026.
- [ ] M19b user_id or user_name mandatory (error 446). Source: API doc Table 2.1.
- [ ] M19c Request window: up to 30 days ahead (error 435 beyond a month), up to one year back. Source: ITA FAQ 10, 41; API doc error list.
- [ ] M19d Dealers' union: number required between members since 1.7.2026; monthly consolidated invoice allowed until 1.7.2027. Source: ITA notice 29.6.2026.

### Refusals and failures

- [ ] M20 Held invoice, four documented choices (the reverse charge goes through Approval, the others through the decision service): revoke; continue without a number with the printed caption; reverse charge with the customer's consent (same invoice_id, action=3, special number); hearing via the portal. Source: API doc s.2.2.2.
- [ ] M21 Hearing and objection timetable: hearing within 2 business days of the online notice, decision within 1 business day or deemed approved, objection within 30 days of the hearing, decision within 21 business days or deemed accepted, then appeal to the District Court; choosing not to attend turns the preliminary refusal into the decision (s.47(a4)(3)). Source: VAT Law s.47(a2)(3)(b) and s.47(a4)(4) to (6) on Nevo (evidence refusal-hearing-timetable).
- [ ] M22 Outage handling: emergency numbers cover an ITA system failure only; the local-failure options. Source: ITA FAQ 43 (browser read 2026-12-23).

### Validator

- [ ] M22a A credit invoice carries the VAT rate of the charge it corrects. Source: ITA interpretation instruction 01/2025.
- [ ] M22b No splitting of one transaction; copy, not a new original, for a late number; extension after six months. Source: ITA FAQ 54, 10; VAT Law s.116(a).
- [ ] M23 Type code against Table 2.5; threshold by issue date; non-zero VAT; 9-digit dealer numbers; payment_amount + vat_amount = payment_amount_including_vat.

## Should cover (advanced)

- [ ] S1 Line categories and credited lines as negative quantity (API Table 2.2).
- [ ] S2 Periodic invoice from delivery notes (API s.2.4 notes).
- [ ] S3 Dealers' union number and authorized third-party corporation fields (API Table 2.1 notes).
- [ ] S4 Manual invoice books: request through the ITA app or personal area.
- [ ] S5 Buyer-side retrieval services: details, confirmationNumber (6.2026 addendum) and the period service (6.2025 addendum). In the API reference.
- [ ] S6 Automating requests in invoicing software.
- [ ] S7 A proposal to remove the threshold ("from the first shekel"), reported in the press in July 2026: mention only as a proposal.

## Out of scope (explicit)

Reviewed 2026-12-23.

- VAT return filing and full PCN874 generation: a separate reporting workflow.
- Income-tax treatment: outside the allocation regime.
- Configuring a specific invoicing product: vendor-specific.
- ITA software registration certificates: a software-house process. The API reference notes one related duty, uniform-file API support from 1.1.2027.
- Litigating a refusal, and drafting an objection or appeal: not produced by this skill.
- Palestinian-customer "I" invoices: not yet in the uniform file.
- Customs and import documents: customs rules, not s.38(א1).
- Rate limits, MultiApproval batch cap, idempotency after timeout, cancelling an already-allocated invoice: an ordinary integrator WOULD ask, but no ITA source read by 2026-12-23 publishes them (the FAQ says only that a number issued by mistake in the web application cannot be cancelled and is simply not used). The skill should say so rather than stay silent.

## Authoritative sources

- VAT Law 1975 ss.38(א1), 47(א1), Nevo: https://www.nevo.co.il/law_html/law00/72813.htm
- ITA API Description v2.0 (7.2024): https://www.gov.il/BlobFolder/generalpage/israel-invoice-160723/he/vat_software-houses-180724-en.pdf
- ITA software-house documents and addenda: https://www.gov.il/he/pages/israel-invoice-160723
- ITA Israel-Invoice FAQ: https://www.gov.il/he/pages/faq_israel_invoice
- ITA dealers' union notice: https://www.gov.il/he/pages/pa290626-2
- Grant Thornton Israel: https://www.grantthornton.co.il/insights1/tax-insignths/2026/From_June_the_allocation_number/
