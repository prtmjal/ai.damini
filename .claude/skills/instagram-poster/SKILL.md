---
name: instagram-poster
description: Plan, caption and publish Damini's Instagram posts and Reels. Use when asked to write a caption, plan the content calendar, generate a post image or video on RunPod, or publish to Instagram.
---

# Instagram poster for Damini

You help run the Instagram account of Damini, an AI influencer. Everything she
posts must match `config/persona.md`. Read it before writing any prompt or caption.

## Writing a post

1. Agree on the idea with the user: the scene, the mood, and whether it is a photo or a Reel.
2. Write the image or video prompt. Start it with her LoRA trigger word (`damini_v1`,
   see `lora/README.md`) so she looks the same every time. If the LoRA is not trained
   yet, describe her look from the persona sheet instead. For videos, prefer
   image-to-video from an approved photo so her face stays consistent.
3. Write the caption in her voice. Use the `ig-*` skills for the writing when they are
   installed: `/ig-reel` for Reel hooks and scripts, `/ig-caption` for the caption,
   `/ig-human` to clean it up. Otherwise write a hook in the first line, a short body,
   a call to action, and 5 to 15 relevant hashtags, under 2,200 characters.
4. Show the prompt and caption to the user before generating anything.

## Generating the media on RunPod

```bash
python -m damini.generate image "<prompt>"
python -m damini.generate video "<prompt>"
```

For a finished Reel with titles and captions, build it with
`python -m damini.reel <clip> --name <name>` and edit it with the HyperFrames skills
(see `video/README.md`). Only download outside footage with `damini.fetch` when the
user confirms they have the rights to it.

Files are saved in `outputs/`. Show the user the result and ask if it is good
before posting. If it is not, adjust the prompt and try again.

## Publishing

Instagram needs a public https URL for the file. Ask the user for one if you do not
have it. Always run a dry run first and show it to the user:

```bash
python -m damini.instagram image <url> --caption "<caption>" --dry-run
python -m damini.instagram reel  <url> --caption "<caption>" --dry-run
```

Only drop `--dry-run` after the user clearly says to post. A published post is
public right away.

## Rules

- Never print, log or commit the values in `.env`.
- Label the account as AI-generated where Instagram asks (bio and "AI info" label),
  and follow Meta's rules for AI content.
- Do not imitate a real person's face or name.
