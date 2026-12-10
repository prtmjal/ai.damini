# Video editing stack: yt-dlp, Whisper, HyperFrames

Three free tools that turn a raw clip into a finished Reel from code:

| Tool | What it does here | Script |
| --- | --- | --- |
| **yt-dlp** | Downloads a video or its audio from a link (YouTube, etc.). | `python -m damini.fetch` |
| **Whisper** (OpenAI, open source) | Listens to the clip and writes the words with timings, for captions. | `python -m damini.transcribe` |
| **HyperFrames** (by HeyGen, open source) | Builds the video from HTML: titles, captions, motion graphics, cuts. Renders an MP4. | `python -m damini.reel` |

## Only use footage you have the right to use

yt-dlp can download almost anything, but **you may only use footage that is yours,
that you have licensed, or whose owner allows reuse** (for example a Creative
Commons licence). Reposting other people's videos breaks copyright law and
Instagram's rules and can get Damini's account removed. The download script won't
run until you add `--i-have-the-rights` to confirm.

Most of Damini's footage will come from RunPod anyway (`python -m damini.generate video ...`).

## Install (once)

1. **FFmpeg** (all three tools need it):
   - Mac: `brew install ffmpeg`
   - Windows: `winget install Gyan.FFmpeg`
   - Linux / RunPod Pod: `apt-get install -y ffmpeg`
2. **Node.js 22.19 or newer** (for HyperFrames): download from <https://nodejs.org>.
   Check with `node --version`.
3. **yt-dlp and Whisper** (inside the same Python environment as the rest of the repo):
   ```bash
   pip install -r video/requirements.txt
   ```
   Whisper downloads its model the first time you use it (75 MB to 3 GB depending on size).
4. **HyperFrames** needs no install step: the scripts run it with `npx hyperframes`,
   which fetches it the first time. To give Claude the HyperFrames editing skills too:
   ```bash
   npx skills add heygen-com/hyperframes     # pick "Core Skills"
   ```
   Those skills come from HeyGen's repo and are not stored in this one.

HyperFrames sends anonymous usage statistics by default. To turn that off, set
`HYPERFRAMES_NO_TELEMETRY=1` (it's already in `.env.example`).

## Making a Reel, step by step

```bash
# 1. Get a clip: generate one on RunPod...
python -m damini.generate video "damini_v1 laughing at a rooftop cafe, golden hour"
#    ...or download your own footage
python -m damini.fetch "https://www.youtube.com/watch?v=YOUR_VIDEO" --i-have-the-rights

# 2. Build the Reel project (vertical 1080x1920, with Whisper captions)
python -m damini.reel outputs/<your-clip>.mp4 --name rooftop-chai

# 3. Look at it in your browser, then render the MP4
cd reels/rooftop-chai
npx hyperframes preview
npx hyperframes render        # the MP4 lands in reels/rooftop-chai/renders/
```

Step 2 makes the project and saves the words with their timings in `transcript.json`.
To dress it up, open Claude Code in this folder and ask something like:
*"Using /hyperframes, add a bold hook title for the first 2 seconds and word-by-word
captions from transcript.json in the reel rooftop-chai."*

Only need captions? `python -m damini.transcribe clip.mp4` gives you an `.srt` file
you can upload with the Reel or load into any editor.

## Whisper on RunPod

Whisper is much faster on a GPU. On a RunPod GPU Pod (any NVIDIA card), clone this
repo, run the install steps above, and run the same command. It uses the GPU
automatically. Pick a bigger model for better accuracy:

```bash
python -m damini.transcribe clip.mp4 --model large-v3
```

On your own computer, `--model small` (the default) is a good balance. For Hindi or
Hinglish, pass `--language hi`.
