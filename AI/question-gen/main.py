# pip install fastapi uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional

from hf_qg_module import ReflectQG, ReflectionInput

app = FastAPI()
qg = ReflectQG(device="auto", seed=42)

class JournalPayload(BaseModel):
    case_summary: str
    strengths: Optional[str] = ""
    improvements: Optional[str] = ""
    competencies_unsat: List[str] = []
    consultation_type: Optional[str] = "Other"
    num_questions: int = 5
    strategy: str = "hybrid"  # "end2end" | "highlight" | "hybrid"

@app.post("/journals/{journal_id}/prompts")
def generate_prompts(journal_id: str, payload: JournalPayload):
    entry = ReflectionInput(
        case_summary=payload.case_summary,
        strengths=payload.strengths or "",
        improvements=payload.improvements or "",
        competencies_unsat=payload.competencies_unsat or [],
        consultation_type=payload.consultation_type or "Other",
    )
    prompts = qg.generate(entry, num_questions=payload.num_questions, strategy=payload.strategy)
    return {"journal_id": journal_id, "prompts": prompts}
