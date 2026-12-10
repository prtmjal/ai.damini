"""Make a set of training photos of Damini for her face LoRA.

It sends every line of lora/dataset_prompts.txt, combined with her look from
lora/look.txt, to your RunPod image endpoint, and saves each photo with a
matching caption file in lora/dataset/. Afterwards, delete the photos where she
does not look like herself and keep the best 20 to 30.

Example:
    python -m damini.make_dataset --per-prompt 3
"""
from __future__ import annotations

import argparse
import os
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv

from .runpod_client import load_workflow, run_job, save_outputs

ROOT = Path(__file__).resolve().parent.parent
LORA = ROOT / "lora"


def _lines(path: Path) -> list[str]:
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--per-prompt", type=int, default=3, help="Photos to make for each line")
    parser.add_argument("--trigger", default="damini_v1", help="Trigger word written into the captions")
    parser.add_argument("--workflow", default=str(ROOT / "workflows" / "dataset.json"),
                        help="Workflow to use (falls back to workflows/image.json)")
    parser.add_argument("--out", default=str(LORA / "dataset"))
    parser.add_argument("--workers", type=int, default=2,
                        help="Photos to make at the same time (match your endpoint's max workers)")
    args = parser.parse_args()

    endpoint_id = os.environ.get("RUNPOD_IMAGE_ENDPOINT_ID")
    if not endpoint_id:
        raise SystemExit("RUNPOD_IMAGE_ENDPOINT_ID is not set in .env.")
    workflow_path = Path(args.workflow)
    if not workflow_path.exists():
        workflow_path = ROOT / "workflows" / "image.json"
    if not workflow_path.exists():
        raise SystemExit("No workflow found. Add workflows/image.json first (see workflows/README.md).")

    look = " ".join(_lines(LORA / "look.txt"))
    variations = _lines(LORA / "dataset_prompts.txt")
    jobs = [v for v in variations for _ in range(args.per_prompt)]
    total = len(jobs)

    def make(numbered: tuple[int, str]) -> None:
        n, variation = numbered
        workflow = load_workflow(workflow_path, f"{look}, {variation}", seed=random.randint(0, 2**32 - 1))
        try:
            paths = save_outputs(run_job(endpoint_id, workflow), args.out)
        except Exception as exc:  # keep going if one photo fails
            print(f"[{n}/{total}] skipped ({variation}): {exc}")
            return
        for path in paths:
            # Caption: trigger word + what changes in this photo (not her face).
            path.with_suffix(".txt").write_text(f"{args.trigger}, {variation}", encoding="utf-8")
            print(f"[{n}/{total}] saved {path.name} ({variation})")

    with ThreadPoolExecutor(max(1, args.workers)) as pool:
        list(pool.map(make, enumerate(jobs, 1)))
    print(f"\nDone. Now open {args.out} and delete any photo that doesn't look like Damini "
          "(also delete its .txt file). Keep the best 20 to 30.")


if __name__ == "__main__":
    main()
