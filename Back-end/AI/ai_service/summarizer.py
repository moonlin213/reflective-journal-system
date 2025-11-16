"""
Module to summarize reflective journal entries.
Author: Ishan (z5489595)
"""

from __future__ import annotations

from typing import Optional

from transformers import pipeline


class Summarizer:
    """
    Simple wrapper around a HuggingFace summarization pipeline.

    - Uses a small, robust distilBART CNN model from Hugging Face
    - Returns ONE paragraph as a string
    - Allows a soft max_words limit (trimmed after generation)
    """

    def __init__(self) -> None:
        # Known-good summarization model (smaller than full BART)
        self.model_name = "sshleifer/distilbart-cnn-12-6"
        print("[Summarizer] Initialising with model:", self.model_name, flush=True)

        self._pipeline = pipeline(
            "summarization",
            model=self.model_name,
            tokenizer=self.model_name,
            device=-1,  # CPU
        )

        print("[Summarizer] Pipeline created successfully", flush=True)

    def summarize(self, text: str, max_words: int = 150) -> str:
        """
        Summarise a long string into a single paragraph of ~max_words.

        - Caps input length lightly to avoid overloading the model
        - Uses safe max/min token lengths
        - If anything goes wrong, falls back to truncating the original text
        """
        max_words = min(max_words, len(text.split()))
        if not text or not text.strip():
            return ""

        text = text.strip()

        # Lightly cap input length in words
        words = text.split()
        max_input_words = 900
        if len(words) > max_input_words:
            text = " ".join(words[:max_input_words])

        # Rough token settings (this model supports ~1024 tokens)
        tokens_per_word = 1.6
        max_len = int(max_words * tokens_per_word)
        min_len = int(max_words * 0.4 * tokens_per_word)

        if max_len > 256:
            max_len = 256
        if min_len < 20:
            min_len = 20
        if max_len <= min_len:
            max_len = min_len + 5

        try:
            out = self._pipeline(
                text,
                max_length=max_len,
                min_length=min_len,
                truncation=True,
                do_sample=False,
                no_repeat_ngram_size=3,
            )
            summary = out[0]["summary_text"].strip()
            print(
                "[Summarizer] Model output words:",
                len(summary.split()),
                flush=True,
            )
        except Exception as e:
            print("[Summarizer] ERROR during model call:", repr(e), flush=True)
            # Fallback: crude truncation of original text
            summary = " ".join(words[:max_words])
            return summary

        # Hard-cap the summary by words (don’t mid-token truncate)
        sum_words = summary.split()
        if len(sum_words) > max_words:
            summary = " ".join(sum_words[:max_words])

        return summary
