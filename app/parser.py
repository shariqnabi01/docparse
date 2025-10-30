from .utils import detect_file_type, make_metadata
from .handlers import (
    parse_text_file, parse_pdf_file, parse_image_file, parse_docx_file,
    parse_xlsx_file, parse_csv_file
)
import os, re

def parse_file(path: str):
    filename = os.path.basename(path)
    ftype = detect_file_type(filename)

    # dispatch
    handler_map = {
        "text": parse_text_file,
        "csv": parse_csv_file,
        "pdf": parse_pdf_file,
        "image": parse_image_file,
        "docx": parse_docx_file,
        "xlsx": parse_xlsx_file,
    }
    handler = handler_map.get(ftype, parse_text_file)
    text, tables, pages, raw, conf = handler(path)

    # normalize text globally
    text = re.sub(r'\n{3,}', '\n\n', text).strip()

    metadata = make_metadata(filename, ftype, pages, conf)
    return {
        "metadata": metadata,
        "text": text,
        "tables": tables,
        "raw": raw,
    }
