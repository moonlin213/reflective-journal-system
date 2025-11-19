from __future__ import annotations

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from .summarizer import Summarizer
from .question_generator import QuestionGenerator
from .transcriber import Transcriber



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

class TranscribeResponseSegment(BaseModel):
    start: float
    end: float
    text: str


class TranscribeResponse(BaseModel):
    text: str
    language: str | None
    language_probability: float
    duration: float
    segments: list[TranscribeResponseSegment]
    model_name: str

def create_app() -> FastAPI:
    app = FastAPI(
        title="AI Summarizer",
        version="0.1.0",
        description="Minimal AI microservice for summarising reflective journals.",
    )

    summarizer = Summarizer()
    q_generator = QuestionGenerator()
    transcriber = Transcriber()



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

    @app.post("/ai/transcribe", response_model=TranscribeResponse)
    async def transcribe(file: UploadFile = File(...)) -> TranscribeResponse:
        """
        Transcribe an uploaded audio file.

        Expected content-type: multipart/form-data with a 'file' field.
        The backend can send bytes it got from Minio (or elsewhere) using requests.
        """
        print("[API] /ai/transcribe called, filename =", file.filename, flush=True)
        try:
            audio_bytes = await file.read()
            if not audio_bytes:
                raise HTTPException(status_code=400, detail="Empty audio file")

            result = transcriber.transcribe_bytes(audio_bytes)

        except HTTPException:
            raise
        except Exception as e:
            print("[API] Transcribe ERROR:", repr(e), flush=True)
            raise HTTPException(status_code=500, detail="Transcription failed") from e

        segments_models = [
            TranscribeResponseSegment(**seg) for seg in result["segments"]
        ]

        return TranscribeResponse(
            text=result["text"],
            language=result["language"],
            language_probability=result["language_probability"],
            duration=result["duration"],
            segments=segments_models,
            model_name=transcriber.model_name,
        )

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
