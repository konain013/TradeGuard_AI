
from pathlib import Path
from fastapi import HTTPException


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def validate_file_size(content: bytes, doc_type: str):
    if not content:
        raise HTTPException(
            status_code=400,
            detail=f"{doc_type} file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"{doc_type} exceeds the 10 MB limit."
        )


def validate_pdf_file(filename: str, content: bytes, doc_type: str):
    if not filename or Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail=f"{doc_type} must be a PDF file."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail=f"{doc_type} is not a valid PDF file."
        )
