from __future__ import annotations

from typing import List, Dict, Any, Optional
from io import BytesIO
import tempfile

from faster_whisper import WhisperModel


class Transcriber:
    """
    Wrapper around a faster-whisper model for speech-to-text.
    Designed to handle 1–2 minute recordings.
    """

    def __init__(
        self,
        model_size: str = "small",
        compute_type: str = "int8",
        default_language: Optional[str] = None,
        default_beam_size: int = 5,
        use_vad: bool = True,
    ) -> None:
        self.model_name = model_size
        self.compute_type = compute_type
        self.default_language = default_language
        self.default_beam_size = default_beam_size
        self.use_vad = use_vad

        print(
            f"[Transcriber] Initialising WhisperModel: size={self.model_name}, "
            f"compute_type={self.compute_type}, device=cpu",
            flush=True,
        )

        # Single model instance reused for all requests
        self._model = WhisperModel(
            self.model_name,
            device="cpu",
            compute_type=self.compute_type,
        )

        print("[Transcriber] Model loaded successfully", flush=True)

    def transcribe_bytes(
        self,
        audio_bytes: bytes,
        language: Optional[str] = None,
        beam_size: Optional[int] = None,
        vad_filter: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Transcribe an in-memory audio file (bytes).

        Returns a dict with:
        - text: full transcript as a single line
        - segments: list of {start, end, text}
        - language, language_probability, duration
        """
        if not audio_bytes:
            raise ValueError("Empty audio_bytes")

        lang = language or self.default_language
        bs = beam_size or self.default_beam_size
        use_vad = self.use_vad if vad_filter is None else vad_filter

        # Write bytes to a temporary file because faster-whisper expects a path
        with tempfile.NamedTemporaryFile(suffix=".tmp", delete=True) as tmp:
            tmp.write(audio_bytes)
            tmp.flush()

            print(
                f"[Transcriber] Starting transcription: "
                f"lang={lang or 'auto'}, beam_size={bs}, vad={use_vad}",
                flush=True,
            )

            segments_iter, info = self._model.transcribe(
                tmp.name,
                language=lang,
                beam_size=bs,
                vad_filter=use_vad,
            )

            segments = list(segments_iter)

        segments_out: List[Dict[str, Any]] = []
        for s in segments:
            segments_out.append(
                {
                    "start": float(s.start) if s.start is not None else 0.0,
                    "end": float(s.end) if s.end is not None else 0.0,
                    "text": (s.text or "").strip(),
                }
            )

        transcript_text = " ".join(seg["text"] for seg in segments_out).strip()
        
        # Normalise newlines to a single line
        transcript_text = " ".join(transcript_text.split())

        result: Dict[str, Any] = {
            "text": transcript_text,
            "segments": segments_out,
            "language": getattr(info, "language", None),
            "language_probability": float(getattr(info, "language_probability", 0.0)),
            "duration": float(getattr(info, "duration", 0.0)),
        }

        print(
            f"[Transcriber] Done: duration={result['duration']:.1f}s, "
            f"segments={len(segments_out)}, lang={result['language']}",
            flush=True,
        )

        return result
