
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import UploadFile, HTTPException
from pymongo.errors import PyMongoError

from app.database.db_connection import db
from app.core.file_validation import (
    MAX_FILE_SIZE,
    validate_file_size,
    validate_pdf_file
)


# Upload directory
BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads"


async def upload_documents(
    lc_file: UploadFile,
    invoice_file: UploadFile,
    packing_list_file: UploadFile
):
    files = [
        ("LC", lc_file),
        ("Invoice", invoice_file),
        ("PackingList", packing_list_file)
    ]

    validated_files = []

    # 1. Validate all uploaded files
    for doc_type, file in files:

        content = await file.read(MAX_FILE_SIZE + 1)

        validate_file_size(content, doc_type)

        validate_pdf_file(
            file.filename,
            content,
            doc_type
        )

        validated_files.append({
            "doc_type": doc_type,
            "original_filename": file.filename,
            "content": content
        })

    # 2. Generate a unique upload batch ID
    batch_id = str(uuid4())

    # 3. Prepare upload directory
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    saved_paths = []
    documents = []

    try:
        # 4. Save files and prepare MongoDB metadata
        for item in validated_files:

            unique_filename = (
                f"{item['doc_type']}_{uuid4().hex}.pdf"
            )

            file_path = UPLOAD_DIR / unique_filename

            file_path.write_bytes(item["content"])
            saved_paths.append(file_path)

            documents.append({
                "batch_id": batch_id,
                "document_type": item["doc_type"],
                "original_filename": item["original_filename"],
                "stored_filename": unique_filename,
                "file_path": f"uploads/{unique_filename}",
                "file_size": len(item["content"]),
                "uploaded_at": datetime.now(timezone.utc)
            })

        # 5. Store metadata in MongoDB
        result = db["documents"].insert_many(documents)

        return {
            "message": "Documents uploaded successfully.",
            "batch_id": batch_id,
            "documents": [
                {
                    "id": str(doc_id),
                    "document_type": document["document_type"],
                    "filename": document["original_filename"]
                }
                for doc_id, document in zip(
                    result.inserted_ids,
                    documents
                )
            ]
        }

    except PyMongoError:
        # Remove saved files if database insertion fails
        for path in saved_paths:
            if path.exists():
                path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Failed to save document metadata."
        )

    except Exception:
        # Remove saved files if upload fails
        for path in saved_paths:
            if path.exists():
                path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Document upload failed."
        )
