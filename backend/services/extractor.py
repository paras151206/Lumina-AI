"""
extractor.py
Extracts text from PDF and DOCX files.
Each chunk carries: text, page_number, paragraph_index, source_file.
"""

import fitz  # PyMuPDF
from docx import Document
from pathlib import Path
from typing import List, Dict, Any
import re


def extract_from_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    Extract text from a PDF page by page.
    Returns a list of chunk dicts with full location metadata.
    """
    chunks = []
    doc = fitz.open(file_path)
    source = Path(file_path).name

    for page_num, page in enumerate(doc, start=1):
        blocks = page.get_text("blocks")  # (x0, y0, x1, y1, text, block_no, block_type)

        for para_idx, block in enumerate(blocks):
            raw_text = block[4].strip()

            # Skip empty or very short blocks (page numbers, decorations)
            if len(raw_text) < 20:
                continue

            # Clean whitespace
            text = re.sub(r'\s+', ' ', raw_text)

            chunks.append({
                "text": text,
                "page_number": page_num,
                "paragraph_index": para_idx,
                "source_file": source,
                "location": f"Page {page_num}, Paragraph {para_idx + 1}",
            })

    doc.close()
    return chunks


def extract_from_docx(file_path: str) -> List[Dict[str, Any]]:
    """
    Extract text from a DOCX paragraph by paragraph.
    DOCX has no concept of pages, so we estimate page number every ~40 paragraphs.
    """
    chunks = []
    doc = Document(file_path)
    source = Path(file_path).name
    PARAGRAPHS_PER_PAGE = 40

    for para_idx, para in enumerate(doc.paragraphs):
        text = para.text.strip()

        if len(text) < 20:
            continue

        estimated_page = (para_idx // PARAGRAPHS_PER_PAGE) + 1

        chunks.append({
            "text": text,
            "page_number": estimated_page,
            "paragraph_index": para_idx,
            "source_file": source,
            "location": f"~Page {estimated_page}, Paragraph {para_idx + 1}",
        })

    return chunks


def extract_from_txt(file_path: str) -> List[Dict[str, Any]]:
    """
    Extract text from plain .txt files, split by double newline.
    """
    chunks = []
    source = Path(file_path).name
    PARAGRAPHS_PER_PAGE = 30

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        raw = f.read()

    paragraphs = [p.strip() for p in raw.split("\n\n") if len(p.strip()) >= 20]

    for para_idx, text in enumerate(paragraphs):
        estimated_page = (para_idx // PARAGRAPHS_PER_PAGE) + 1
        chunks.append({
            "text": re.sub(r'\s+', ' ', text),
            "page_number": estimated_page,
            "paragraph_index": para_idx,
            "source_file": source,
            "location": f"~Page {estimated_page}, Paragraph {para_idx + 1}",
        })

    return chunks


def extract(file_path: str) -> List[Dict[str, Any]]:
    """
    Auto-detect file type and extract text chunks with metadata.
    """
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        return extract_from_pdf(file_path)
    elif ext == ".docx":
        return extract_from_docx(file_path)
    elif ext == ".txt":
        return extract_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: .pdf, .docx, .txt")
