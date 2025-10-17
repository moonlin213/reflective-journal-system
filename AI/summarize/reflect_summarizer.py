from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict
import re, math, random
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    BartForConditionalGeneration,
    BartTokenizerFast,
    LEDForConditionalGeneration,
    LEDTokenizerFast,
)

# ----------------------------- Data -----------------------------------

@dataclass
class ReflectionInput:
    case_summary: str
    strengths: str = ""
    improvements: str = ""
    competencies_unsat: List[str] = field(default_factory=list)
    consultation_type: str = "Other"

    def as_text(self) -> str:
        blocks = [
            f"Case Summary:\n{self.case_summary.strip()}",
            f"Strengths:\n{self.strengths.strip()}" if self.strengths else "",
            f"Improvements:\n{self.improvements.strip()}" if self.improvements else "",
            f"Unsatisfactory Competencies:\n{', '.join(self.competencies_unsat)}" if self.competencies_unsat else "",
            f"Consultation Type:\n{self.consultation_type}" if self.consultation_type else "",
        ]
        return "\n\n".join([b for b in blocks if b]).strip()


# ----------------------------- Helpers --------------------------------

def _set_seed(seed: int = 42):
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def _clean_sentence(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = s.rstrip(" ;,")
    if s and s[-1] not in ".?!":
        s += "."
    return s

def _limit_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(",.;") + "."

def _split_into_chunks(text: str, max_tokens: int, tokenizer) -> List[str]:
    """
    Splits text into roughly token-sized chunks using the tokenizer length heuristic.
    """
    sentences = re.split(r"(?<=[\.\?\!])\s+", text)
    chunks, current = [], ""
    for s in sentences:
        candidate = (current + " " + s).strip() if current else s
        if len(tokenizer(candidate).input_ids) <= max_tokens:
            current = candidate
        else:
            if current:
                chunks.append(current)
            # if even a single sentence is too long, hard split it
            if len(tokenizer(s).input_ids) > max_tokens:
                words = s.split()
                step = max(32, int(len(words) * max_tokens / len(tokenizer(s).input_ids)))
                for i in range(0, len(words), step):
                    part = " ".join(words[i:i+step])
                    chunks.append(part)
                current = ""
            else:
                current = s
    if current:
        chunks.append(current)
    return chunks

def _postprocess_bullets(lines: List[str], max_len: int = 5) -> List[str]:
    # Keep non-empty, unique, concise
    seen, out = set(), []
    for L in lines:
        L = _clean_sentence(L)
        key = L.lower()
        if L and key not in seen:
            out.append(L)
            seen.add(key)
        if len(out) >= max_len:
            break
    return out

# ----------------------------- Summarizer ------------------------------

class ReflectSummarizer:
    def __init__(
        self,
        device: str = "auto",
        seed: int = 42,
        bart_model_id: str = "facebook/bart-large-cnn",
        led_model_id: str = "allenai/led-base-16384",   # optional long-doc model
        use_led_for_long: bool = True,
        long_threshold_chars: int = 8000,               # if text > threshold, try LED
    ):
        _set_seed(seed)
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        # BART (fast path, no sentencepiece)
        self.bart_tok: BartTokenizerFast = AutoTokenizer.from_pretrained(bart_model_id, use_fast=True)
        self.bart: BartForConditionalGeneration = AutoModelForSeq2SeqLM.from_pretrained(bart_model_id).to(self.device)

        # LED (optional for long docs)
        self.use_led_for_long = use_led_for_long
        if use_led_for_long:
            self.led_tok: LEDTokenizerFast = AutoTokenizer.from_pretrained(led_model_id, use_fast=True)
            self.led: LEDForConditionalGeneration = AutoModelForSeq2SeqLM.from_pretrained(led_model_id).to(self.device)

        self.long_threshold_chars = long_threshold_chars

    # ---------- Core low-level summarizers ----------

    def _bart_summarize(self, text: str, target_words: int = 120) -> str:
        """
        Sliding-window summarize with BART; combine chunk summaries then re-summarize.
        """
        tok = self.bart_tok
        max_tokens = 1024  # BART-large max
        chunks = _split_into_chunks(text, max_tokens - 64, tok)
        partials = []
        for ch in chunks:
            inputs = tok([ch], return_tensors="pt", truncation=True, max_length=max_tokens).to(self.device)
            summary_ids = self.bart.generate(
                **inputs,
                num_beams=4,
                length_penalty=2.0,
                max_length=220,
                min_length=60,
                no_repeat_ngram_size=3,
                early_stopping=True,
            )
            partial = tok.decode(summary_ids[0], skip_special_tokens=True).strip()
            partials.append(partial)

        combined = " ".join(partials)
        # Final pass to keep it tight
        inputs = tok([combined], return_tensors="pt", truncation=True, max_length=max_tokens).to(self.device)
        summary_ids = self.bart.generate(
            **inputs,
            num_beams=4,
            length_penalty=2.0,
            max_length=200,
            min_length=60,
            no_repeat_ngram_size=3,
            early_stopping=True,
        )
        out = tok.decode(summary_ids[0], skip_special_tokens=True).strip()
        return _limit_words(_clean_sentence(out), target_words)

    def _led_summarize(self, text: str, target_words: int = 160) -> str:
        """
        LED summarization for long docs. We set the first tokens to global attention.
        """
        tok = self.led_tok
        max_len = 4096  # to keep memory sensible
        inputs = tok(text, return_tensors="pt", truncation=True, max_length=max_len).to(self.device)
        # global attention on BOS
        global_attention_mask = torch.zeros_like(inputs["input_ids"])
        global_attention_mask[:, 0] = 1
        summary_ids = self.led.generate(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            global_attention_mask=global_attention_mask,
            num_beams=4,
            max_length=220,
            min_length=80,
            no_repeat_ngram_size=3,
            early_stopping=True,
        )
        out = tok.decode(summary_ids[0], skip_special_tokens=True).strip()
        return _limit_words(_clean_sentence(out), target_words)

    # ---------- Public API ----------

    def summarize(self, entry: ReflectionInput) -> Dict:
        """
        Returns TL;DR + skim bullets + coach note.
        """
        text = entry.as_text()

        # choose model
        use_led = self.use_led_for_long and (len(text) > self.long_threshold_chars)

        # Main summary
        if use_led:
            main = self._led_summarize(text, target_words=120)
        else:
            main = self._bart_summarize(text, target_words=120)

        # TL;DR (≈40 words) — compress main again with BART (cheap and fast)
        tldr = self._bart_summarize(main, target_words=40)

        # Heuristic bullets from main + raw fields
        key_points = []
        # pull 2–4 informative sentences
        for sent in re.split(r"(?<=[\.\?\!])\s+", main):
            if 8 <= len(sent.split()) <= 28:
                key_points.append(sent)
        key_points = _postprocess_bullets(key_points, max_len=4)

        risks = []
        # mine common flag words
        flag_words = ["risk", "error", "uncertain", "insufficient", "delay", "overrun", "missed", "concern", "flag"]
        raw = f"{entry.case_summary}\n{entry.improvements}"
        for line in re.split(r"[\n\.]+", raw):
            L = line.strip()
            if any(w in L.lower() for w in flag_words) and len(L.split()) >= 5:
                risks.append(L)
        if not risks and entry.improvements:
            # fallback: convert improvements clauses to bullets
            for chunk in re.split(r"[;•\-–]\s+|\n", entry.improvements):
                if chunk.strip():
                    risks.append(f"Improvement focus: {chunk.strip()}")
        risks = _postprocess_bullets(risks, max_len=3)

        next_steps = []
        # derive next steps from improvements and competencies
        if entry.improvements:
            for chunk in re.split(r"[;•\-–]\s+|\n", entry.improvements):
                c = chunk.strip()
                if c:
                    # turn into an action format
                    next_steps.append(f"Plan: {c} — specify test/metric and time window.")
        for comp in entry.competencies_unsat[:3]:
            next_steps.append(f"Address '{comp}': schedule targeted practice and define a success check.")
        next_steps = _postprocess_bullets(next_steps, max_len=4)

        # Coach note: concise nudge tied to gaps
        if entry.competencies_unsat:
            top_gap = entry.competencies_unsat[0]
            coach = f"Focus on {top_gap}: write a 3-step mini-plan and one measurable success criterion for the next clinic."
        elif entry.improvements:
            coach = f"Turn your main improvement into a checklist you can follow in-room; validate with a single metric at next visit."
        else:
            coach = "Set one measurable objective for the next visit and note how you’ll verify it in ≤2 minutes."

        return {
            "tldr": tldr,
            "skim": {
                "key_points": key_points,
                "risks_flags": risks,
                "next_steps": next_steps
            },
            "coach_note": coach
        }


# --------------------------- Demo (CLI) --------------------------------

if __name__ == "__main__":
    entry = ReflectionInput(
        case_summary="67-year-old with elevated IOP and suspicious cupping. Visual field showed many false negatives. Patient reports dryness after extended screen time.",
        strengths="Clear explanation of results and empathetic communication.",
        improvements="Time overrun; inconsistent tonometry technique; VF reliability low due to fixation losses.",
        competencies_unsat=["Tonometry", "Case Analysis"],
        consultation_type="DFE & VF"
    )
    summ = ReflectSummarizer(device="auto")
    out = summ.summarize(entry)
    print("TL;DR:\n", out["tldr"])
    print("\nKey points:", *out["skim"]["key_points"], sep="\n - ")
    print("\nRisks/flags:", *out["skim"]["risks_flags"], sep="\n - ")
    print("\nNext steps:", *out["skim"]["next_steps"], sep="\n - ")
    print("\nCoach note:", out["coach_note"])
