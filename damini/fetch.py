"""Download a video with yt-dlp, ONLY when you have the right to use it.

Use it for your own uploads, footage you licensed, or clips whose owner allows
reuse (for example a Creative Commons licence). Reposting other creators'
videos without permission breaks copyright law and Instagram's rules, and can
get Damini's account taken down.

Example:
    python -m damini.fetch "https://www.youtube.com/watch?v=..." --i-have-the-rights
    python -m damini.fetch "<url>" --i-have-the-rights --audio-only
"""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("url")
    parser.add_argument("--i-have-the-rights", action="store_true",
                        help="Confirm this is your own footage, licensed, or the owner allows reuse")
    parser.add_argument("--audio-only", action="store_true", help="Save just the audio as .m4a")
    parser.add_argument("--out", default=str(ROOT / "outputs" / "footage"))
    args = parser.parse_args()

    if not args.i_have_the_rights:
        raise SystemExit(
            "Stopped: only download footage you have the right to use (your own, licensed, or "
            "the owner allows it). If that's true, run again with --i-have-the-rights."
        )

    from yt_dlp import YoutubeDL  # imported here so --help works without it installed

    Path(args.out).mkdir(parents=True, exist_ok=True)
    opts = {
        "outtmpl": str(Path(args.out) / "%(title).80s [%(id)s].%(ext)s"),
        "restrictfilenames": True,
        "noplaylist": True,
    }
    if args.audio_only:
        opts["format"] = "bestaudio[ext=m4a]/bestaudio"
    else:
        # MP4 with H.264 plays everywhere, including HyperFrames and Instagram.
        opts["format"] = "bv*[vcodec^=avc1][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"
        opts["merge_output_format"] = "mp4"
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(args.url, download=True)
        print(f"Saved {ydl.prepare_filename(info)}")


if __name__ == "__main__":
    main()
