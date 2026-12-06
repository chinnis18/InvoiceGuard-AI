# Questions & Assumptions

Developer: Vankrothu Sowjanya

## 1. Questions for the council

All questions below remain unanswered because direct access to council stakeholders was unavailable. The assumptions are provisional and apply only to this prototype.

| Question for council | Assumption for prototype |
|---|---|
| Which formats, languages and layouts occur? | English PDF and image files, up to 10 MB and 10 PDF pages. |
| Which fields are mandatory? | Vendor, invoice number, dates, currency, totals and line items. |
| How are tax, rounding, discounts and credit notes handled? | Nonnegative subtotal plus tax, with a tolerance of 0.01. Unsupported cases require review. |
| What uniquely identifies a supplier? | Normalized vendor name for the prototype. Production requires a supplier ID. |
| Can we access historical payments? | No. Only locally recorded invoices are checked. |
| Who can approve invoices and override warnings? | The clerk confirms source comparison. No warning override or payment integration. |
| May invoice data leave council systems? | Only synthetic invoices are used in the demo. Real invoice processing through external AI requires explicit authorization. |
| What retention and access rules apply? | Production requires an agreed retention policy, authentication and access controls. |
| What accuracy and throughput are acceptable? | No agreed target. A larger representative dataset is required before rollout. |
| Which accounting system and export schema are required? | Generic JSON and CSV draft exports. |
| What happens when AI extraction fails? | The clerk must review incomplete or incorrect information before recording. |
| Should invoices be paid automatically? | No. The prototype does not initiate payments. |
| How should duplicate invoices be handled? | Display a warning and prevent duplicate recording through the review workflow. |

## 2. Design decisions and reasoning

### AI extraction

I initially used local template-based extraction. Testing revealed that this approach struggled with differently formatted invoices.

I integrated Gemini AI to improve extraction flexibility while retaining local template extraction as an option when no API key is configured.

### Financial validation

I chose deterministic Python validation instead of relying on AI to determine whether financial calculations are correct.

### Human verification

I included an original document preview, editable fields and a human verification step because automated checks alone cannot guarantee accuracy.

### Duplicate prevention

I used SQLite to demonstrate duplicate detection based on document fingerprints and supplier name combined with invoice number.

A production system would require access to historical invoices and a persistent shared database.

### Data privacy

Only synthetic invoices were used during development and testing. Real council documents must not be sent to an external AI service without appropriate authorization.

## 3. Questions I would prioritize before production

1. What are the council's data privacy and security requirements?
2. Can external AI services process supplier invoices?
3. What system contains historical invoices and payment records?
4. What invoice formats and exceptions are most common?
5. What level of extraction accuracy is acceptable?
6. Who is responsible for reviewing and approving invoices?

## 4. Scope limitations

InvoiceGuard AI is a proof-of-concept application, not a production payment system.

The assumptions and design decisions must be reviewed with council stakeholders before real-world implementation.