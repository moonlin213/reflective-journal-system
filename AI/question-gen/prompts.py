#!/usr/bin/env python3
"""
generate_reflection_prompts.py

Standalone module to generate 2-4 deep reflection questions for a student journal entry.
Primary model: google/flan-t5-large (transformers pipeline).
Fallback logic: template-filled prompts if model or packages are unavailable.

Usage:
    python generate_reflection_prompts.py --text-file path/to/reflection.txt
    python generate_reflection_prompts.py --text "My reflection text..."
"""

import argparse
import json
import math
import random
import re
from typing import List, Dict, Tuple

# Try optional imports
HAS_TRANSFORMERS = True
HAS_SPACY = True
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
except Exception as e:
    HAS_TRANSFORMERS = False

try:
    import spacy
except Exception as e:
    HAS_SPACY = False


# -------------------------
# Configuration / Templates
# -------------------------
TEMPLATE_BANK = {
    "communication": [
        "How did you check the patient's understanding when explaining {topic}, and what could you improve next time?",
        "What language or examples did you use to explain {topic}? Reflect on how effective they were.",
        "What barriers to clear communication did you notice, and how might you overcome them?"
    ],
    "clinical_reasoning": [
        "What evidence from the consultation led you to choose the management approach for {topic}?",
        "Were there alternative explanations or diagnoses you considered for this case? Why did you accept or reject them?",
        "Which clinical tests influenced your decisions the most, and would you change the testing order next time?"
    ],
    "learning_strategy": [
        "Identify one specific skill you developed in this experience and describe how you will practise it further.",
        "What would you do differently in pre-consultation preparation to improve the outcome next time?",
        "Which resources or readings could have better prepared you for this case, and how will you use them?"
    ],
    "ethics_and_professionalism": [
        "Were there any ethical or professional considerations in this consultation? How did you manage them?",
        "Reflect on confidentiality, informed consent, or cultural sensitivity in this case — what did you learn?"
    ],
    "emotional_reflection": [
        "How did you feel during the consultation? How did those emotions impact your decision-making?",
        "What surprised you about your response to this patient, and what does that tell you about your growth areas?"
    ]
}

DEFAULT_NUM_QUESTIONS = 3
MAX_QUESTIONS = 4


# -------------------------
# Utilities
# -------------------------
def clean_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r'\s+', ' ', text)
    return text


def summarize_short(text: str, max_sentences: int = 2) -> str:
    """
    Lightweight summarizer: returns first N sentences (suitable for short student reflections).
    This is intentionally simple to avoid heavy deps for summarization.
    """
    # split on sentence-like punctuation
    sentences = re.split(r'(?<=[.!?])\s+', text)
    if len(sentences) <= max_sentences:
        return clean_text(text)
    else:
        return ' '.join([clean_text(s) for s in sentences[:max_sentences]])


# -------------------------
# Keyword extraction
# -------------------------
def extract_keywords_spacy(text: str, top_n: int = 5) -> List[str]:
    """
    Extract simple keywords using spaCy noun chunks and nouns frequency.
    Returns a list of unique keywords in order of frequency.
    """
    if not HAS_SPACY:
        raise RuntimeError("spaCy not installed")

    nlp = spacy.load("en_core_web_sm", disable=["parser", "tagger", "ner"])
    doc = nlp(text.lower())
    # collect nouns and noun chunks
    candidates = []
    for chunk in doc.noun_chunks:
        token_text = chunk.root.lemma_.strip()
        if len(token_text) > 1:
            candidates.append(token_text)
    # also include nouns
    for token in doc:
        if token.pos_ in {"NOUN", "PROPN"} and not token.is_stop and len(token.lemma_) > 1:
            candidates.append(token.lemma_)
    # frequency
    freq = {}
    for c in candidates:
        freq[c] = freq.get(c, 0) + 1
    sorted_items = sorted(freq.items(), key=lambda x: (-x[1], -len(x[0])))
    keywords = [it[0] for it in sorted_items[:top_n]]
    # clean and unique
    seen = set()
    out = []
    for k in keywords:
        kk = re.sub(r'[^a-z0-9 ]+', '', k).strip()
        if kk and kk not in seen:
            out.append(kk)
            seen.add(kk)
    return out


def extract_keywords_fallback(text: str, top_n: int = 5) -> List[str]:
    """
    Simple fallback keyword extractor: most common non-stop words (very small heuristic).
    """
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text).lower()
    words = text.split()
    stop_words = {
        "the", "and", "a", "an", "to", "in", "of", "for", "on", "is", "was",
        "with", "that", "this", "it", "as", "are", "be", "by", "from", "at",
        "i", "we", "my", "patient", "they", "he", "she"
    }
    freq = {}
    for w in words:
        if w in stop_words or len(w) < 3:
            continue
        freq[w] = freq.get(w, 0) + 1
    sorted_items = sorted(freq.items(), key=lambda x: (-x[1], -len(x[0])))
    return [it[0] for it in sorted_items[:top_n]]


def extract_keywords(text: str, top_n: int = 5) -> List[str]:
    if HAS_SPACY:
        try:
            kws = extract_keywords_spacy(text, top_n=top_n)
            if kws:
                return kws
        except Exception:
            pass
    return extract_keywords_fallback(text, top_n=top_n)


