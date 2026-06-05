"""
answer.py
POST /api/answer
Given a question and session_id, returns the exact answer with
page number, paragraph index, and the exact sentence containing the answer.
"""
from config import INDEX_DIR
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.retriever import retrieve
from services.llm import chat, build_answer_prompt

router = APIRouter()


class AnswerRequest(BaseModel):
    session_id: str
    question: str
    top_k: int = 5


@router.post("/")
async def find_answer(req: AnswerRequest):
    """
    Find the answer to a question in the uploaded material.
    Returns:
      - answer       : LLM-generated answer based strictly on the material
      - sources      : list of matching passages with exact page + location
      - best_match   : single best-matching sentence with full location info
    """
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    # Retrieve relevant chunks
    try:
        chunks = retrieve(req.question, req.session_id, top_k=req.top_k, index_dir=INDEX_DIR)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retrieval error: {str(e)}")

    if not chunks:
        return {"answer": "No relevant content found in your material.", "sources": [], "best_match": None}

    # Call LLM for a synthesized answer
    system_prompt, user_prompt = build_answer_prompt(req.question, chunks)
    try:
        answer_text = chat(system_prompt, user_prompt)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")

    # Build source list (deduplicated by sentence)
    seen = set()
    sources = []
    for c in chunks:
        key = c["sentence"]
        if key not in seen:
            seen.add(key)
            sources.append({
                "sentence": c["sentence"],
                "page_number": c["page_number"],
                "paragraph_index": c["paragraph_index"],
                "location": c["location"],
                "source_file": c["source_file"],
                "relevance_score": round(c["score"], 4),
            })

    return {
        "answer": answer_text,
        "best_match": sources[0] if sources else None,
        "sources": sources,
    }
