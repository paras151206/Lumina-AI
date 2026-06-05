import json
import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.retriever import retrieve_for_quiz
from services.llm import chat
from config import INDEX_DIR

router = APIRouter()

QUESTIONS_PER_CALL = 5


class QuizRequest(BaseModel):
    session_id: str
    num_questions: int = 10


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
            for key in ["questions", "quiz", "items", "data"]:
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
            if isinstance(arr, list) and len(arr) > 0:
                return arr
    except Exception:
        pass

    return []


def make_prompt(chunks: list, num_q: int, seen_questions: list) -> tuple:
    context = "\n\n".join(
        f"Page {c['page_number']}: {c['text'][:300]}" for c in chunks
    )

    avoid = ""
    if seen_questions:
        avoid = "\n\nDo NOT generate questions similar to:\n" + "\n".join(
            f"- {q['question']}" for q in seen_questions[-10:]
        )

    system = f"""Generate exactly {num_q} multiple choice quiz questions based on the study material.

IMPORTANT: Reply with ONLY the JSON below. No explanation. No markdown. No extra text.

{{"questions":[{{"question":"...","options":["A) ...","B) ...","C) ...","D) ..."],"correct":"A","explanation":"...","location":"Page 1"}}]}}{avoid}"""

    user = f"Study material:\n\n{context}\n\nGenerate {num_q} questions now."
    return system, user


@router.post("/")
async def generate_quiz(req: QuizRequest):
    if req.num_questions < 1:
        raise HTTPException(status_code=400, detail="num_questions must be at least 1.")
    if req.num_questions > 60:
        raise HTTPException(status_code=400, detail="Maximum 60 questions per session.")

    try:
        chunks = retrieve_for_quiz(
            req.session_id,
            num_topics=min(req.num_questions * 3, 60),
            index_dir=INDEX_DIR
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if not chunks:
        raise HTTPException(status_code=422, detail="No content found. Please upload your material first.")

    all_questions = []
    remaining = req.num_questions
    chunk_offset = 0
    max_attempts = (req.num_questions // QUESTIONS_PER_CALL) + 3

    for attempt in range(max_attempts):
        if remaining <= 0:
            break

        batch_size = min(remaining, QUESTIONS_PER_CALL)

        end = min(chunk_offset + 10, len(chunks))
        chunk_slice = chunks[chunk_offset:end]
        if not chunk_slice:
            chunk_offset = 0
            chunk_slice = chunks[:10]

        system_prompt, user_prompt = make_prompt(
            chunk_slice,
            batch_size,
            seen_questions=all_questions
        )

        try:
            raw = chat(system_prompt, user_prompt, max_tokens=2048)
        except Exception as e:
            if all_questions:
                break
            raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")

        batch = extract_json(raw)

        valid = []
        for q in batch:
            if (
                isinstance(q, dict)
                and q.get("question")
                and q.get("options")
                and len(q.get("options", [])) >= 2
                and q.get("correct")
            ):
                valid.append(q)

        if valid:
            all_questions.extend(valid)
            remaining -= len(valid)
            chunk_offset = (chunk_offset + 5) % len(chunks)
        else:
            chunk_offset = (chunk_offset + 3) % len(chunks)

    if not all_questions:
        raise HTTPException(
            status_code=500,
            detail="Could not generate quiz questions. Please try again — the AI occasionally has JSON formatting issues."
        )

    return {
        "num_questions": len(all_questions),
        "time_per_question": 30,
        "questions": all_questions[:req.num_questions],
    }