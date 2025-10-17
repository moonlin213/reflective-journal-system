# text_summarizer.py
# pip install "transformers>=4.42.0" "torch>=2.1.0"
# Optional for more file types:
#   pip install python-docx pypdf

from __future__ import annotations
import re, random, torch, os, io, sys, argparse
from typing import List, Dict, Optional
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_ID = "facebook/bart-large-cnn"   # no sentencepiece needed (RoBERTa/BPE)

# ---- Optional imports (best-effort) ----
try:
    import docx  # from python-docx
except Exception:
    docx = None

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None


def _set_seed(seed: int = 42):
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def _split_by_tokens(text: str, tokenizer, max_tokens: int) -> List[str]:
    sentences = re.split(r"(?<=[\.\?\!])\s+", text)
    chunks, cur = [], ""
    for s in sentences:
        candidate = (cur + " " + s).strip() if cur else s
        if len(tokenizer(candidate).input_ids) <= max_tokens:
            cur = candidate
        else:
            if cur:
                chunks.append(cur)
            # if a single sentence is too long, hard-split by words
            if len(tokenizer(s).input_ids) > max_tokens:
                words = s.split()
                step = max(50, int(len(words) * max_tokens / len(tokenizer(s).input_ids)))
                for i in range(0, len(words), step):
                    chunks.append(" ".join(words[i:i+step]))
                cur = ""
            else:
                cur = s
    if cur:
        chunks.append(cur)
    return chunks

def _read_text_from_file(path: str) -> str:
    """Lightweight file reader. Supports:
       - .txt/.md/.rtf (plain read)
       - .docx (if python-docx installed)
       - .pdf (if pypdf installed)
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    ext = os.path.splitext(path)[1].lower()

    if ext in {".txt", ".md", ".rtf"}:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    if ext == ".docx":
        if docx is None:
            raise RuntimeError("Reading .docx requires 'python-docx'. Install: pip install python-docx")
        d = docx.Document(path)
        return "\n".join([p.text for p in d.paragraphs])

    if ext == ".pdf":
        if PdfReader is None:
            raise RuntimeError("Reading .pdf requires 'pypdf'. Install: pip install pypdf")
        reader = PdfReader(path)
        texts = []
        for page in reader.pages:
            try:
                texts.append(page.extract_text() or "")
            except Exception:
                pass
        return "\n".join(texts).strip()

    # Fallback: try utf-8 read
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

class TextSummarizer:
    def __init__(self, device: str = "auto", seed: int = 42):
        _set_seed(seed)
        self.device = "cuda" if (device == "auto" and torch.cuda.is_available()) else ("cpu" if device == "auto" else device)
        self.tok = AutoTokenizer.from_pretrained(MODEL_ID, use_fast=True)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID).to(self.device)
        self.max_tokens = 1024  # BART limit

    def _summ(self, text: str, min_len: int, max_len: int) -> str:
        x = self.tok([text], return_tensors="pt", truncation=True, max_length=self.max_tokens).to(self.device)
        y = self.model.generate(
            **x,
            num_beams=4,
            no_repeat_ngram_size=3,
            length_penalty=2.0,
            min_length=min_len,
            max_length=max_len,
            early_stopping=True,
        )
        return self.tok.decode(y[0], skip_special_tokens=True).strip()

    def summarize_text(self, text: str) -> Dict[str, str]:
        """Returns {'tldr': ~40 words, 'summary': ~150-200 words}."""
        text = text.strip()
        if not text:
            return {"tldr": "", "summary": ""}

        # 1) Windowed pass for long inputs
        chunks = _split_by_tokens(text, self.tok, self.max_tokens - 64)
        parts = [self._summ(ch, min_len=60, max_len=220) for ch in chunks]
        combined = " ".join(parts)

        # 2) Final, tighter summary
        summary = self._summ(combined, min_len=100, max_len=240)

        # 3) TL;DR from the summary (short compression)
        tldr = self._summ(summary, min_len=30, max_len=80)

        return {"tldr": tldr, "summary": summary}

    def summarize_file(self, path: str) -> Dict[str, str]:
        """Read a file and summarize its contents."""
        text = _read_text_from_file(path)
        return self.summarize_text(text)


# --- CLI ---
def _cli():
    parser = argparse.ArgumentParser(description="Summarize raw text or a file with BART.")
    parser.add_argument("--file", "-f", type=str, help="Path to input file (.txt/.md/.rtf/.docx/.pdf)")
    parser.add_argument("--device", type=str, default="auto", help="auto|cpu|cuda")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    s = TextSummarizer(device=args.device, seed=args.seed)

    if args.file:
        out = s.summarize_file(args.file)
    else:
        # read from stdin
        buf = sys.stdin.read()
        out = s.summarize_text(buf)

    print("TL;DR:\n", out["tldr"])
    print("\nSummary:\n", out["summary"])

if __name__ == "__main__":
    _cli()
