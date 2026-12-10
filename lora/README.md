# Damini's face LoRA

A **LoRA** is a small add-on file (about 50 to 200 MB) that teaches the image
model one specific face. Once you have it, you write the trigger word
`damini_v1` in any prompt and the model draws Damini, the same person every time.

There are three steps:

1. Make 20 to 30 good training photos of Damini.
2. Train the LoRA on a RunPod GPU (roughly 1 to 2 hours).
3. Load the LoRA in your ComfyUI workflows.

---

## Step 1: Make the training photos

**What good training photos look like:** the same face in every photo, but
different angles, expressions, lighting, clothes and backgrounds. Mostly close-ups
and upper-body shots, a few full-body. Sharp, no weird hands or extra fingers.

1. Fill in `config/persona.md`, then copy Damini's look into `lora/look.txt`
   as one line. Be very specific, for example: *"photo of a 24 year old Indian woman,
   oval face, dark brown almond eyes, long wavy black hair, light brown skin, small
   nose stud"*.
2. (Optional) Change the list of scenes in `lora/dataset_prompts.txt`.
3. Run:
   ```bash
   python -m damini.make_dataset --per-prompt 3
   ```
   This makes about 60 photos in `lora/dataset/`, each with a caption `.txt` file next to it.
4. **Look through them and delete every photo that doesn't look like the same
   person** (delete its `.txt` file too). Keep the best 20 to 30. This is the most
   important step: the LoRA learns whatever face is in these photos.

> **Tip:** text prompts alone drift a bit from photo to photo. For a more
> consistent set, pick one photo you love as "the face" and use a ComfyUI workflow
> with a face-reference node (for example PuLID or IP-Adapter FaceID). Save it as
> `workflows/dataset.json` and the script uses it automatically.

## Step 2: Train the LoRA on RunPod

You only do this once (or again later to improve her).

1. **Make a network volume** (RunPod > Storage > New Network Volume, about 100 GB,
   in a region that has RTX 4090 or L40S GPUs). A network volume is a shared disk:
   the LoRA you train lands on it, and your Serverless endpoint can read it later.
2. **Start a GPU Pod** (RunPod > Pods > Deploy):
   - GPU: one with **24 GB or more** (RTX 4090, L40S, A40 or A6000).
   - Template: search for **"AI Toolkit"** (by ostris).
   - Attach the network volume from step 1. It shows up as `/workspace`.
3. **Accept the FLUX.1-dev license** on Hugging Face
   (<https://huggingface.co/black-forest-labs/FLUX.1-dev>) and make a Hugging Face
   access token (huggingface.co > Settings > Access Tokens, "Read" is enough).
   Add it in the Pod as the environment variable `HF_TOKEN`.
4. **Upload your photos.** Easiest way: open the AI Toolkit web page from the Pod's
   "Connect" button, create a dataset, and drag in your photos and `.txt` files.
   Or, from the Pod's terminal, copy this repo in and put the photos in
   `/workspace/ai.damini/lora/dataset/`.
5. **Start training.**
   - In the AI Toolkit web page: create a new job, pick FLUX.1-dev, set the trigger
     word to `damini_v1`, pick your dataset, keep 2000 steps, and press Start.
   - Or in the Pod's terminal:
     ```bash
     cd /app/ai-toolkit   # or wherever the template put ai-toolkit
     python run.py /workspace/ai.damini/lora/train_damini.yaml
     ```
6. **Watch the sample photos.** Every 250 steps it saves test images. Her face should
   get clearer over time. If later samples start to look "burned" (plastic skin, same
   pose in every photo), use an earlier save instead.
7. **Copy the finished LoRA to where ComfyUI looks for it:**
   ```bash
   mkdir -p /workspace/models/loras
   cp /workspace/lora-output/damini_v1/damini_v1.safetensors /workspace/models/loras/
   ```
8. **Stop the Pod** (and delete it) so you stop paying for the GPU. The network volume
   keeps the LoRA.

## Step 3: Use the LoRA in your workflows

1. **Attach the same network volume to your Serverless endpoint**
   (Serverless > your endpoint > Edit > Network Volume). The official ComfyUI worker
   reads LoRAs from `/runpod-volume/models/loras/`, which is the same folder as
   `/workspace/models/loras/` from the Pod.
2. **In ComfyUI, add a LoRA loader node** between the model loader and the sampler:
   - For FLUX: **LoraLoaderModelOnly**, set `lora_name` to `damini_v1.safetensors`,
     strength about `0.9` to `1.0`.
   - For SDXL: **LoraLoader** (it connects to both the model and CLIP).
3. **Put the trigger word in the prompt.** In `workflows/image.json` the prompt is
   `{{PROMPT}}`, so just write it in your prompt: `damini_v1, sipping chai on a rooftop`.
   (`lora/look.txt` is only for making the dataset; after training the trigger word
   replaces it.)
4. Export the workflow again in API format and save it over `workflows/image.json`.

### Videos

The simplest way to keep her face in videos is **image-to-video**: make a photo
with the LoRA first, then use that photo as the first frame of the video workflow
(for example Wan 2.2 image-to-video in ComfyUI). Her face comes from the photo, so
no extra training is needed. Later, AI Toolkit can also train a LoRA for the video
model itself (Wan) from the same photos if you want even more consistency.
