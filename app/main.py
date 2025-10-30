"""
FastAPI app + CLI entrypoint.

- /parse endpoint accepts file uploads (multipart/form-data)
- CLI usage: `python -m app.main parse examples/sample.txt`
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.params import Query
from fastapi.responses import JSONResponse
import uvicorn
from .parser import parse_file
from pathlib import Path
import shutil
import tempfile
import argparse
import os

app = FastAPI(title="Document Parsing Module", version="1.0")

@app.post("/parse")
async def parse_upload(file: UploadFile = File(...), text_only: bool = Query(False)):
    tmpdir = tempfile.mkdtemp()
    try:
        temp_path = os.path.join(tmpdir, file.filename)
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        result = parse_file(temp_path)

        if text_only:
            return {"text": result.get("text", "")}  # return only extracted text
        return JSONResponse(content=result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        try:
            shutil.rmtree(tmpdir)
        except Exception:
            pass

@app.get("/health")
def health():
    return {"status": "ok"}

def run_api(host="0.0.0.0", port=8000):
    uvicorn.run("app.main:app", host=host, port=port, reload=False, log_level="info")

def run_cli_parse(path: str):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return
    result = parse_file(path)
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="docparse")
    sub = parser.add_subparsers(dest="cmd")
    cparse = sub.add_parser("parse")
    cparse.add_argument("path", help="file to parse")
    csrv = sub.add_parser("serve")
    csrv.add_argument("--host", default="0.0.0.0")
    csrv.add_argument("--port", default=8000, type=int)
    args = parser.parse_args()
    if args.cmd == "serve":
        run_api(host=args.host, port=args.port)
    elif args.cmd == "parse":
        run_cli_parse(args.path)
    else:
        parser.print_help()
