"""Turn speech in a video or audio file into text and captions with Whisper.

Writes three files next to the input (or in --out):
  <name>.txt   plain transcript
  <name>.srt   captions with timings (HyperFrames and most editors can import it)
  <name>.json  full Whisper output
  <name>.words.json  word timings in the OpenAI format HyperFrames imports

Runs on an NVIDIA GPU automatically when there is one (for example a RunPod Pod),
otherwise on the CPU, which is slower but fine for short Reels.

Example:
    python -m damini.transcribe outputs/footage/clip.mp4
    python -m damini.transcribe clip.mp4 --model medium --language hi
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def _ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def to_srt(segments: list[dict]) -> str:
    blocks = []
    for i, seg in enumerate(segments, 1):
        blocks.append(f"{i}\n{_ts(seg['start'])} --> {_ts(seg['end'])}\n{seg['text'].strip()}\n")
    return "\n".join(blocks)


def transcribe(path: Path, model_name: str = "small", language: str | None = None, out_dir: Path | None = None) -> Path:
    import torch
    import whisper

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading Whisper '{model_name}' on {device}...")
    model = whisper.load_model(model_name, device=device)
    result = model.transcribe(str(path), language=language, word_timestamps=True, fp16=(device == "cuda"))

    out_dir = out_dir or path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_dir / path.stem
    stem.with_suffix(".txt").write_text(result["text"].strip() + "\n", encoding="utf-8")
    srt = stem.with_suffix(".srt")
    srt.write_text(to_srt(result["segments"]), encoding="utf-8")
    stem.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    words = [
        {"word": w["word"].strip(), "start": w["start"], "end": w["end"]}
        for seg in result["segments"] for w in seg.get("words", [])
    ]
    words_file = out_dir / f"{path.stem}.words.json"
    words_file.write_text(json.dumps({"text": result["text"].strip(), "words": words}, ensure_ascii=False),
                          encoding="utf-8")
    print(f"Saved {stem}.txt, .srt, .json and .words.json")
    return words_file


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", help="Video or audio file")
    parser.add_argument("--model", default="small",
                        help="tiny, base, small, medium, large-v3 or turbo (bigger = slower but more accurate)")
    parser.add_argument("--language", help="Language code like en or hi. Leave out to auto-detect.")
    parser.add_argument("--out", help="Folder for the results (default: next to the input)")
    args = parser.parse_args()
    transcribe(Path(args.file), args.model, args.language, Path(args.out) if args.out else None)


if __name__ == "__main__":
    main()
