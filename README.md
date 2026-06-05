# 📚 Study AI

> Upload your study material. Learn, find answers, take tests, and quiz yourself — powered by AI.

---

## Project Structure

```
study-ai/
├── backend/         ← FastAPI (Python) — deploy to HuggingFace Spaces
│   ├── main.py
│   ├── routers/     ← upload, learn, answer, test, quiz
│   ├── services/    ← extractor, embedder, retriever, llm
│   ├── Dockerfile
│   └── requirements.txt
└── frontend/        ← Next.js — deploy to Vercel
    ├── pages/       ← index, learn, answer, test, quiz
    ├── components/  ← Sidebar
    └── lib/api.js   ← all API calls
```

---

## Local Development

### 1. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set API keys
cp .env.example .env
# Edit .env and add your GROQ_API_KEY (free at console.groq.com)

# Run
uvicorn main:app --reload --port 7860
```

Backend will be at: http://localhost:7860  
Swagger docs: http://localhost:7860/docs

### 2. Frontend

```bash
cd frontend

# Install
npm install

# Set API URL
cp .env.example .env.local
# .env.local already points to localhost:7860

# Run
npm run dev
```

Frontend will be at: http://localhost:3000

---

## Deployment

### Backend → HuggingFace Spaces

1. Go to https://huggingface.co/new-space
2. Choose **Docker** as SDK
3. Clone the Space repo and copy the `backend/` folder contents into it
4. In Space Settings → Variables, add:
   - `GROQ_API_KEY` = your Groq key
5. Push → auto-deploys
6. Your API URL: `https://<username>-<space-name>.hf.space`

### Frontend → Vercel

```bash
cd frontend
npx vercel

# When prompted, set environment variable:
# NEXT_PUBLIC_API_URL = https://<your-space>.hf.space
```

Or connect GitHub repo to Vercel dashboard and add the env var there.

---

## API Keys (Free)

| Service | URL | Free Tier |
|---|---|---|
| Groq (LLM) | https://console.groq.com | ✅ Free, fast |
| HuggingFace | https://huggingface.co/settings/tokens | ✅ Free inference |

---

## Features

| Mode | What it does |
|---|---|
| **Upload** | Accepts PDF, DOCX, TXT. Extracts text with page numbers. Builds FAISS vector index. |
| **Learning** | Type a topic → get a structured explanation sourced from your material with page refs. |
| **Answer Finder** | Ask any question → get the exact sentence + page number + paragraph location. |
| **Test** | Generates MCQ / short-answer / mixed test papers. Toggle answer reveal per question. |
| **Quiz** | Timed 30s-per-question quiz with scoring and explanations. |

---

## Tech Stack

- **Backend**: FastAPI, PyMuPDF, sentence-transformers, FAISS, LangChain, Groq
- **Frontend**: Next.js 14, Tailwind CSS, React Markdown
- **Deployment**: HuggingFace Spaces (Docker) + Vercel
