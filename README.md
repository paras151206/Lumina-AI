# Lumina — AI Study Assistant
<img width="1917" height="814" alt="image" src="https://github.com/user-attachments/assets/627a74b4-d7e4-4f2d-8f21-64bb05a354f6" />
<img width="1919" height="824" alt="image" src="https://github.com/user-attachments/assets/5ea5508f-f35a-4600-b411-f51c61d64408" />
<img width="1919" height="867" alt="image" src="https://github.com/user-attachments/assets/76a09d1b-f71b-4976-97d0-687ce6edffb5" />
<img width="756" height="794" alt="image" src="https://github.com/user-attachments/assets/f2790def-610f-463b-bedc-36808a697990" />
<img width="1919" height="865" alt="image" src="https://github.com/user-attachments/assets/aca7c06d-8d4b-4244-b41c-aff0bc38c682" />
<img width="1917" height="851" alt="image" src="https://github.com/user-attachments/assets/8f46c224-f7e7-43d5-85f5-1bd98156a215" />
<img width="1919" height="842" alt="image" src="https://github.com/user-attachments/assets/040b1843-760a-4528-abfe-f851b7c29e4a" />
<img width="1919" height="796" alt="image" src="https://github.com/user-attachments/assets/3ab1d699-45fa-4f42-aa45-15ed93e6aa97" />


**Live Demo:**[Lumina-AI](https://lumina-frontend-ou7l.vercel.app)

---

## What is this?

Lumina is a full-stack AI study assistant that lets you upload PDF, DOCX or TXT files and interact with them intelligently. Ask any question and get the exact 
sentence and page number. Generate test papers. Take timed quizzes with batch scoring. Get structured explanations of any topic — all sourced from your own material.

Built from scratch without any starter templates.

---

## Features

| Feature | Description |
|---|---|
| Upload | PDF, DOCX, TXT — extracts text with exact page numbers |
| Learning Mode | Ask about any topic, get a structured explanation with page references |
| Answer Finder | Get the exact sentence and page number for any question |
| Test Generator | Auto-generate MCQ, short answer or mixed test papers |
| Quiz Mode | Timed quiz with batch system, scoring and full answer review |

## Architecture

    User uploads PDF / DOCX / TXT
            ↓
    PyMuPDF extracts text block by block with page numbers
            ↓
    Text split into sentence-level chunks
            ↓
    Sentence Transformers (all-MiniLM-L6-v2) embed each chunk
            ↓
    FAISS vector index built and saved to disk
            ↓
    User asks a question
            ↓
    Query embedded → cosine similarity search over FAISS index
            ↓
    Top-k most relevant chunks retrieved with page metadata
            ↓
    Groq LLM (Llama 3.3 70B) generates answer grounded in retrieved chunks
            ↓
    Response returned with exact page number, paragraph and sentence

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, Tailwind CSS, deployed on Vercel |
| Backend | Python, FastAPI, deployed on HuggingFace Spaces |
| AI / ML | FAISS, Sentence Transformers, Groq LLM (Llama 3.3 70B) |
| File Parsing | PyMuPDF, python-docx |
| Infrastructure | Docker, HuggingFace Spaces, Vercel, GitHub |

---

## Local Development

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
set GROQ_API_KEY=your_key_here
uvicorn main:app --port 7860
```

Backend runs at: http://localhost:7860
API docs at: http://localhost:7860/docs

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Frontend runs at: http://localhost:3000

---

## Project Structure

    lumina-ai/
    ├── backend/
    │   ├── main.py
    │   ├── config.py
    │   ├── requirements.txt
    │   ├── Dockerfile
    │   ├── routers/
    │   │   ├── upload.py
    │   │   ├── learn.py
    │   │   ├── answer.py
    │   │   ├── test.py
    │   │   └── quiz.py
    │   └── services/
    │       ├── extractor.py
    │       ├── embedder.py
    │       ├── retriever.py
    │       └── llm.py
    └── frontend/
        ├── pages/
        │   ├── index.js
        │   ├── learn.js
        │   ├── answer.js
        │   ├── test.js
        │   └── quiz.js
        ├── components/
        │   └── Sidebar.js
        └── styles/
            └── globals.css
---

## Deployment

### Backend → HuggingFace Spaces
- SDK: Docker
- Port: 7860
- Set `GROQ_API_KEY` in Space secrets

### Frontend → Vercel
- Framework: Next.js
- Set `NEXT_PUBLIC_API_URL` environment variable pointing to HuggingFace Space URL

---

## Author

**Paras Panchal** — CS Student

[GitHub](https://github.com/paras151206) · [LinkedIn](https://linkedin.com/in/paraspanchal1512)

---
