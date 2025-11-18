"""
Module to generate reflective questions for journals.
Author: Ishan (z5489595)

Uses google/flan-t5-base
"""

from __future__ import annotations

from typing import List
import re

from transformers import pipeline


def _normalize_question(q: str) -> str:
    q = " ".join((q or "").split())
    q = q.rstrip()
    if not q.endswith("?"):
        q += "?"
    return q


def _fix_hallucinated_age(q: str, src: str) -> str:
    """
    Internal function to fix AI hallucinations
    """
    src_lower = src.lower()

    # Pattern:
    def repl(match: re.Match) -> str:
        phrase = match.group(0)  # e.g. "68-year-old man"
        # If the exact 'NN-year-old' part is not in the source, replace
        age_core = re.search(r"\d{2}-year-old", phrase)
        if age_core and age_core.group(0) not in src_lower:
            return "this patient"
        return phrase

    pattern = re.compile(r"\b\d{2}-year-old(?:\s+\w+)?", re.IGNORECASE)
    return pattern.sub(repl, q)


def _is_too_generic(q: str) -> bool:
    ql = (q or "").lower().strip()
    # Just block the really useless one we saw
    if ql.startswith("what was the purpose of the consultation"):
        return True
    return False


def _fallback_questions(text: str, num_questions: int = 2) -> List[str]:
    """
    Simple template-based questions that are at least sensible and
    context-specific to a consultation.
    """
    tl = (text or "").lower()

    # Try to detect a main symptom/issue
    issue_keywords = [
        "intermittent blur",
        "end-of-day discomfort",
        "blurred vision",
        "blur",
        "discomfort",
        "dryness",
        "dry eyes",
        "ghosting",
        "redness",
        "pain",
        "headache",
    ]

    main_issue = "the patient's main concerns"
    for kw in issue_keywords:
        if kw in tl:
            main_issue = kw
            break

    # Try to detect context like contact lenses
    cl_keywords = ["contact lens", "contact lenses", "toric", "soft lenses"]
    if any(kw in tl for kw in cl_keywords):
        consult_type = "this contact lens consultation"
    else:
        consult_type = "this consultation"

    q1 = (
        f"Thinking about {consult_type}, how satisfied are you with the way you "
        f"assessed and managed {main_issue}, and what, if anything, would you "
        f"do differently next time?"
    )

    q2 = (
        "Looking ahead, what is one specific change you will make to your "
        "history-taking, examination or explanation so that a similar patient "
        "better understands the plan and feels more comfortable during the consultation?"
    )

    qs = [_normalize_question(q1), _normalize_question(q2)]
    return qs[:num_questions]


class QuestionGenerator:
    """
    Generates introspective, consultation-specific questions using a
    text2text model (default: google/flan-t5-base).
    """

    def __init__(self, model_name: str = "google/flan-t5-base") -> None:
        # If you want a bigger model, change to "google/flan-t5-large"
        self.model_name = model_name
        print("[QuestionGenerator] Initialising with model:", self.model_name, flush=True)

        self._pipeline = pipeline(
            "text2text-generation",
            model=self.model_name,
            tokenizer=self.model_name,
            device=-1,  # CPU
        )

        print("[QuestionGenerator] Pipeline created successfully", flush=True)

    def _build_prompt(self, text: str) -> str:
        text = text.strip()
        # Hard cap input length to keep it fast & safe
        words = text.split()
        max_input_words = 900
        if len(words) > max_input_words:
            text = " ".join(words[:max_input_words])

        prompt = (
            "You are an ophthalmology clinical supervisor.\n"
            "You are reading a student's reflection on a SINGLE patient consultation.\n\n"
            "Your task is to write EXACTLY TWO deep, specific, introspective reflection questions "
            "to help the student think more critically about THIS consultation.\n\n"
            "Rules:\n"
            "- Base your questions ONLY on details that appear in the reflection. "
            "Do NOT invent new ages, symptoms or findings.\n"
            "- Focus on clinical reasoning, patient-centred communication, and future improvement.\n"
            "- Avoid very generic questions like 'What was the purpose of the consultation?'.\n"
            "- Output format:\n"
            "  Q1: <question 1>\n"
            "  Q2: <question 2>\n\n"
            "Reflection:\n"
            f"{text}\n\n"
            "Questions:\n"
            "Q1: "
        )
        return prompt

    def _parse_output(self, raw: str) -> List[str]:
        """
        Parse the model output into a list [q1, q2] (without Q1:/Q2:).
        """
        raw = (raw or "").strip()
        if not raw:
            return []

        lines = [l.strip() for l in raw.splitlines() if l.strip()]
        questions: List[str] = []

        # Prefer explicit Q1/Q2 lines
        for line in lines:
            m = re.match(r"Q\d+\s*[:\-]\s*(.+)", line, re.IGNORECASE)
            if m:
                questions.append(m.group(1).strip())

        if len(questions) >= 2:
            return questions[:2]

        # Fallback: split on '?'
        text = " ".join(raw.split())
        parts = [p.strip() for p in re.split(r"\?+", text) if p.strip()]
        qs: List[str] = []
        for p in parts:
            if p.lower().startswith("q1"):
                p = re.sub(r"^q1\s*[:\-]\s*", "", p, flags=re.IGNORECASE)
            if p.lower().startswith("q2"):
                p = re.sub(r"^q2\s*[:\-]\s*", "", p, flags=re.IGNORECASE)
            qs.append(p.strip())
        return qs[:2]

    def generate_questions(self, text: str, num_questions: int = 2) -> List[str]:
        """
        Generate up to num_questions reflective questions.
        """
        text = text or ""
        text_stripped = text.strip()

        # If text is tiny, just fall back
        if len(text_stripped.split()) < 30:
            print("[QuestionGenerator] Text too short, using fallback", flush=True)
            return _fallback_questions(text, num_questions=num_questions)

        prompt = self._build_prompt(text)

        try:
            out = self._pipeline(
                prompt,
                max_new_tokens=128,
                do_sample=False,
                num_beams=4,
            )
            raw = out[0]["generated_text"]
            print("[QuestionGenerator] Raw output:", raw, flush=True)

            candidates = self._parse_output(raw)
            print("[QuestionGenerator] Parsed candidates:", candidates, flush=True)

            cleaned: List[str] = []
            for q in candidates:
                if not q:
                    continue
                q_norm = _normalize_question(q)
                q_norm = _fix_hallucinated_age(q_norm, text_stripped)
                if _is_too_generic(q_norm):
                    print("[QuestionGenerator] Dropping too generic:", q_norm, flush=True)
                    continue
                cleaned.append(" ".join(q_norm.split()))

            # Top up with fallback if we have fewer than needed
            if len(cleaned) < num_questions:
                fb = _fallback_questions(text, num_questions=num_questions)
                for q in fb:
                    if len(cleaned) >= num_questions:
                        break
                    if q not in cleaned:
                        cleaned.append(q)

            # Trim to exactly num_questions
            if len(cleaned) > num_questions:
                cleaned = cleaned[:num_questions]

            return cleaned

        except Exception as e:
            print("[QuestionGenerator] ERROR during model call:", repr(e), flush=True)
            return _fallback_questions(text, num_questions=num_questions)
