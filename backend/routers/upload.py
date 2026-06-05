"""
upload.py
POST /api/upload
Accepts PDF, DOCX, or TXT. Extracts text, builds FAISS index, returns session_id.
"""

import os
import uuid
import aiofiles
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.extractor import extract
from services.embedder import build_index

router = APIRouter()

from config import UPLOAD_DIR, INDEX_DIR
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 50


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a study material file.
    Returns a session_id used for all subsequent API calls.
    """
    # Validate extension
    ext = os.path.splitext(file.filename)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: PDF, DOCX, TXT"
        )

    # Save to disk
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    session_id = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{session_id}{ext}")

    async with aiofiles.open(save_path, "wb") as f:
        content = await file.read()

        # Size check
        size_mb = len(content) / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=413,
                detail=f"File too large ({size_mb:.1f} MB). Max allowed: {MAX_FILE_SIZE_MB} MB"
            )

        await f.write(content)

    # Extract text chunks
    try:
        chunks = extract(save_path)
    except Exception as e:
        os.remove(save_path)
        raise HTTPException(status_code=422, detail=f"Text extraction failed: {str(e)}")

    if not chunks:
        os.remove(save_path)
        raise HTTPException(status_code=422, detail="No readable text found in file.")

    # Build FAISS index
    try:
        build_index(chunks, session_id, index_dir=INDEX_DIR)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {str(e)}")

    return {
        "session_id": session_id,
        "filename": file.filename,
        "pages_found": max(c["page_number"] for c in chunks),
        "chunks_indexed": len(chunks),
        "message": "File uploaded and indexed successfully ✅"
    }
