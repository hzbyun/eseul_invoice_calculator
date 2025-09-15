import os
import re
from PyPDF2 import PdfReader
from collections import defaultdict
from pdf2image import convert_from_path

import pandas as pd
import pytesseract
import pdfplumber

# Mapping for month abbreviations and variations
month_aliases = {
    "jan": "January", "feb": "February", "mar": "March", "apr": "April",
    "may": "May", "jun": "June", "jul": "July", "aug": "August",
    "sep": "September", "oct": "October", "nov": "November", "dec": "December"
}

def extract_month_year(filename):
    """
    Extracts month and year from filename using flexible matching.
    Accepts variations like 'Feb', 'Febrary', 'February', etc.
    """
    match = re.search(r"([A-Za-z]{3,9})\s*[-_]?(\d{4})", filename)
    if match:
        raw_month = match.group(1).lower()[:3]
        year = match.group(2)
        month = month_aliases.get(raw_month)
        if month:
            return f"{month} {year}"
    return None

def ocr_extract_text(filepath):
    """
    PDF → 이미지 → OCR 텍스트 추출
    """
    pages = convert_from_path(filepath, dpi=200)
    full_text = ""
    for page in pages:
        full_text += pytesseract.image_to_string(page) + "\n"
    return full_text

def extract_total_from_pdf(filepath):
    """
    1) pdfplumber로 텍스트 추출을 시도
    2) 추출된 문자열에 'TOTAL' 키워드가 없으면 OCR 모드로 재시도
    3) 수정된 정규식으로 Total 금액 파싱
    """
    # 1) pdfplumber 텍스트 추출
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                text += (page.extract_text() or "") + "\n"
    except Exception:
        text = ""

    # 2) pdfplumber로 Total 못 잡으면 OCR
    if "TOTAL" not in text.upper():
        print(f"🔄 Fallback to OCR for {os.path.basename(filepath)}")
        text = ocr_extract_text(filepath)

    # debug: 추출된 텍스트 미리보기
    preview = text.replace("\n", " ")[:200]
    print(f"--- Text preview ({os.path.basename(filepath)}) ---\n{preview}\n")

    # 3) 매칭: 'TOTAL' 다음에 공백 유무 관계없이 금액 파싱
    m = re.search(
        r"TOTAL\W*\$?([\d,]+(?:\.\d{2})?)", 
        text, 
        re.IGNORECASE
    )
    if m:
        amount = float(m.group(1).replace(",", ""))
        return amount

    print(f"⚠️ 'TOTAL' not found in final text of {os.path.basename(filepath)}")
    return 0.0


# Define the folder path (WSL-compatible)
folder_path = "/mnt/c/Users/hzbyu/OneDrive/Desktop/TAX_FY25/E SEUL JEONG/income proving invoices"
monthly_totals = defaultdict(float)

# Process each PDF file in the folder
for filename in os.listdir(folder_path):
    if filename.lower().endswith(".pdf"):
        month_key = extract_month_year(filename)
        if not month_key:
            print(f"⚠️ Skipped file (month/year not found): {filename}")
            continue
        filepath = os.path.join(folder_path, filename)
        total = extract_total_from_pdf(filepath)
        monthly_totals[month_key] += total
        print(f"✅ Processed {filename}: ${total:.2f} added to {month_key}")

# Convert results to DataFrame
df = pd.DataFrame(sorted(monthly_totals.items()), columns=["Month", "Total Income"])

# Parse Month text into real dates (use first day of month)
df["MonthDate"] = pd.to_datetime(df["Month"], format="%B %Y")
df = df.sort_values("MonthDate").drop(columns="MonthDate")

# Save to Excel
output_path = os.path.join(folder_path, "Monthly_Income_Summary.xlsx")
df.to_excel(output_path, index=False)

print(f"✅ Saved to: {output_path}")

