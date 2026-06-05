---
title: Lumina Backend
emoji: 📚
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
---

# Lumina Backend API

AI-powered study assistant backend. Upload PDFs/DOCX and interact with them through:
- **Answer Finder** — exact sentence + page number
- **Learning Mode** — structured topic explanations  
- **Test Generator** — MCQ and short-answer tests
- **Quiz Mode** — timed interactive quiz

## Environment Variables (set in Space settings)

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Get free key at console.groq.com |
| `HF_API_KEY` | Optional fallback — HuggingFace token |

## API Docs

Visit `https://<your-space>.hf.space/docs` for the interactive Swagger UI.
