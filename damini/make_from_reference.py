"""Make training photos of Damini from one reference photo, with FLUX Kontext.

Kontext keeps the face from the reference photo and changes everything else
(pose, outfit, light, place) following each line of lora/reference_prompts.txt.
Each photo is saved with a caption file in lora/dataset/, ready for LoRA training.

Example:
    python -m damini.make_from_reference config/damini-reference.jpg --per-prompt 1
"""
from __future__ import annotations

import argparse
import os
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv

from .runpod_client import image_input, load_workflow, run_job, save_outputs

ROOT = Path(__file__).resolve().parent.parent
LORA = ROOT / "lora"
# Kontext follows edit instructions best, so each line is phrased as "change X, keep her face".
EDIT = ("Change her outfit, pose, camera framing and background to: {variation}. "
        "Keep her face, facial features and identity exactly the same. "
        "Realistic smartphone photo with natural skin texture.")


def _lines(path: Path) -> list[str]:
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reference", help="Photo of Damini whose face every new photo should keep")
    parser.add_argument("--per-prompt", type=int, default=1, help="Photos to make for each line")
    parser.add_argument("--trigger", default="damini_v1", help="Trigger word written into the captions")
    parser.add_argument("--prompts", default=str(LORA / "reference_prompts.txt"))
    parser.add_argument("--workflow", default=str(ROOT / "workflows" / "kontext.json"))
    parser.add_argument("--out", default=str(LORA / "dataset"))
    parser.add_argument("--workers", type=int, default=2, help="Photos to make at the same time")
    args = parser.parse_args()

    endpoint_id = os.environ.get("RUNPOD_IMAGE_ENDPOINT_ID")
    if not endpoint_id:
        raise SystemExit("RUNPOD_IMAGE_ENDPOINT_ID is not set in .env.")
    ref = image_input(args.reference, "reference" + Path(args.reference).suffix.lower())
    variations = _lines(Path(args.prompts))
    jobs = [v for v in variations for _ in range(args.per_prompt)]
    total = len(jobs)

    def make(numbered: tuple[int, str]) -> None:
        n, variation = numbered
        prompt = EDIT.format(variation=variation)
        workflow = load_workflow(args.workflow, prompt, seed=random.randint(0, 2**32 - 1))
        for node in workflow.values():
            if node.get("class_type") == "LoadImage":
                node["inputs"]["image"] = ref["name"]
        try:
            paths = save_outputs(run_job(endpoint_id, workflow, images=[ref]), args.out)
        except Exception as exc:  # keep going if one photo fails
            print(f"[{n}/{total}] skipped ({variation}): {exc}")
            return
        for path in paths:
            path.with_suffix(".txt").write_text(f"{args.trigger}, {variation}", encoding="utf-8")
            print(f"[{n}/{total}] saved {path.name} ({variation})")

    with ThreadPoolExecutor(max(1, args.workers)) as pool:
        list(pool.map(make, enumerate(jobs, 1)))
    print(f"\nDone. Open {args.out}, delete photos where her face changed (and their .txt files), "
          "and keep the best 30.")


if __name__ == "__main__":
    main()
