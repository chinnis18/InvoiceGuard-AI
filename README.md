# InvoiceGuard AI: Vankrothu Sowjanya

## The problem, in my words

The city council receives hundreds of supplier invoices every week. Employees manually enter invoice information into the payment system, which takes time and can lead to incorrect entries and duplicate payments.

I built InvoiceGuard AI to simplify this process by extracting invoice information using AI, validating the extracted data and allowing accounts clerks to review and correct information before recording an invoice.

The goal is to reduce manual work without removing human responsibility.

## Questions I asked (and the answers), and questions I'd still ask

I identified the following questions during development. I did not receive direct answers from the council.

- What invoice formats and layouts are commonly received?
- Which currencies and tax systems need to be supported?
- How does the council currently identify duplicate invoices?
- Can confidential invoice information be processed by external AI services?
- Which accounting or payment system does the council use?
- Who is authorized to review and approve invoices?
- How long should invoice information be retained?
- What should happen when an invoice fails validation?

Additional questions and assumptions are documented in `QUESTIONS.md`.

## Assumptions I made

- Invoices are provided as PDF, PNG or JPG files.
- The prototype supports English-language invoices.
- Each invoice uses a single currency.
- Vendor name and invoice number can help identify duplicate invoices.
- Accounts clerks must compare extracted information with the original document.
- Invoices with unresolved validation issues cannot be recorded through the review workflow.
- Only synthetic invoices are used for development and external AI testing.
- The application does not initiate payments.
- Local SQLite storage is sufficient for demonstrating duplicate detection in a prototype.

## What I built and how to run it

InvoiceGuard AI is a Python-based web application developed using Streamlit.

### Main features

- PDF and image invoice uploads.
- Text extraction from digital PDFs.
- OCR for scanned invoices.
- Gemini AI-powered structured data extraction.
- Local template extraction when no AI key is configured.
- Side-by-side original invoice preview and editable fields.
- Editable invoice line-items table.
- Missing field detection.
- Invoice calculation validation.
- Duplicate invoice detection.
- Human verification before recording.
- JSON and CSV exports.

### Technology stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Web interface |
| Gemini AI | Structured invoice extraction |
| PyMuPDF | PDF processing |
| Tesseract OCR | Scanned invoice text extraction |
| Pandas | Tables and CSV exports |
| SQLite | Local duplicate tracking |
| Decimal | Financial calculation validation |

### Design choices

I separated the user interface from the extraction and validation engine so that each component can be maintained independently.

AI is used for extracting information, while deterministic Python rules are used to validate financial calculations and detect duplicates.

I chose this approach because AI-generated information can contain mistakes. The application should not rely entirely on AI when handling financial documents.

The original invoice remains visible alongside the extracted information so that clerks can compare and correct fields.

### Application workflow

1. Upload an invoice.
2. Extract text using PDF processing or OCR.
3. Extract structured information using Gemini AI or local template extraction.
4. Display the original invoice and editable extracted fields.
5. Validate required fields, dates, calculations and duplicates.
6. Require human verification.
7. Record the reviewed invoice locally or export draft data.

### Local setup

Install Python 3.11 or a compatible version and Tesseract OCR.

Create a virtual environment:

```powershell
python -m venv .venv
```

Install the dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Configure Tesseract on Windows if required:

```powershell
$env:Path += ";C:\Program Files\Tesseract-OCR"
```

For Gemini AI extraction, create an API key using Google AI Studio and configure it as an environment variable:

```powershell
$env:GEMINI_API_KEY = "YOUR_API_KEY"
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
```

Never commit API keys to GitHub.

The configured Gemini model worked during local testing. Model availability and API limits may change.

Run the application:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open `http://localhost:8501` in a browser.

### Project files

- `app.py` – Streamlit interface.
- `engine.py` – Extraction, validation and duplicate detection.
- `requirements.txt` – Python dependencies.
- `packages.txt` – System dependencies for hosting.
- `QUESTIONS.md` – Customer questions and assumptions.
- `verification.txt` – Testing results and development issues.
- `tests/` – Synthetic test invoices and test script.

## How I checked it works

I tested six synthetic invoices using local extraction and Gemini AI.

| Test case | Observed result |
|---|---|
| Clean invoice | Line items and totals extracted; duplicate warning displayed after previous recording |
| Duplicate invoice | Potential duplicate detected |
| Incorrect total | Calculation mismatch detected |
| Missing invoice number | Missing field flagged |
| Messy invoice layout | Local extraction partially failed; Gemini improved extraction |
| Scanned invoice | OCR and automated validation succeeded |

I also manually changed an invoice total from GBP 24 to GBP 28. The application detected the calculation mismatch. After restoring the correct total, the warning disappeared.

### Problems encountered and resolved

The initial local extraction method failed to identify the vendor and line items in the messy invoice. Integrating Gemini improved extraction on that test.

Scanned invoice extraction initially failed because Tesseract was unavailable in the system PATH. Installing and configuring Tesseract resolved the issue.

The initial Gemini model returned a model availability error. Updating the model configuration resolved the error.

Detailed observations are recorded in `verification.txt`.

Final field-by-field Gemini comparisons for the clean and scanned invoices remain to be completed. The six synthetic test cases are not sufficient to establish production-level accuracy.

## How I used AI tools

I used ChatGPT to assist with:

- Understanding the problem and identifying requirements.
- Planning the application architecture.
- Generating the initial Python implementation.
- Improving the Streamlit interface.
- Integrating Gemini AI.
- Troubleshooting OCR and API errors.
- Preparing test cases and documentation.

I installed the required software, ran the application locally, tested invoice scenarios, observed errors, applied fixes and checked the results.

Gemini AI is also used within the application to convert invoice text into structured data.

AI assistance contributed substantially to the implementation. I am responsible for reviewing, understanding and maintaining the submitted code.

## What I'd do next with more time

- Add field-level extraction evidence and uncertainty indicators.
- Improve extraction from handwritten and poor-quality invoices.
- Support more invoice layouts, currencies and tax systems.
- Add stronger structured response validation.
- Improve duplicate detection using supplier identifiers and payment history.
- Add authentication and role-based access.
- Introduce a persistent database and detailed audit history.
- Improve protection against malicious invoice content.
- Integrate with the council's accounting system.
- Test with a larger and more diverse invoice dataset.

### Known limitations

The application is a prototype and is not ready for production financial processing.

AI extraction can produce incorrect information. Automated validation cannot guarantee invoice authenticity or extraction accuracy.

Duplicate detection only checks invoices recorded in the local database. Free hosting may not provide permanent local database storage.

External AI processing of real council invoices would require appropriate privacy and security approval.

The application never initiates payments.

## Demo: Pending

Live application: To be added after deployment.

Demo video: To be added after recording the 3–5 minute demonstration.