# -------------------------
# Prompt selection/filling
# -------------------------
def choose_templates(num_questions: int = DEFAULT_NUM_QUESTIONS) -> List[Tuple[str, str]]:
    """
    Randomly choose templates from different categories to ensure variety.
    Returns list of tuples (category, template_str).
    """
    categories = list(TEMPLATE_BANK.keys())
    chosen = []
    # try to pick diverse categories
    random.shuffle(categories)
    for cat in categories:
        if len(chosen) >= num_questions:
            break
        templates = TEMPLATE_BANK[cat]
        tmpl = random.choice(templates)
        chosen.append((cat, tmpl))
    # if not enough, repeat random picks
    while len(chosen) < num_questions:
        cat = random.choice(categories)
        tmpl = random.choice(TEMPLATE_BANK[cat])
        chosen.append((cat, tmpl))
    return chosen


def fill_template(template: str, keywords: List[str]) -> str:
    """
    Replace {topic} or other placeholders with top keyword(s).
    """
    if "{topic}" in template:
        topic = keywords[0] if keywords else "the case"
        return template.replace("{topic}", topic)
    return template


# -------------------------
# Flan model wrapper
# -------------------------
def init_flan_pipeline():
    if not HAS_TRANSFORMERS:
        raise RuntimeError("transformers not installed")
    # model identifier
    model_name = "google/flan-t5-large"
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        # create pipeline
        gen = pipeline("text2text-generation", model=model, tokenizer=tokenizer, max_length=128)
        return gen
    except Exception as e:
        raise RuntimeError(f"Failed to load model '{model_name}': {e}")


def model_rewrite_prompts(gen_pipeline, summary: str, prompts: List[Tuple[str, str]], keywords: List[str]) -> List[Dict]:
    """
    For each (category, template) produce a tailored question using the model.
    """
    results = []
    for cat, tmpl in prompts:
        base = fill_template(tmpl, keywords)
        instruction = (
            "Turn the following instruction into a concise, open-ended reflection question "
            "tailored to the student's reflection. "
            "Keep it short (<= 25 words), make it non-leading, and seek critical thinking.\n\n"
            f"Student summary: {summary}\n"
            f"Draft: {base}\n\nQuestion:"
        )
        try:
            out = gen_pipeline(instruction, max_length=64, truncation=True)
            # pipeline returns list
            text = out[0]["generated_text"] if isinstance(out, list) else str(out)
            text = text.strip().replace("\n", " ")
            # ensure text ends with '?'
            if not text.endswith("?"):
                text = text.rstrip(".") + "?"
            results.append({"category": cat, "question": text, "source": "flan-t5-large"})
        except Exception:
            # fallback to template text
            results.append({"category": cat, "question": base, "source": "template-fallback"})
    return results


# -------------------------
# High-level generate function
# -------------------------
def generate_prompts(
    text: str,
    n_questions: int = DEFAULT_NUM_QUESTIONS,
    use_model: bool = True
) -> Dict:
    text = clean_text(text)
    summary = summarize_short(text, max_sentences=2)
    keywords = extract_keywords(text, top_n=5)
    chosen = choose_templates(num_questions=n_questions)
    # fill templates (quick)
    filled = [(cat, fill_template(tmpl, keywords)) for (cat, tmpl) in chosen]

    questions_out = []
    # try to use model
    if use_model and HAS_TRANSFORMERS:
        try:
            gen = init_flan_pipeline()
            questions_out = model_rewrite_prompts(gen, summary, filled, keywords)
        except Exception:
            # model failed: fallback
            questions_out = [{"category": cat, "question": q, "source": "template-fallback"} for (cat, q) in filled]
    else:
        questions_out = [{"category": cat, "question": q, "source": "template"} for (cat, q) in filled]

    return {
        "journal_summary": summary,
        "keywords": keywords,
        "questions": questions_out
    }


# -------------------------
# CLI / Example
# -------------------------
EXAMPLE_REFLECTION = """
Today I saw a 24-year-old patient with progressive myopia. They were unsure about contact lens options, especially about multifocal lenses.
I explained the risks and fitting process, but I noticed the patient looked confused when I described the lens handling routine. I performed slit-lamp and keratometry. I think I could have structured my explanation more simply, and I need to practise demonstrating lens insertion. The supervisor suggested clearer analogies and to ask the patient to repeat instructions back.
"""

def main():
    parser = argparse.ArgumentParser(description="Generate reflection prompts from student text.")
    parser.add_argument("--text-file", type=str, help="Path to text file with reflection.")
    parser.add_argument("--text", type=str, help="Reflection text directly.")
    parser.add_argument("--n", type=int, default=DEFAULT_NUM_QUESTIONS, help="Number of questions (2-4).")
    parser.add_argument("--no-model", action="store_true", help="Disable Flan model use; use templates only.")
    args = parser.parse_args()

    if args.text_file:
        with open(args.text_file, "r", encoding="utf8") as f:
            text = f.read()
    elif args.text:
        text = args.text
    else:
        print("No text provided. Using built-in example reflection.\n")
        text = EXAMPLE_REFLECTION

    n = max(2, min(MAX_QUESTIONS, args.n))
    try:
        res = generate_prompts(text, n_questions=n, use_model=not args.no_model)
    except Exception as e:
        print("Generation failed:", e)
        print("Falling back to template-only generation.")
        res = generate_prompts(text, n_questions=n, use_model=False)

    # pretty print JSON
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
