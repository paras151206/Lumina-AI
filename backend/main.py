from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import upload, learn, answer, test, quiz
import os

app = FastAPI(
    title="Study AI API",
    description="AI-powered study assistant — upload material, learn, find answers, take tests & quizzes",
    version="1.0.0"
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# In production, replace "*" with your Vercel frontend URL
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(learn.router,  prefix="/api/learn",  tags=["Learning"])
app.include_router(answer.router, prefix="/api/answer", tags=["Answer Finder"])
app.include_router(test.router,   prefix="/api/test",   tags=["Test"])
app.include_router(quiz.router,   prefix="/api/quiz",   tags=["Quiz"])

# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "message": "Study AI backend is running 🚀"}

@app.get("/health")
def health():
    return {"status": "healthy"}
