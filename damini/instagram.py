"""Publish an image or a Reel to Instagram through Meta's Graph API.

Instagram only accepts media from a public URL, so upload the file somewhere
public first (for example the RunPod worker's S3 bucket, Cloudinary, or any
file host), then pass that URL here.

Examples:
    python -m damini.instagram image https://example.com/photo.jpg --caption "Hello!"
    python -m damini.instagram reel https://example.com/clip.mp4 --caption "New reel"
    python -m damini.instagram image https://example.com/photo.jpg --caption "Hi" --dry-run
"""
from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent


def _config() -> tuple[str, str, str]:
    token = os.environ.get("INSTAGRAM_ACCESS_TOKEN")
    user_id = os.environ.get("INSTAGRAM_USER_ID")
    if not token or not user_id:
        raise SystemExit("INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_USER_ID must be set in .env.")
    host = os.environ.get("INSTAGRAM_GRAPH_HOST", "graph.facebook.com")
    version = os.environ.get("INSTAGRAM_API_VERSION", "v21.0")
    return f"https://{host}/{version}", user_id, token


def _wait_until_ready(base: str, container_id: str, token: str, timeout_s: int = 600) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        r = requests.get(f"{base}/{container_id}", params={"fields": "status_code", "access_token": token}, timeout=60)
        r.raise_for_status()
        code = r.json().get("status_code")
        if code in (None, "FINISHED"):
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram could not process the media: {r.json()}")
        time.sleep(5)
    raise TimeoutError("Instagram took too long to process the media")


def publish(kind: str, media_url: str, caption: str = "") -> str:
    """Create a media container and publish it. Returns the new post's ID."""
    base, user_id, token = _config()
    params = {"caption": caption, "access_token": token}
    if kind == "image":
        params["image_url"] = media_url
    else:
        params["media_type"] = "REELS"
        params["video_url"] = media_url

    r = requests.post(f"{base}/{user_id}/media", data=params, timeout=120)
    r.raise_for_status()
    container_id = r.json()["id"]
    _wait_until_ready(base, container_id, token)

    r = requests.post(
        f"{base}/{user_id}/media_publish",
        data={"creation_id": container_id, "access_token": token},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["id"]


def main() -> None:
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=["image", "reel"])
    parser.add_argument("media_url", help="Public https URL of the image or video")
    parser.add_argument("--caption", default="")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be posted without posting")
    args = parser.parse_args()

    if args.dry_run:
        print(f"[dry run] Would post a {args.kind} from {args.media_url}\nCaption:\n{args.caption}")
        return
    post_id = publish(args.kind, args.media_url, args.caption)
    print(f"Published! Instagram media ID: {post_id}")


if __name__ == "__main__":
    main()
