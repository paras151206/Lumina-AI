import os
from typing import List, Dict

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
HF_API_KEY   = os.getenv("HF_API_KEY", "")
GROQ_MODEL   = "llama-3.3-70b-versatile"


def chat(system_prompt: str, user_prompt: str, max_tokens: int = 4096) -> str:
    if GROQ_API_KEY:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content.strip()
    elif HF_API_KEY:
        import requests
        API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3"
        headers = {"Authorization": f"Bearer {HF_API_KEY}"}
        full_prompt = f"[INST] {system_prompt}\n\n{user_prompt} [/INST]"
        payload = {"inputs": full_prompt, "parameters": {"max_new_tokens": max_tokens, "temperature": 0.3}}
        r = requests.post(API_URL, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()[0]["generated_text"].split("[/INST]")[-1].strip()
    else:
        raise EnvironmentError("No LLM API key found. Set GROQ_API_KEY or HF_API_KEY.")


def build_answer_prompt(question: str, context_chunks: List[Dict]) -> tuple:
    context = "\n\n".join(
        f"[{c['location']} | {c['source_file']}]\n{c['sentence']}"
        for c in context_chunks
    )
    system = (
        "You are a precise study assistant. Use ONLY the provided context to answer the question. "
        "Always cite the exact location (page number, paragraph) where the answer was found. "
        "Format: Answer first, then 'Found at: <location>'. "
        "If the answer is not in the context, say 'Not found in the uploaded material.'"
    )
    user = f"Question: {question}\n\nContext:\n{context}"
    return system, user


def build_learn_prompt(topic: str, context_chunks: List[Dict]) -> tuple:
    context = "\n\n".join(
        f"[{c['location']}]\n{c['text']}" for c in context_chunks
    )
    system = (
        "You are an expert tutor. Explain the given topic clearly and thoroughly "
        "using ONLY the provided material. Structure your response with: "
        "1. Simple definition, 2. Key points, 3. Examples from the material. "
        "Reference page numbers where relevant."
    )
    user = f"Topic: {topic}\n\nMaterial:\n{context}"
    return system, user


def build_test_prompt(context_chunks: List[Dict], num_questions: int = 5, style: str = "mixed") -> tuple:
    context = "\n\n".join(
        f"[{c['location']}]\n{c['text']}" for c in context_chunks
    )
    style_instruction = {
        "mcq":   "Generate ONLY multiple-choice questions with 4 options each.",
        "short": "Generate ONLY short-answer questions (no options needed).",
        "mixed": "Mix of multiple-choice and short-answer questions.",
    }.get(style, "mixed")

    system = f"""You are an exam paper generator. {style_instruction}

Return ONLY a JSON object. No markdown, no explanation, no text before or after.

For MCQ format:
{{"questions": [{{"type": "mcq", "question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "answer": "A", "location": "Page X"}}]}}

For short answer format:
{{"questions": [{{"type": "short", "question": "...", "options": null, "answer": "...", "location": "Page X"}}]}}"""

    user = f"Generate exactly {num_questions} questions from this material:\n\n{context}"
    return system, user