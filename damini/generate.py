"""Generate an image or a video on RunPod.

Examples:
    python -m damini.generate image "Damini sipping chai on a Mumbai rooftop at sunset"
    python -m damini.generate video "Damini walking through a flower market, slow motion"
"""
from __future__ import annotations

import argparse
import os
import random
from pathlib import Path

from dotenv import load_dotenv

from .runpod_client import load_workflow, run_job, save_outputs

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {
    "image": ("RUNPOD_IMAGE_ENDPOINT_ID", ROOT / "workflows" / "image.json"),
    "video": ("RUNPOD_VIDEO_ENDPOINT_ID", ROOT / "workflows" / "video.json"),
}


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=DEFAULTS.keys(), help="image or video")
    parser.add_argument("prompt", help="What the scene should show")
    parser.add_argument("--negative", default="", help="Things to avoid in the result")
    parser.add_argument("--workflow", help="Use a different ComfyUI workflow file")
    parser.add_argument("--seed", type=int, help="Fix the seed to repeat a result")
    parser.add_argument("--out", default=str(ROOT / "outputs"), help="Where to save the files")
    args = parser.parse_args()

    env_name, default_workflow = DEFAULTS[args.kind]
    endpoint_id = os.environ.get(env_name)
    if not endpoint_id:
        raise SystemExit(f"{env_name} is not set. Add your RunPod endpoint ID to .env.")

    workflow_path = Path(args.workflow) if args.workflow else default_workflow
    if not workflow_path.exists():
        raise SystemExit(f"Workflow not found: {workflow_path}. See workflows/README.md.")

    seed = args.seed if args.seed is not None else random.randint(0, 2**32 - 1)
    workflow = load_workflow(workflow_path, args.prompt, args.negative, seed)
    output = run_job(endpoint_id, workflow)
    for path in save_outputs(output, args.out):
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
