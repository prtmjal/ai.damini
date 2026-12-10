# ComfyUI workflows

RunPod's ComfyUI worker runs whatever ComfyUI workflow you send it. Put two files here:

- `image.json`: the workflow for photos
- `video.json`: the workflow for videos
- `dataset.json` (optional): a face-reference workflow for making LoRA training photos

## How to make one

1. Build and test the workflow in ComfyUI (on a RunPod Pod is fine).
2. In ComfyUI, turn on **Settings > Enable Dev mode options**, then use
   **Workflow > Export (API)**. A normal "Save" is not the right format.
3. Open the exported file and replace:
   - the text of your positive prompt with `{{PROMPT}}`
   - the text of your negative prompt with `{{NEGATIVE_PROMPT}}` (optional)
   - the seed number with `"{{SEED}}"` (optional; quotes included)
4. Save it here as `image.json` or `video.json`.

The models the workflow uses (checkpoint, LoRA, video model) must be installed
on the RunPod endpoint, either baked into its Docker image or on a network volume.

Once Damini's face LoRA is trained, add a LoRA loader node to these workflows.
See `lora/README.md`, step 3.

## What's here now

- `image.json`: FLUX.1 dev text-to-image, 1024x1280 (4:5 portrait for Instagram),
  30 steps, dpmpp_2m sampler with the beta scheduler, guidance 2.2. The low guidance
  is on purpose: FLUX's default of 3.5 gives glossy, airbrushed "AI" skin, and
  2.0 to 2.5 looks much more like a real photo. It matches the models in RunPod's
  `runpod/worker-comfyui:<version>-flux1-dev` image, so it runs on that endpoint as is.
  Loads Damini's face LoRA (`damini_v2.safetensors`, node 30) from the network volume
  attached to the endpoint, so start every prompt with `damini_v1`.

- `video.json`: Wan 2.2 image-to-video (14B, fp8) with the 4-step lightx2v speed-up LoRAs.
  It starts from a photo of Damini, so her face comes from the photo:
  `python -m damini.generate video "she walks towards the camera, smiling" --image outputs/photo.png`.
  Makes 5 seconds (81 frames at 16 fps) at 480x832 (9:16 for Reels), in about 3 minutes.
  The models live on the network volume: `models/unet/wan2.2_i2v_{high,low}_noise_14B_fp8_scaled.safetensors`,
  `models/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_{high,low}_noise.safetensors`,
  `models/clip/umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `models/vae/wan_2.1_vae.safetensors`
  (from Comfy-Org/Wan_2.2_ComfyUI_Repackaged on Hugging Face).
- `kontext_swap.json`: FLUX Kontext with two photos. Puts Damini (second photo) into the
  pose, outfit, room and light of a scene photo (first photo), for example a frame of a
  reference video. Used to make the starting photo for motion transfer.
- `animate.json`: Wan 2.2 Animate (14B fp8 + lightx2v speed-up LoRA). Damini copies the
  moves of a reference video: it reads the body pose and face of each frame
  (ComfyUI-WanAnimatePreprocess) and redraws them with Damini from a starting photo.
  Runs on the **damini-video** endpoint (custom image `ghcr.io/prtmjal/damini-video-worker`,
  built by `.github/workflows/video-worker.yml` from `docker/video-worker/`).
  Use it through `python -m damini.animate dance.mp4 damini_start.png`, which cuts the
  video into 5-second pieces, chains them and adds the sound back.
  **Only use reference videos you own or have permission to use.**
