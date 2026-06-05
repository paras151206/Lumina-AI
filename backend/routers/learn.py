"""
learn.py
POST /api/learn
Explains a topic using content from the uploaded material.
"""

from config import INDEX_DIR
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.retriever import retrieve_by_topic
from services.llm import chat, build_learn_prompt

router = APIRouter()


class LearnRequest(BaseModel):
    session_id: str
    topic: str
    depth: str = "normal"   # "simple" | "normal" | "detailed"


@router.post("/")
async def learn_topic(req: LearnRequest):
    """
    Returns a structured explanation of a topic using the uploaded material.
    """
    if not req.topic.strip():
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")

    top_k = {"simple": 5, "normal": 8, "detailed": 15}.get(req.depth, 8)

    try:
        chunks = retrieve_by_topic(req.topic, req.session_id, top_k=top_k, index_dir=INDEX_DIR)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if not chunks:
        return {"explanation": "No relevant content found for this topic.", "sources": []}

    system_prompt, user_prompt = build_learn_prompt(req.topic, chunks)
    try:
        explanation = chat(system_prompt, user_prompt)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")

    sources = [
        {
            "page_number": c["page_number"],
            "location": c["location"],
            "source_file": c["source_file"],
            "preview": c["text"][:120] + "...",
        }
        for c in chunks
    ]

    return {
        "topic": req.topic,
        "explanation": explanation,
        "sources": sources,
    }
