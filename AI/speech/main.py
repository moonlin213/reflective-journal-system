
#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path
from faster_whisper import WhisperModel

def format_timestamp(seconds: float) -> str:
    # Format seconds as SRT timestamp (HH:MM:SS,mmm)
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000.0))
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

def main():
    parser = argparse.ArgumentParser(description="Transcribe audio using faster-whisper (CPU).")
    parser.add_argument("audio", type=str, help="Path to audio/video file (e.g., sample.mp3)")
    parser.add_argument("--model", type=str, default="small", help="Whisper model size/name (tiny, base, small, medium, large-v3)")
    parser.add_argument("--language", type=str, default=None, help="Force language code (e.g., en). Leave unset to auto-detect.")
    parser.add_argument("--beam_size", type=int, default=5, help="Beam size for decoding.")
    parser.add_argument("--compute_type", type=str, default="int8", help="CTranslate2 compute type for CPU (int8, int8_float16, int16, float32).")
    parser.add_argument("--vad", action="store_true", help="Enable VAD filter (removes long silences).")
    args = parser.parse_args()

    audio_path = Path(args.audio)
    if not audio_path.exists():
        print(f"Error: file not found: {audio_path}", file=sys.stderr)
        sys.exit(1)

    # Initialize model (CPU). compute_type='int8' is fast and good for general use.
    model = WhisperModel(args.model, device="cpu", compute_type=args.compute_type)

    segments_iter, info = model.transcribe(
        str(audio_path),
        language=args.language,
        beam_size=args.beam_size,
        vad_filter=args.vad
    )

    # Collect segments
    segments = list(segments_iter)

    # Write plain transcript
    transcript_text = " ".join(s.text.strip() for s in segments).strip()
    (audio_path.parent / "transcript.txt").write_text(transcript_text, encoding="utf-8")

    # Write SRT
    srt_lines = []
    for idx, s in enumerate(segments, start=1):
        start = format_timestamp(s.start or 0.0)
        end = format_timestamp(s.end or 0.0)
        text = (s.text or "").strip()
        srt_lines.append(f"{idx}\n{start} --> {end}\n{text}\n")

    (audio_path.parent / "segments.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    # Print summary + transcript to stdout
    print(f"[Model] {args.model} | language={info.language} | duration={info.duration:.1f}s | segments={len(segments)}")
    print("\n=== TRANSCRIPT ===\n")
    print(transcript_text)

if __name__ == "__main__":
    main()
