from pydantic import BaseModel
from typing import Any, Dict, List, Optional

class TableCell(BaseModel):
    row: int
    col: int
    text: str

class Table(BaseModel):
    page: Optional[int]
    rows: int
    cols: int
    cells: List[TableCell]

class Metadata(BaseModel):
    filename: str
    file_type: str
    pages: Optional[int]
    extraction_confidence: float

class ParseResult(BaseModel):
    metadata: Metadata
    text: str
    tables: List[Table] = []
    raw: Optional[Dict[str, Any]] = None
