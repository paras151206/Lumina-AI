"""
retriever.py
Semantic search over the FAISS index.
Returns the top-k most relevant chunks with full location metadata.
"""

from typing import List, Dict, Any
import numpy as np
from services.embedder import get_model, load_index
from config import INDEX_DIR as DEFAULT_INDEX_DIR


def retrieve(
    query: str,
    session_id: str,
    top_k: int = 5,
    index_dir: str = None        # ← changed from hardcoded Linux path
) -> List[Dict[str, Any]]:
    index_dir = index_dir or DEFAULT_INDEX_DIR   # ← uses config.py path

    model = get_model()
    index, meta = load_index(session_id, index_dir)

    q_vec = model.encode([query], normalize_embeddings=True)
    q_vec = np.array(q_vec, dtype="float32")

    scores, indices = index.search(q_vec, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        chunk = dict(meta[idx])
        chunk["score"] = float(score)
        results.append(chunk)

    return results


def retrieve_by_topic(
    topic: str,
    session_id: str,
    top_k: int = 10,
    index_dir: str = None        # ← changed from hardcoded Linux path
) -> List[Dict[str, Any]]:
    return retrieve(topic, session_id, top_k=top_k, index_dir=index_dir)


def retrieve_for_quiz(
    session_id: str,
    num_topics: int = 5,
    index_dir: str = None        # ← changed from hardcoded Linux path
) -> List[Dict[str, Any]]:
    index_dir = index_dir or DEFAULT_INDEX_DIR   # ← uses config.py path

    _, meta = load_index(session_id, index_dir)

    seen_pages = set()
    unique = []
    for chunk in meta:
        if chunk["page_number"] not in seen_pages:
            unique.append(chunk)
            seen_pages.add(chunk["page_number"])

    step = max(1, len(unique) // num_topics)
    sampled = unique[::step][:num_topics]
    return sampled