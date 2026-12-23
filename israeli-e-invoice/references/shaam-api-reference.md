# SHAAM Allocation API Reference (Israeli Tax Authority)

> **Always confirm against the current ITA spec before integrating.** Authoritative sources: the "Israel Invoice Model API" spec (v2.0, 7/2024), its addenda of 6/2025 (supplier invoices for a period) and 6/2026 (invoice lookup v2), and the ITA OpenAPI User Guide at <https://secapp.taxes.gov.il/OpenApiUserGuide/OpenApiUserGuide.pdf>. Newer documents are published at <https://www.gov.il/he/pages/israel-invoice-160723>. The values below were read on 2026-12-23.

## Hosts
- **Allocation, invoice decision and invoice lookup (v2):** `https://ita-api.taxes.gov.il`, sandbox and production.
- **Supplier invoices for a period:** sandbox on `https://ita-api.taxes.gov.il`, production on `https://openapi.taxes.gov.il`.
- **OAuth2 (long-lived token), sandbox:** `openapi.taxes.gov.il/shaam/tsandbox/longtimetoken/oauth2/authorize` and `.../oauth2/token`.

The production lookup used to run on `openapi.taxes.gov.il` (v1). The 6/2026 addendum announces the changed production routing for v2, so check the host in existing code.

## Authentication
- **Method:** OAuth2 "User Restricted" (token-based). There is NO per-request TLS client certificate.
- **Token:** the sandbox paths above are printed in the Tax Authority's Open API guide. The developer portal documents which token type and address each service needs; take the production address from there rather than guessing it. A refresh token is valid for up to three months and for one use: each refresh returns a new one to store.
- **Software identity travels in the request body, not the auth header:**
  - `accounting_software_number` (mandatory): the registration certificate number of the accounting software in the ITA software registry. If no registration certificate exists, send the company number / ID of the document producer.
  - `client_software_key` (optional): the invoice issuer's client key with the software publisher.

## Endpoints

| Service | Sandbox | Production |
|---------|---------|------------|
| Allocation (single) | `POST https://ita-api.taxes.gov.il/shaam/tsandbox/Invoices/v2/Approval` | `POST https://ita-api.taxes.gov.il/shaam/production/Invoices/v2/Approval` |
| Allocation (batch) | `POST https://ita-api.taxes.gov.il/shaam/tsandbox/Multi-invoices/v2/MultiApproval` | `POST https://ita-api.taxes.gov.il/shaam/production/Multi-invoices/v2/MultiApproval` |
| Lookup: invoice details by allocation number | `https://ita-api.taxes.gov.il/shaam/tsandbox/invoice-information/v2/details` | `https://ita-api.taxes.gov.il/shaam/production/invoice-information/v2/details` |
| Lookup: allocation number by invoice details | `https://ita-api.taxes.gov.il/shaam/tsandbox/invoice-information/v2/confirmationNumber` | `https://ita-api.taxes.gov.il/shaam/production/invoice-information/v2/confirmationNumber` |
| Supplier invoices for a period | `https://ita-api.taxes.gov.il/shaam/tsandbox/MultiInvoiceInformationApi/v1/Details` | `https://openapi.taxes.gov.il/shaam/production/MultiInvoiceInformationApi/v1/Details` |

The lookup and period services are for the customer side (the invoice recipient). They take a JSON request body; the documents do not name the HTTP method.

- `v2/details` requires `customer_vat_number`, `confirmation_number` (type A30: the full number or its 9 right-most digits) and `vat_number` (the issuer, mandatory since v2).
- `v2/confirmationNumber` requires `customer_vat_number`, `vat_number`, `payment_amount`, `vat_amount` and `invoice_date`; sending `invoice_reference_number` is recommended.

V1 (`Invoices/v1/Approval`) was the transitional version and is superseded by V2. All v2 input field names are lowercase.

### Request Allocation Number
```
POST https://ita-api.taxes.gov.il/shaam/production/Invoices/v2/Approval
Content-Type: application/json
Authorization: Bearer {oauth2_user_restricted_token}

{
  "invoice_id": "INV-2026-0001",
  "invoice_type": 305,
  "vat_number": 123456782,
  "user_id": 123456782,
  "invoice_reference_number": "2026-0001",
  "customer_vat_number": 987654324,
  "invoice_date": "2026-01-15",
  "invoice_issuance_date": "2026-01-15",
  "accounting_software_number": 4324243,
  "amount_before_discount": 15000,
  "discount": 0,
  "payment_amount": 15000,
  "vat_amount": 2700,
  "payment_amount_including_vat": 17700
}

Success response:
{
  "status": 200,
  "message": "Invoice approved",
  "confirmation_number": "20240627231846297178091822",
  "approved": true
}
```

