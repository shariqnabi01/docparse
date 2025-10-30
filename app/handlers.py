"""
Handlers for different file types with improved formatting and cleanup.
Each handler returns: text:str, tables:list, pages:int|None, raw:dict, confidence:float
"""

from typing import Tuple, List, Dict, Any
from .utils import safe_text_join
import os, io, re

# --------------------------------------------------------------------
# 🧹 Helper: Clean text for readability
# --------------------------------------------------------------------
def clean_text_block(text: str) -> str:
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)   # collapse many newlines
    text = re.sub(r' {2,}', ' ', text)       # collapse multiple spaces
    return text.strip()

# --------------------------------------------------------------------
# TEXT
# --------------------------------------------------------------------
def parse_text_file(path: str):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    return clean_text_block(text), [], 1, {}, 0.99

# --------------------------------------------------------------------
# CSV
# --------------------------------------------------------------------
def parse_csv_file(path: str):
    import pandas as pd
    df = pd.read_csv(path)
    markdown_table = df.to_markdown(index=False)
    text = f"### CSV Preview\n\n{markdown_table}"
    table = {
        "page": None,
        "rows": df.shape[0],
        "cols": df.shape[1],
        "cells": [
            {"row": i, "col": j, "text": str(df.iat[i, j])}
            for i in range(df.shape[0])
            for j in range(df.shape[1])
        ],
    }
    return text, [table], 1, {}, 0.96

# --------------------------------------------------------------------
# DOCX
# --------------------------------------------------------------------
def parse_docx_file(path: str):
    try:
        from docx import Document
    except Exception:
        return "", [], 0, {"error": "python-docx not installed"}, 0.0

    doc = Document(path)
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    text = "\n\n".join(paras)
    text = clean_text_block(text)

    tables = []
    for t_i, table in enumerate(doc.tables):
        rows = len(table.rows)
        cols = len(table.columns)
        cells = [
            {"row": i, "col": j, "text": table.cell(i, j).text.strip()}
            for i in range(rows)
            for j in range(cols)
        ]
        tables.append({"page": None, "rows": rows, "cols": cols, "cells": cells})

    return text, tables, None, {}, 0.93

# --------------------------------------------------------------------
# XLSX
# --------------------------------------------------------------------
def parse_xlsx_file(path: str):
    try:
        import pandas as pd
    except Exception:
        return "", [], 0, {"error": "pandas not installed"}, 0.0

    dfs = pd.read_excel(path, sheet_name=None)
    formatted_sheets = []
    all_tables = []

    for sheet_name, df in dfs.items():
        if df.empty:
            continue
        markdown = df.to_markdown(index=False)
        formatted_sheets.append(f"### Sheet: {sheet_name}\n\n{markdown}")
        all_tables.append({
            "page": None,
            "rows": df.shape[0],
            "cols": df.shape[1],
            "cells": [
                {"row": i, "col": j, "text": str(df.iat[i, j])}
                for i in range(df.shape[0])
                for j in range(df.shape[1])
            ],
        })
    text = "\n\n".join(formatted_sheets)
    return clean_text_block(text), all_tables, None, {}, 0.94

# --------------------------------------------------------------------
# PDF
# --------------------------------------------------------------------
def parse_pdf_file(path: str):
    try:
        import pdfplumber
    except Exception:
        return "", [], 0, {"error": "pdfplumber not installed"}, 0.0

    text_parts, tables_out = [], []
    try:
        with pdfplumber.open(path) as pdf:
            for page_no, page in enumerate(pdf.pages, 1):
                # preserve layout
                page_text = page.extract_text(layout=True) or ""
                if page_text.strip():
                    text_parts.append(f"--- Page {page_no} ---\n{page_text.strip()}")

                raw_tables = page.extract_tables()
                for table in raw_tables or []:
                    if not table:
                        continue
                    rows = len(table)
                    cols = max(len(r) for r in table)
                    cells = [
                        {"row": i, "col": j, "text": table[i][j] if j < len(table[i]) else ""}
                        for i in range(rows)
                        for j in range(cols)
                    ]
                    tables_out.append({
                        "page": page_no,
                        "rows": rows,
                        "cols": cols,
                        "cells": cells,
                    })
    except Exception as e:
        return "", [], 0, {"error": str(e)}, 0.0

    text = clean_text_block("\n\n".join(text_parts))
    return text, tables_out, len(text_parts), {}, 0.97

# --------------------------------------------------------------------
# IMAGE
# --------------------------------------------------------------------
def parse_image_file(path: str):
    try:
        from PIL import Image
        import pytesseract
    except Exception:
        return "", [], 0, {"error": "PIL or pytesseract not installed"}, 0.0

    img = Image.open(path)

    # OCR with better formatting
    text = pytesseract.image_to_string(img, config="--psm 6", lang="eng")
    text = clean_text_block(text)

    try:
        raw = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        confs = [float(c) for c in raw["conf"] if c.isdigit()]
        conf = sum(confs) / len(confs) / 100 if confs else 0.8
    except Exception:
        raw, conf = {}, 0.8

    return text, [], 1, {"ocr_raw": raw}, conf
