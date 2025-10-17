"""
hf_qg_module.py — Open-source question generation with Hugging Face Transformers

What it does
------------
- Reads a student's reflective entry (case summary, strengths, improvements, etc.).
- Generates non-generic follow-up questions using open-source T5 QG models.
- Three strategies:
  1) end2end   — context → questions
  2) highlight — auto-inserts <hl> around likely “gaps” to steer QG
  3) hybrid    — combines both, dedupes, trims to N

Why this?
---------
- Fully self-hosted (open-source models), no external API calls.
- Deterministic (seeded) and simple to drop into FastAPI/Django.

Models (changeable)
-------------------
- End-to-end:    "ThomasSimonini/t5-end2end-question-generation"
- Highlight QG:  "valhalla/t5-base-qg-hl"
  (You can swap to distil variants like "valhalla/distilt5-qa-qg-hl-6-4" for speed.)

Usage
-----
from hf_qg_module import ReflectQG, ReflectionInput
qg = ReflectQG(device="auto", seed=42)
entry = ReflectionInput(case_summary="...", competencies_unsat=["Tonometry"])
questions = qg.generate(entry, num_questions=5, strategy="hybrid")
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
import re, random, torch

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


# ----------------------------- Data Model -----------------------------

@dataclass
class ReflectionInput:
    case_summary: str
    strengths: str = ""
    improvements: str = ""
    competencies_unsat: List[str] = field(default_factory=list)
    consultation_type: str = "Other"

    def as_text(self) -> str:
        """Concatenate fields into a single context string for the model."""
        blocks = [
            f"Case Summary: {self.case_summary}".strip(),
            f"Strengths: {self.strengths}".strip() if self.strengths else "",
            f"Improvements: {self.improvements}".strip() if self.improvements else "",
            f"Unsatisfactory Competencies: {', '.join(self.competencies_unsat)}".strip() if self.competencies_unsat else "",
            f"Consultation Type: {self.consultation_type}".strip() if self.consultation_type else "",
        ]
        return "\n".join([b for b in blocks if b])


# -------------------------- Helpers/Formatters -------------------------

def _set_seed(seed: int = 42):
    random.seed(seed)
    try:
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except Exception:
        pass

def _sentence_cleanup(s: str) -> str:
    s = s.strip().replace("Q:", "").replace("Question:", "").strip()
    # ensure it ends with '?'
    if not s.endswith("?"):
        s = (s + "?").replace("??", "?")
    # collapse whitespace
    s = re.sub(r"\s+", " ", s)
    # cap very long outputs
    words = s.split()
    if len(words) > 28:
        s = " ".join(words[:28]).rstrip(",.;") + "?"
    # capitalise first char
    if s and s[0].islower():
        s = s[0].upper() + s[1:]
    return s

def _dedupe_keep_order(items: List[str]) -> List[str]:
    seen = set()
    out = []
    for it in items:
        key = it.lower().strip()
        if key not in seen:
            out.append(it)
            seen.add(key)
    return out


# --------------------------- Model Wrappers ----------------------------

class _Seq2SeqQG:
    """Thin wrapper around a seq2seq model for QG."""
    def __init__(self, model_id: str, device: str = "auto"):
        self.model_id = model_id
        self.tokenizer = AutoTokenizer.from_pretrained(model_id, use_fast = False)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        self.model.to(self.device)

    def _generate(self, prompt: str, num_return_sequences: int = 5) -> List[str]:
        x = self.tokenizer([prompt], return_tensors="pt", truncation=True)
        x = {k: v.to(self.device) for k, v in x.items()}
        y = self.model.generate(
            **x,
            max_length=64,
            num_beams=4,
            no_repeat_ngram_size=2,
            num_return_sequences=num_return_sequences,
            early_stopping=True,
        )
        outs = [self.tokenizer.decode(o, skip_special_tokens=True).strip() for o in y]
        return outs


class End2EndQG(_Seq2SeqQG):
    """T5 end-to-end QG: context → questions."""
    def generate(self, context: str, k: int = 5) -> List[str]:
        prompt = "generate questions: " + context
        outs = self._generate(prompt, num_return_sequences=k)
        return [_sentence_cleanup(o) for o in outs if o]


class HighlightQG(_Seq2SeqQG):
    """T5 highlight-based QG: add <hl> around key spans to aim the question."""
    def _auto_highlight(self, context: str, keywords: List[str]) -> str:
        text = context
        for kw in keywords:
            # simple first-occurrence highlight
            pattern = re.compile(re.escape(kw), re.IGNORECASE)
            text, _ = pattern.subn(lambda m: f"<hl> {m.group(0)} <hl>", text, count=1)
        return text

    def generate(self, context: str, keywords: List[str], k: int = 5) -> List[str]:
        ctx = self._auto_highlight(context, keywords)
        prompt = f"generate question: {ctx} </s>"
        outs = self._generate(prompt, num_return_sequences=k)
        return [_sentence_cleanup(o) for o in outs if o]


# ----------------------------- Orchestrator ----------------------------

class ReflectQG:
    def __init__(
        self,
        end2end_model_id: str = "ThomasSimonini/t5-end2end-question-generation",
        highlight_model_id: str = "valhalla/t5-base-qg-hl",
        device: str = "auto",
        seed: int = 42,
    ):
        _set_seed(seed)
        self.end2end = End2EndQG(end2end_model_id, device=device)
        self.highlight = HighlightQG(highlight_model_id, device=device)

    def _keywords_from_entry(self, entry: ReflectionInput) -> List[str]:
        kws = list(entry.competencies_unsat)
        extra = re.findall(r"[A-Za-z]{4,}", entry.improvements or "")
        kws += extra[:3]
        # dedupe while preserving order
        seen = set()
        out = []
        for k in kws:
            k = k.strip()
            if k and k.lower() not in seen:
                out.append(k)
                seen.add(k.lower())
        return out[:5]

    def generate(
        self,
        entry: ReflectionInput,
        num_questions: int = 5,
        strategy: str = "hybrid",   # "end2end" | "highlight" | "hybrid"
    ) -> List[str]:
        if strategy not in {"end2end", "highlight", "hybrid"}:
            raise ValueError("strategy must be 'end2end', 'highlight', or 'hybrid'")

        ctx = entry.as_text()
        out: List[str] = []

        if strategy in {"end2end", "hybrid"}:
            out += self.end2end.generate(ctx, k=num_questions)

        if strategy in {"highlight", "hybrid"}:
            kws = self._keywords_from_entry(entry)
            out += self.highlight.generate(ctx, keywords=kws, k=num_questions)

        out = _dedupe_keep_order([_sentence_cleanup(q) for q in out if q])
        return out[:max(1, num_questions)]


# ------------------------------- Demo ----------------------------------

if __name__ == "__main__":
    qg = ReflectQG(device="auto", seed=42)
    sample = ReflectionInput(
        case_summary="67-year-old with elevated IOP and suspicious cupping; VF had many false negatives.",
        strengths="Explained results clearly to the patient.",
        improvements="Time overrun; tonometry technique inconsistent.",
        competencies_unsat=["Tonometry", "Case Analysis"],
        consultation_type="DFE & VF",
    )
    qs = qg.generate(sample, num_questions=5, strategy="hybrid")
    for i, q in enumerate(qs, 1):
        print(f"{i}. {q}")
