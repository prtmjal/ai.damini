# Damini: AI influencer

Code for running **Damini**, an AI influencer on Instagram:

1. **Generate** photos and videos of Damini on [RunPod](https://www.runpod.io/) (ComfyUI on RunPod Serverless).
2. **Post** them to Instagram with Meta's official Graph API.
3. **Edit** clips into finished Reels with yt-dlp, Whisper and HyperFrames.
4. **Let Claude help** through the Claude skills in `.claude/skills/`: the Instagram agent skill pack writes the content, and `instagram-poster` makes the media and posts it.

## What is in here

| Folder | What it is for |
| --- | --- |
| `config/persona.md` | Who Damini is, how she looks and talks. Fill this in first. |
| `workflows/` | Your ComfyUI workflows for images and videos (see its README). |
| `lora/` | How to train Damini's face LoRA so she looks the same in every post. |
| `damini/make_dataset.py` | Makes the training photos for the LoRA on RunPod. |
| `damini/generate.py` | Sends a workflow to RunPod and saves the result in `outputs/`. |
| `video/README.md` | The video editing stack: yt-dlp, Whisper captions, HyperFrames Reels. |
| `damini/fetch.py`, `transcribe.py`, `reel.py` | Download footage, transcribe it, and start a HyperFrames Reel. |
| `damini/instagram.py` | Publishes a photo or Reel to Instagram. |
| `.claude/skills/instagram-poster/` | The Claude skill that makes Damini's media and posts it. |
| `.claude/skills/ig-*` | The Instagram agent skill pack (13 skills that write Reels, captions, plans and more). See `.claude/skills/README.md`. |
| `config/voice.md` | Damini's Instagram voice, read by the `ig-*` skills. |
| `outputs/` | Generated files. Not saved to git. |

## Setup

1. Install Python 3.10 or newer, then:
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and fill in your keys. `.env` is ignored by git,
   so your keys never get uploaded. **Never put keys anywhere else in this repo:
   this repository is public.**
3. On RunPod, create a **Serverless endpoint** from the official ComfyUI worker
   (`runpod/worker-comfyui`) with the models you want, and copy its endpoint ID into `.env`.
   Guide: <https://docs.runpod.io/tutorials/serverless/comfyui>
4. Export your ComfyUI workflows into `workflows/` (see `workflows/README.md`).
5. Train Damini's face LoRA so she stays the same person in every photo and video.
   Follow the plain step-by-step guide in `lora/README.md`.
6. For video editing (captions, titles, cuts), follow `video/README.md`.
7. For posting, Damini needs an Instagram **Professional** (Creator or Business)
   account and a Meta app with the content publishing permission. Put the access
   token and the Instagram account ID in `.env`.

## Everyday use

```bash
# Make a photo
python -m damini.generate image "damini_v1, sipping chai on a Mumbai rooftop at golden hour"

# Make a video
python -m damini.generate video "damini_v1 walking through a flower market, slow motion"

# Preview a post, then publish it (the file must be at a public URL)
python -m damini.instagram image https://example.com/photo.jpg --caption "Chai o'clock" --dry-run
python -m damini.instagram image https://example.com/photo.jpg --caption "Chai o'clock"
```

Or open this folder in Claude Code and just ask, for example
"make a sunset rooftop post for Damini". Claude picks up the skill automatically.
