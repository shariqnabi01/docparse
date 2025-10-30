# Document Parsing Module

## Overview
This repository provides a Dockerized Document Parsing Module that:
- accepts PDFs, images, DOCX, CSV, XLSX, and TXT files
- extracts text, detects tables, and returns JSON with metadata and a confidence score
- can be run as a REST API (FastAPI) or used via a simple CLI

## Quick start (single-click)
Build and run with Docker:

```bash
docker build -t docparse:latest .
docker run --rm -p 8000:8000 -v $(pwd)/examples:/app/examples docparse:latest