Field notes: `user_id` (N9) or `user_name` (A25) identifies the operator and at least one is mandatory. `vat_number` and `customer_vat_number` are numeric (N9). In a dealers' union send the member's own number in `vat_number`, not the union's, and the union number in `union_vat_number`. `action` is 3 for a reverse-charge replacement (with `vat_amount` 0) and 4 for a tax invoice that originates from a preliminary document (332).

The allocation number is the `confirmation_number` field, a long numeric string (26 digits in the spec's examples), not a "SHAAM-2026-..." token. Print the **9 right-most digits** on the invoice under the heading "Allocation Number" (Mispar Haktzaa). A not-approved response returns `"confirmation_number": "0"`, `"approved": false`, with error details in `message.errors[]`.

## Error Codes
| Code | Meaning |
|------|---------|
| 400 | Bad request structure |
| 401 | Authentication failed (token invalid or expired) |
| 403 | No permission to access this service; check the permission for the service |
| 404 | No resource matches the requested URI; check the URI |
| 406 | Server cannot fulfil the request; check permission for the vat_number (or customer_vat_number in the paragraph-3 case) |
| 422 | Validation errors in invoice data |
| 500 | SHAAM server error |

**Application error codes are NOT HTTP statuses.** Read them in `message.errors[]`,
together with `approved` and `confirmation_number`. In the single
Approval service input errors arrive with HTTP 400, and a valid request that was not
approved (460, 461, 462) arrives with HTTP 200. MultiApproval returns HTTP 200 as soon
as one invoice was processed without an input error, so rejected invoices (for example
434, 435 or 446) can sit inside a 200 response: check every entry.

| Code | Meaning |
|------|---------|
| 431 | VAT number is incorrect |
| 432 | Customer number is invalid: returned when the customer's osek/company number is missing, or when the supplier's own number was placed in the customer field. Use the sentinel `999999998` for a customer who does not deduct input VAT |
| 434 | Invoice date is too old for approval |
| 435 | Invoice date is more than a month ahead |
| 446 | Neither `user_id` nor `user_name` was sent |
| 460 | Data is correct but the invoice is not approved |
| 461 | The unapproved invoice exists and no decision was sent: show the user the alternatives |
| 462 | The unapproved invoice exists and the decision was sent: no further action |
| 463 | Decision service: no matching unapproved invoice found |
| 470 / 471 | Period service: narrow the date range (470 also suggests sending `vat_number`) |
| 472 | Lookup and period services: cannot retrieve information |

Treating 460 as a transport error makes an integration retry a request that can
never succeed. Treat it as a business outcome and follow the refusal procedure.

## Developer Resources
- OpenAPI User Guide (auth + onboarding): <https://secapp.taxes.gov.il/OpenApiUserGuide/OpenApiUserGuide.pdf>
- Documentation is primarily in Hebrew.

## Invoice-decision service (reporting the chosen alternative)

When a request is refused, the issuer reports the chosen alternative:

| Alternative | Production |
|-------------|------------|
| Cancel the request (a hearing can no longer be requested afterwards) | `https://ita-api.taxes.gov.il/shaam/production/InvoiceDecisionApi/v1/Cancel` |
| Continue without an allocation number | `https://ita-api.taxes.gov.il/shaam/production/InvoiceDecisionApi/v1/Continue` |
| Apply for a hearing | `https://ita-api.taxes.gov.il/shaam/production/InvoiceDecisionApi/v1/FurtherObjection` |

For the sandbox replace `production` with `tsandbox`. The reverse charge is not
reported here: send it to the Approval service with `action` 3.

## Onboarding

Register the company in the Tax Authority's developer portal. The sandbox comes first and
needs no documents. Production needs signed registration documents and the Tax Authority's
approval, which arrives by e-mail. Allow time for this before promising an integration date.
A business that only needs numbers for its own invoices can use its invoicing software or
the Tax Authority's web application instead.

From 1 January 2027 the Tax Authority also requires accounting software that must be
registered to support sending the uniform-structure file (mivne achid) by API as soon
as it is produced, as a condition of registration (notice of 16 July 2026). This is
separate from allocation numbers.
