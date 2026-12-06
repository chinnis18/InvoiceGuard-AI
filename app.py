
import streamlit as st
import json
import hashlib
import os
import pandas as pd
import fitz

from engine import read_invoice, extract, validate, approve

# Page configuration
st.set_page_config(
    page_title="InvoiceGuard AI",
    page_icon="🛡️",
    layout="wide"
)

# Dashboard styling
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    div[data-testid="stMetric"] {
        border: 1px solid #64748b;
        padding: 18px;
        border-radius: 12px;
    }
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🛡️ InvoiceGuard")
    st.caption("Council Accounts Management")

    st.divider()

    st.subheader("Workflow")
    st.write("1. Upload invoice")
    st.write("2. Extract information")
    st.write("3. Review extracted fields")
    st.write("4. Validate invoice")
    st.write("5. Record reviewed invoice")

    st.divider()

    st.subheader("Extraction mode")

    if os.getenv("GEMINI_API_KEY"):
        st.success("Gemini AI extraction configured")
    elif os.getenv("OPENAI_API_KEY"):
        st.success("OpenAI extraction configured")
    else:
        st.info("Local OCR and template extraction")

    st.divider()
    st.caption("Designed for human review.")
    st.caption("No automatic payments.")
    st.caption("Use synthetic invoices only.")

# Main dashboard
st.title("🛡️ InvoiceGuard AI")
st.caption("Intelligent Invoice Extraction & Verification System")

st.divider()

st.subheader("📤 Upload supplier invoice")

f = st.file_uploader(
    "Select an invoice",
    type=["pdf", "png", "jpg", "jpeg"],
    help="Upload a digital PDF or scanned invoice."
)

if not f:
    st.info("Upload an invoice to begin.")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.subheader("📄 Extract")
        st.write("Convert invoice documents into structured data.")

    with c2:
        st.subheader("🔍 Validate")
        st.write("Identify missing fields and calculation errors.")

    with c3:
        st.subheader("🛡️ Protect")
        st.write("Detect potential duplicate invoices.")

