This program is to calculate my wife's business invoices monthly income
it reads PDF files
PDF has format having `Total$xxx`
- TOTAL$150
- TOTAL $150
- TOTAL: $150
- TOTAL ‑ $150

to run this
1. pip3 install pdf2image pytesseract pillow pdfplumber

how to use
1. setup folder_path containing all the invoices in PDF
2. run `python3 eseul_invoice_calculator.py`
3. monthly income summary will be generated in the same folder