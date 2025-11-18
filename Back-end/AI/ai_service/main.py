from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .summarizer import Summarizer
from .question_generator import QuestionGenerator



class SummarizeRequest(BaseModel):
    text: str = Field(..., description="Full journal reflection text")
    max_words: int = Field(
        160,
        ge=20,
        le=400,
        description="Approximate maximum number of words in the summary",
    )


class SummarizeResponse(BaseModel):
    summary: str
    model_name: str

class QuestionRequest(BaseModel):
    text: str = Field(..., description="Full journal reflection text")

class QuestionResponse(BaseModel):
    questions: list[str]
    model_name: str

def create_app() -> FastAPI:
    app = FastAPI(
        title="AI Summarizer",
        version="0.1.0",
        description="Minimal AI microservice for summarising reflective journals.",
    )

    summarizer = Summarizer()
    q_generator = QuestionGenerator()


    @app.post("/ai/summarize", response_model=SummarizeResponse)
    def summarize(req: SummarizeRequest) -> SummarizeResponse:
        print("[API] /ai/summarize called, max_words =", req.max_words, flush=True)
        summary = summarizer.summarize(req.text, max_words=req.max_words)
        print("[API] Summary words:", len(summary.split()), flush=True)
        return SummarizeResponse(
            summary=summary,
            model_name=summarizer.model_name,
        )

    @app.post("/ai/questions", response_model=QuestionResponse)
    def generate_questions(req: QuestionRequest) -> QuestionResponse:
        print("[API] /ai/questions called", flush=True)
        questions = q_generator.generate_questions(req.text)
        print("[API] Returned questions:", len(questions), flush=True)
        # Ensure each question is a single line
        questions = [" ".join(q.split()) for q in questions]
        return QuestionResponse(
            questions=questions,
            model_name=q_generator.model_name,
        )

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