if f:
    data = f.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    db = "approved.db"

    st.caption(f"Uploaded file: {f.name}")

    if st.button(
        "Extract invoice",
        type="primary",
        key="extract_" + digest
    ):
        try:
            with st.spinner("Reading and extracting invoice..."):
                raw = read_invoice(data, f.name)
                result = extract(raw)

                if not isinstance(result, dict):
                    raise ValueError("Invalid extraction response")

                st.session_state[digest] = (raw, result)

                revision_key = digest + "_revision"
                st.session_state[revision_key] = (
                    st.session_state.get(revision_key, 0) + 1
                )

        except Exception as e:
            st.session_state.pop(digest, None)
            st.error("Extraction failed: " + str(e))

    if digest in st.session_state:

        raw, initial = st.session_state[digest]
        prefix = digest + str(
            st.session_state.get(digest + "_revision", 0)
        )

        def field_value(name):
            value = initial.get(name)
            return "" if value is None else str(value)

        st.divider()

        left, right = st.columns([1, 1])

        # Original invoice preview
        with left:
            st.subheader("📄 Original invoice")

            try:
                if f.name.lower().endswith(".pdf"):
                    with fitz.open(
                        stream=data,
                        filetype="pdf"
                    ) as doc:
                        for page in doc:
                            pix = page.get_pixmap()
                            st.image(
                                pix.tobytes("png"),
                                caption=f"Page {page.number + 1}",
                                use_container_width=True
                            )
                else:
                    st.image(data, use_container_width=True)

            except Exception:
                st.warning("Preview unavailable. Download the original.")

            st.download_button(
                "Download original invoice",
                data=data,
                file_name=f.name
            )

            with st.expander("View extracted source text"):
                st.text(raw)

        # Editable invoice information
        with right:
            st.subheader("📝 Review invoice details")

            vendor = st.text_input(
                "Vendor name",
                value=field_value("vendor"),
                key=prefix + "vendor"
            )

            invoice_number = st.text_input(
                "Invoice number",
                value=field_value("invoice_number"),
                key=prefix + "number"
            )

            c1, c2 = st.columns(2)

            with c1:
                invoice_date = st.text_input(
                    "Invoice date",
                    value=field_value("invoice_date"),
                    key=prefix + "date"
                )

            with c2:
                due_date = st.text_input(
                    "Due date",
                    value=field_value("due_date"),
                    key=prefix + "due"
                )

            currency = st.text_input(
                "Currency",
                value=field_value("currency"),
                key=prefix + "currency"
            )

            c1, c2, c3 = st.columns(3)

            with c1:
                subtotal = st.text_input(
                    "Subtotal",
                    value=field_value("subtotal"),
                    key=prefix + "subtotal"
                )

            with c2:
                tax = st.text_input(
                    "Tax",
                    value=field_value("tax"),
                    key=prefix + "tax"
                )

            with c3:
                total = st.text_input(
                    "Total",
                    value=field_value("total"),
                    key=prefix + "total"
                )

        # Editable line items
        st.divider()
        st.subheader("📦 Invoice line items")

        columns = [
            "description",
            "quantity",
            "unit_price",
            "amount"
        ]

        items = initial.get("line_items") or []

        if not isinstance(items, list):
            items = []

        items_df = pd.DataFrame(
            items,
            columns=columns
        ).fillna("").astype(str)

        edited_items = st.data_editor(
            items_df,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key=prefix + "items",
            column_config={
                "description": "Item description",
                "quantity": "Quantity",
                "unit_price": "Unit price",
                "amount": "Amount"
            }
        )

        # Construct structured invoice data
        d = {
            "vendor": vendor.strip() or None,
            "invoice_number": invoice_number.strip() or None,
            "invoice_date": invoice_date.strip() or None,
            "due_date": due_date.strip() or None,
            "currency": currency.strip() or None,
            "subtotal": subtotal.strip() or None,
            "tax": tax.strip() or None,
            "total": total.strip() or None,
            "line_items": edited_items.fillna("").to_dict(
                orient="records"
            )
        }

        # Validation
        st.divider()
        st.subheader("🔍 Invoice validation")

        try:
            issues = validate(d, digest, db)

            duplicate_found = any(
                "duplicate" in str(issue).lower()
                for issue in issues
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Invoice total",
                f"{currency} {total}" if total else "Missing"
            )

            c2.metric(
                "Validation issues",
                len(issues)
            )

            c3.metric(
                "Duplicate status",
                "Potential duplicate" if duplicate_found
                else "Not detected"
            )

            if issues:
                st.warning("Human review required")

                for issue in issues:
                    st.warning(str(issue))

            else:
                st.success(
                    "Automated checks passed. "
                    "Human verification still required."
                )

            # Confirmation resets when invoice data changes
            edited = json.dumps(d, indent=2)

            confirmation_key = (
                prefix + "confirm" +
                hashlib.sha256(
                    edited.encode()
                ).hexdigest()
            )

            st.divider()
            st.subheader("✅ Clerk verification")

            confirmed = st.checkbox(
                "I compared every field with the original invoice.",
                key=confirmation_key
            )

            if st.button(
                "Record reviewed invoice",
                type="primary",
                disabled=bool(issues) or not confirmed,
                key=prefix + "approve"
            ):
                latest_issues = validate(d, digest, db)

                if latest_issues:
                    st.error("Invoice requires further review.")
                else:
                    approve(d, digest, db)
                    st.success(
                        "Review recorded locally. No payment made."
                    )

            # Export options
            st.divider()
            st.subheader("📥 Export draft invoice data")

            c1, c2 = st.columns(2)

            with c1:
                st.download_button(
                    "Download JSON",
                    data=edited,
                    file_name="invoice.json",
                    mime="application/json"
                )

            with c2:
                export_data = d.copy()
                export_data["line_items"] = json.dumps(
                    d["line_items"]
                )

                csv_data = pd.DataFrame(
                    [export_data]
                ).to_csv(index=False)

                st.download_button(
                    "Download CSV",
                    data=csv_data,
                    file_name="invoice.csv",
                    mime="text/csv"
                )

            with st.expander("View structured JSON"):
                st.json(d)

        except Exception as e:
            st.error("Review unavailable: " + str(e))

st.divider()
st.caption(
    "InvoiceGuard AI | Council Accounts Prototype | "
    "Human review required before payment."
)
