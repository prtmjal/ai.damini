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
