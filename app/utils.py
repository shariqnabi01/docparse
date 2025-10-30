"""
Helper utilities: filetype detection, metadata assembly, confidence calculation.
"""

import os
from typing import Optional, Tuple

EXT_TO_TYPE = {
    ".pdf": "pdf",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".docx": "docx",
    ".txt": "text",
    ".csv": "csv",
    ".xlsx": "xlsx",
}

def detect_file_type(filename: str) -> str:
    _, ext = os.path.splitext(filename.lower())
    return EXT_TO_TYPE.get(ext, "binary")

def make_metadata(filename: str, file_type: str, pages: Optional[int], confidence: float) -> dict:
    return {
        "filename": filename,
        "file_type": file_type,
        "pages": pages,
        "extraction_confidence": round(float(confidence), 3),
    }

def safe_text_join(parts):
    # join and ensure str
    return "\n".join([p for p in (parts or []) if p])
