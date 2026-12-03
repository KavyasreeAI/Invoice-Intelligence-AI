
import re
import os
import tempfile
import pandas as pd
import gradio as gr
import fitz
from PIL import Image
import pytesseract

def extract_invoice(text):
    patterns = {
        "Invoice Number": r"(?i)invoice\s*(?:number|no\.?|#)\s*[:\-]?\s*([A-Z0-9/-]+)",
        "Invoice Date": r"(?i)(?:invoice\s*)?date\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        "GSTIN": r"\b\d{2}[A-Z]{5}\d{4}[A-Z][A-Z0-9]Z[A-Z0-9]\b",
        "Email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "Phone": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
        "Total Amount": r"(?i)(?:grand\s*total|total\s*amount|invoice\s*total|amount\s*payable)\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.?\d*)"
    }

    result = {}
    for field, pattern in patterns.items():
        match = re.search(pattern, text)
        result[field] = (
            match.group(1) if match and match.lastindex
            else match.group(0) if match
            else "Not found"
        )
    return result

def analyze_invoices(files):
    if not files:
        return "Please upload an invoice first.", pd.DataFrame(), None

    records = []

    for file_path in files:
        try:
            filename = os.path.basename(file_path)

            if filename.lower().endswith(".pdf"):
                pdf = fitz.open(file_path)
                text = "\n".join(page.get_text() for page in pdf)
            else:
                text = pytesseract.image_to_string(Image.open(file_path))

            details = extract_invoice(text)
            details["Filename"] = filename
            details["Extracted Text"] = text
            records.append(details)

        except Exception as error:
            records.append({
                "Filename": os.path.basename(file_path),
                "Processing Error": str(error)
            })

    df = pd.DataFrame(records)

    if "GSTIN" not in df.columns:
        df["GSTIN"] = "Not found"
    if "Invoice Number" not in df.columns:
        df["Invoice Number"] = "Not found"

    valid = df["GSTIN"].ne("Not found") & df["Invoice Number"].ne("Not found")
    df["Duplicate Status"] = "Unique"
    duplicate_mask = pd.Series(False, index=df.index)
    duplicate_mask.loc[valid] = df.loc[valid].duplicated(
        subset=["GSTIN", "Invoice Number"], keep="first"
    )
    df.loc[duplicate_mask, "Duplicate Status"] = "Duplicate"

    scores = []
    statuses = []

    for _, row in df.iterrows():
        score = 0
        for field, points in [
            ("Invoice Number", 25),
            ("Invoice Date", 10),
            ("GSTIN", 25),
            ("Total Amount", 20)
        ]:
            if row.get(field, "Not found") == "Not found":
                score += points

        if row.get("Duplicate Status") == "Duplicate":
            score += 30

        score = min(score, 100)
        status = (
            "HIGH RISK" if score >= 50 else
            "REVIEW REQUIRED" if score >= 20 else
            "LOW RISK"
        )
        scores.append(score)
        statuses.append(status)

    df["Risk Score"] = scores
    df["Risk Status"] = statuses

    summary = (
        f"Invoices processed: {len(df)}\n"
        f"Possible duplicates: {(df['Duplicate Status'] == 'Duplicate').sum()}\n"
        f"High risk: {(df['Risk Status'] == 'HIGH RISK').sum()}\n"
        f"Review required: {(df['Risk Status'] == 'REVIEW REQUIRED').sum()}\n\n"
        "Risk scores are basic rule-based indicators, not proof of fraud."
    )

    report = df.drop(columns=["Extracted Text"], errors="ignore")
    report_path = os.path.join(tempfile.gettempdir(), "invoice_audit_report.csv")
    report.to_csv(report_path, index=False)

    return summary, report, report_path

with gr.Blocks(title="Invoice Intelligence AI", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# INVOICE INTELLIGENCE AI")
    gr.Markdown("### Enterprise Invoice Processing & Risk Screening")

    uploads = gr.File(
        label="Upload PDF or invoice images",
        file_count="multiple",
        file_types=[".pdf", ".png", ".jpg", ".jpeg"],
        type="filepath"
    )

    analyze_button = gr.Button("Analyze Invoices", variant="primary")
    summary_output = gr.Textbox(label="Analysis Summary", lines=6)
    table_output = gr.Dataframe(label="Invoice Analysis Results")
    download_output = gr.File(label="Download CSV Audit Report")

    analyze_button.click(
        analyze_invoices,
        inputs=uploads,
        outputs=[summary_output, table_output, download_output]
    )

if __name__ == "__main__":
    demo.launch()
