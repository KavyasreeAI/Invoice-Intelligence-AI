Invoice Intelligence AI – Testing Documentation

1. Project Overview

Invoice Intelligence AI is a prototype designed to extract important information from invoice documents and perform basic risk screening.

2. Test Cases

Test 1: Invoice Upload

- Input: PDF invoice
- Expected Result: The system reads the available invoice text.

Test 2: Data Extraction

- Input: Invoice containing invoice number, date, GSTIN and total amount.
- Expected Result: The system extracts matching fields.

Test 3: Missing Information

- Input: Invoice with missing fields.
- Expected Result: The system identifies missing information.

Test 4: Duplicate Screening

- Input: Two invoices with the same GSTIN and invoice number in one upload batch.
- Expected Result: The system flags a possible duplicate.

Test 5: Risk Screening

- Input: Invoice with missing or invalid details.
- Expected Result: The rule-based screening assigns a risk category.

Test 6: Report Export

- Input: Processed invoice records.
- Expected Result: The system generates an exportable report.

3. Limitations

- GSTIN pattern matching does not confirm GST registration.
- Risk scores are rule-based and do not prove fraud.
- Extraction accuracy depends on document quality.
- Duplicate checks apply to the current upload batch.

4. Future Enhancements

- Machine learning-based document classification.
- Improved OCR for scanned invoices.
- Secure database integration.
- Official GST verification integration.
- Advanced anomaly detection.

5. Project Status

Prototype – Testing and further development in progress.

Author: Basi Kavyasree
