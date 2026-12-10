"""Send a ComfyUI workflow to a RunPod Serverless endpoint and save the results.

Works with RunPod's official ComfyUI worker (runpod/worker-comfyui), which takes
{"input": {"workflow": {...}}} and returns the finished images or videos.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import time
import uuid
from pathlib import Path

import requests

API_BASE = "https://api.runpod.ai/v2"
PROMPT_PLACEHOLDER = "{{PROMPT}}"
NEGATIVE_PLACEHOLDER = "{{NEGATIVE_PROMPT}}"
SEED_PLACEHOLDER = "{{SEED}}"


def _headers() -> dict:
    key = os.environ.get("RUNPOD_API_KEY")
    if not key:
        raise SystemExit("RUNPOD_API_KEY is not set. Copy .env.example to .env and fill it in.")
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


def load_workflow(path: str | Path, prompt: str, negative: str = "", seed: int | None = None) -> dict:
    """Load a ComfyUI workflow (exported in API format) and fill in the placeholders."""
    text = Path(path).read_text(encoding="utf-8")
    text = text.replace(PROMPT_PLACEHOLDER, json.dumps(prompt)[1:-1])
    text = text.replace(NEGATIVE_PLACEHOLDER, json.dumps(negative)[1:-1])
    workflow = json.loads(text)
    if seed is not None:
        for node in workflow.values():
            inputs = node.get("inputs", {})
            for key in ("seed", "noise_seed"):
                if inputs.get(key) == SEED_PLACEHOLDER:
                    inputs[key] = seed
    return workflow


def image_input(path: str | Path, name: str | None = None) -> dict:
    """Package a local image so the workflow's LoadImage node can use it under `name`."""
    path = Path(path)
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    data = base64.b64encode(path.read_bytes()).decode()
    return {"name": name or path.name, "image": f"data:{mime};base64,{data}"}


def run_job(endpoint_id: str, workflow: dict, timeout_s: int = 900, poll_s: int = 5,
            images: list[dict] | None = None) -> dict:
    """Submit a job and wait until it finishes. Returns the job's output.

    `images` are input pictures for LoadImage nodes (see image_input)."""
    resp = requests.post(
        f"{API_BASE}/{endpoint_id}/run",
        headers=_headers(),
        json={"input": {"workflow": workflow, **({"images": images} if images else {})}},
        timeout=60,
    )
    resp.raise_for_status()
    job_id = resp.json()["id"]
    print(f"Submitted job {job_id}, waiting for RunPod...")

    deadline = time.time() + timeout_s
    while time.time() < deadline:
        status = requests.get(f"{API_BASE}/{endpoint_id}/status/{job_id}", headers=_headers(), timeout=60)
        status.raise_for_status()
        body = status.json()
        state = body.get("status")
        if state == "COMPLETED":
            return body.get("output", {})
        if state in ("FAILED", "CANCELLED", "TIMED_OUT"):
            raise RuntimeError(f"RunPod job {job_id} ended with {state}: {body.get('error')}")
        time.sleep(poll_s)
    raise TimeoutError(f"RunPod job {job_id} did not finish within {timeout_s}s")


def save_outputs(output: dict, out_dir: str | Path) -> list[Path]:
    """Save every image/video the worker returned. Returns the saved file paths."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    # A short random tag keeps files apart when several jobs finish in the same second.
    stamp = f"{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    items = output.get("images", []) + output.get("videos", []) + output.get("gifs", [])
    for i, item in enumerate(items):
        name = item.get("filename") or f"output-{i}.png"
        dest = out_dir / f"{stamp}-{name}"
        if item.get("type") == "s3_url":
            data = requests.get(item["data"], timeout=300).content
        else:
            data = base64.b64decode(item["data"])
        dest.write_bytes(data)
        saved.append(dest)
    return saved
