"""Start a HyperFrames Reel project from a video clip, with Whisper captions.

It (1) transcribes the clip with Whisper, (2) creates a vertical 1080x1920
HyperFrames project in reels/<name>/ around the clip, and (3) loads the captions.
Then you (or Claude, with the HyperFrames skills) edit it and render an MP4.

Example:
    python -m damini.reel outputs/20261210-120000-clip.mp4 --name chai-rooftop
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

from .transcribe import transcribe

ROOT = Path(__file__).resolve().parent.parent


def _npx(*args: str, cwd: Path | None = None) -> None:
    npx = shutil.which("npx")
    if not npx:
        raise SystemExit("npx not found. Install Node.js 22.19 or newer (see video/README.md).")
    cmd = [npx, "--yes", "hyperframes", *args]
    print("$ " + " ".join(cmd[1:]))
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("clip", help="The video clip to build the Reel around")
    parser.add_argument("--name", required=True, help="Project folder name, like chai-rooftop")
    parser.add_argument("--model", default="small", help="Whisper model (see damini/transcribe.py)")
    parser.add_argument("--language", help="Language code like en or hi")
    parser.add_argument("--no-captions", action="store_true", help="Skip transcription (silent clips)")
    args = parser.parse_args()

    clip = Path(args.clip).resolve()
    if not clip.exists():
        raise SystemExit(f"Clip not found: {clip}")
    project = ROOT / "reels" / args.name
    if project.exists():
        raise SystemExit(f"{project} already exists. Pick another --name.")
    project.parent.mkdir(exist_ok=True)

    _npx("init", str(project), "--video", str(clip), "--resolution", "portrait",
         "--non-interactive", "--skip-transcribe", "--skip-skills")

    if not args.no_captions:
        words = transcribe(clip, args.model, args.language, out_dir=project)
        _npx("transcribe", str(words), "--dir", str(project))  # -> transcript.json

    print(f"\nProject ready in {project}\n"
          f"  Preview:  cd {project.relative_to(ROOT)} && npx hyperframes preview\n"
          f"  Render:   cd {project.relative_to(ROOT)} && npx hyperframes render\n"
          "Or ask Claude: \"Using /hyperframes, add a hook title and word-by-word captions from transcript.json\".")


if __name__ == "__main__":
    sys.exit(main())
