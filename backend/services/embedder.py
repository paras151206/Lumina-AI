"""
embedder.py
Splits text chunks into smaller pieces, embeds them with sentence-transformers,
and saves a FAISS index + metadata to disk.
"""

import os
import pickle
from typing import List, Dict, Any

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from config import INDEX_DIR as DEFAULT_INDEX_DIR

# Lazy-load model (downloaded once, cached)
_model = None
MODEL_NAME = "all-MiniLM-L6-v2"   # 80MB, fast, free


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def split_into_sentences(text: str, max_tokens: int = 200) -> List[str]:
    sentences = text.replace("? ", "?|").replace("! ", "!|").replace(". ", ".|").split("|")
    result, current = [], ""
    for s in sentences:
        if len((current + " " + s).split()) <= max_tokens:
            current = (current + " " + s).strip()
        else:
            if current:
                result.append(current)
            current = s
    if current:
        result.append(current)
    return result or [text]


def build_index(
    chunks: List[Dict[str, Any]],
    session_id: str,
    index_dir: str = None        # ← changed from hardcoded Linux path
) -> str:
    index_dir = index_dir or DEFAULT_INDEX_DIR   # ← uses config.py path
    os.makedirs(index_dir, exist_ok=True)
    model = get_model()

    all_texts: List[str] = []
    all_meta: List[Dict[str, Any]] = []

    for chunk in chunks:
        sentences = split_into_sentences(chunk["text"])
        for sent in sentences:
            all_texts.append(sent)
            all_meta.append({**chunk, "sentence": sent})

    if not all_texts:
        raise ValueError("No text content found in the uploaded file.")

    embeddings = model.encode(all_texts, show_progress_bar=False, normalize_embeddings=True)
    embeddings = np.array(embeddings, dtype="float32")

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, os.path.join(index_dir, f"{session_id}.faiss"))
    with open(os.path.join(index_dir, f"{session_id}.meta"), "wb") as f:
        pickle.dump(all_meta, f)

    return session_id


def load_index(session_id: str, index_dir: str = None):
    index_dir = index_dir or DEFAULT_INDEX_DIR   # ← uses config.py path
    faiss_path = os.path.join(index_dir, f"{session_id}.faiss")
    meta_path  = os.path.join(index_dir, f"{session_id}.meta")

    if not os.path.exists(faiss_path):
        raise FileNotFoundError(f"No index found for session '{session_id}'. Please upload your material first.")

    index = faiss.read_index(faiss_path)
    with open(meta_path, "rb") as f:
        meta = pickle.load(f)

    return index, meta