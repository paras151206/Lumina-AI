import json
import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.retriever import retrieve_by_topic
from services.llm import chat
from config import INDEX_DIR

router = APIRouter()


class TestRequest(BaseModel):
    session_id: str
    topic: str = ""
    num_questions: int = 5
    style: str = "mixed"


def extract_json(raw: str) -> list:
    raw = raw.strip()
    raw = re.sub(r'```json\s*', '', raw)
    raw = re.sub(r'```\s*', '', raw)
    raw = raw.strip()

    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for key in ["questions", "test", "items", "data"]:
                if key in data and isinstance(data[key], list):
                    return data[key]
    except Exception:
        pass

    try:
        match = re.search(r'\{\s*"questions"\s*:\s*\[.*?\]\s*\}', raw, re.DOTALL)
        if match:
            data = json.loads(match.group())
            return data.get("questions", [])
    except Exception:
        pass

    try:
        match = re.search(r'\[.*\]', raw, re.DOTALL)
        if match:
            arr = json.loads(match.group())
            if isinstance(arr, list):
                return arr
    except Exception:
        pass

    return []


def make_test_prompt(chunks: list, num_q: int, style: str) -> tuple:
    context = "\n\n".join(
        f"Page {c['page_number']}: {c['text'][:400]}" for c in chunks
    )

    if style == "mcq":
        format_desc = """All questions must be MCQ with 4 options.
Format: {"type":"mcq","question":"...","options":["A) ...","B) ...","C) ...","D) ..."],"answer":"A","location":"Page X"}"""
    elif style == "short":
        format_desc = """All questions must be short answer (no options).
Format: {"type":"short","question":"...","options":null,"answer":"...","location":"Page X"}"""
    else:
        format_desc = """Mix of MCQ and short answer questions.
MCQ format: {"type":"mcq","question":"...","options":["A) ...","B) ...","C) ...","D) ..."],"answer":"A","location":"Page X"}
Short format: {"type":"short","question":"...","options":null,"answer":"...","location":"Page X"}"""

    system = f"""Generate exactly {num_q} exam questions from the study material.

{format_desc}

IMPORTANT: Reply with ONLY this JSON. No markdown. No explanation. No text before or after.
{{"questions":[...]}}"""

    user = f"Study material:\n\n{context}\n\nGenerate {num_q} questions now."
    return system, user


@router.post("/")
async def generate_test(req: TestRequest):
    query = req.topic.strip() if req.topic.strip() else "main topics key concepts definitions"

    try:
        chunks = retrieve_by_topic(query, req.session_id, top_k=15, index_dir=INDEX_DIR)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if not chunks:
        raise HTTPException(status_code=422, detail="Not enough content to generate a test.")

    system_prompt, user_prompt = make_test_prompt(chunks, req.num_questions, req.style)

    try:
        raw = chat(system_prompt, user_prompt, max_tokens=4096)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")

    questions = extract_json(raw)

    valid = []
    for q in questions:
        if isinstance(q, dict) and q.get("question") and q.get("answer"):
            valid.append(q)

    if not valid:
        simple_system = f"""Create {req.num_questions} exam questions. Return ONLY a JSON array.
[{{"type":"mcq","question":"Q?","options":["A) opt1","B) opt2","C) opt3","D) opt4"],"answer":"A","location":"Page 1"}}]"""
        try:
            raw2 = chat(simple_system, f"Material:\n\n{chunks[0]['text'][:1000]}\n\nGenerate questions.", max_tokens=3000)
            valid = extract_json(raw2)
        except Exception:
            pass

    if not valid:
        raise HTTPException(
            status_code=500,
            detail="Test generation failed. Please try again."
        )

    return {
        "topic": req.topic or "General",
        "style": req.style,
        "num_questions": len(valid),
        "questions": valid,
    }