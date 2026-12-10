"""Make Damini copy the moves of a reference video (Wan 2.2 Animate on RunPod).

The reference video is cut into 77-frame pieces (about 5 seconds at 16 fps). Each piece
continues from the last frames of the one before, so the motion flows, and at the end
the pieces are joined and the reference video's sound is added back.

Only use reference videos you own or have permission to use.

Example:
    python -m damini.animate dance.mp4 outputs/damini_start.png --out outputs/damini_dance.mp4
"""
from __future__ import annotations

import argparse
import os
import random
import subprocess
import tempfile
from pathlib import Path

from dotenv import load_dotenv

from .runpod_client import image_input, load_workflow, run_job, save_outputs

ROOT = Path(__file__).resolve().parent.parent
FPS = 16
PIECE = 77      # frames per piece (must be 4n+1)
OVERLAP = 5     # frames carried over from the previous piece


def _ff(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def _frames(path: Path) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                          "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return int(out.strip())


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", help="Reference video with the moves to copy")
    parser.add_argument("photo", help="Photo of Damini (best: made from a frame of the video)")
    parser.add_argument("--prompt", default="a young Indian woman dancing, realistic smartphone video, "
                        "natural skin texture, natural lighting, natural motion")
    parser.add_argument("--seconds", type=float, help="Only use the first N seconds")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--out", default=str(ROOT / "outputs" / "damini_animate.mp4"))
    args = parser.parse_args()

    endpoint_id = os.environ.get("RUNPOD_VIDEO_ENDPOINT_ID")
    if not endpoint_id:
        raise SystemExit("RUNPOD_VIDEO_ENDPOINT_ID is not set in .env.")
    seed = args.seed if args.seed is not None else random.randint(0, 2**32 - 1)
    tmp = Path(tempfile.mkdtemp(prefix="damini_animate_"))

    ref = tmp / "ref16.mp4"
    trim = ["-t", str(args.seconds)] if args.seconds else []
    _ff("-i", args.video, *trim, "-vf", f"fps={FPS},scale=720:-2", "-an", "-c:v", "libx264", "-crf", "20", str(ref))
    total = _frames(ref)
    photo = image_input(args.photo, "start" + Path(args.photo).suffix.lower())

    pieces: list[Path] = []
    start = 0
    n = 0
    while start < total:
        n += 1
        first = start if n == 1 else start - OVERLAP
        seg = tmp / f"seg{n}.mp4"
        # Cut this piece; pad the end by holding the last frame so every piece has PIECE frames.
        _ff("-i", str(ref), "-vf", f"select='gte(n\\,{first})',setpts=N/{FPS}/TB,tpad=stop_mode=clone:stop=-1",
            "-frames:v", str(PIECE), "-r", str(FPS), "-c:v", "libx264", "-crf", "20", str(seg))
        workflow = load_workflow(ROOT / "workflows" / "animate.json", args.prompt, seed=seed)
        images = [image_input(seg, "dance.mp4"), photo]
        for node in workflow.values():
            if node.get("class_type") == "LoadImage":
                node["inputs"]["image"] = photo["name"]
        if n > 1:
            prev = pieces[-1]
            images.append(image_input(prev, "prev.mp4"))
            workflow["30"]["inputs"]["skip_first_frames"] = _frames(prev) - OVERLAP
            workflow["20"]["inputs"]["continue_motion"] = ["30", 0]
        else:
            del workflow["30"]
        print(f"Piece {n}: frames {first} to {first + PIECE - 1} of {total}")
        out = save_outputs(run_job(endpoint_id, workflow, timeout_s=3600, images=images), tmp / f"out{n}")
        pieces.append(out[0])
        start = (start + PIECE) if n == 1 else (start + PIECE - OVERLAP)

    listing = tmp / "list.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in pieces))
    joined = tmp / "joined.mp4"
    _ff("-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    # Cut to the reference length and add its sound back.
    _ff("-i", str(joined), *trim, "-i", args.video, "-map", "0:v", "-map", "1:a?", "-t", f"{total / FPS:.3f}",
        "-c:v", "libx264", "-crf", "18", "-c:a", "aac", str(args.out))
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
