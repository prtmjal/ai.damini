#!/bin/bash
# Runs on a RunPod GPU Pod (ostris/aitoolkit image) with the network volume at /workspace.
# Trains Damini's LoRA, copies it to where ComfyUI looks, then stops the Pod so the GPU stops billing.
exec > /workspace/train.log 2>&1
set -x
export HF_HOME=/workspace/hf
TOOLKIT=$(dirname "$(find / -maxdepth 4 -name run.py -path '*ai-toolkit*' 2>/dev/null | head -1)")
cd "$TOOLKIT" && python run.py /workspace/ai.damini/lora/train_damini.yaml
mkdir -p /workspace/models/loras
NAME=$(grep -m1 'name:' /workspace/ai.damini/lora/train_damini.yaml | sed 's/.*"\(.*\)".*/\1/')
cp /workspace/lora-output/$NAME/$NAME.safetensors /workspace/models/loras/ && echo "LORA_DONE"
if command -v runpodctl >/dev/null; then
  runpodctl stop pod "$RUNPOD_POD_ID"
else
  curl -s https://api.runpod.io/graphql -H "Authorization: Bearer $RUNPOD_API_KEY" -H 'content-type: application/json' \
    -d "{\"query\":\"mutation { podStop(input: {podId: \\\"$RUNPOD_POD_ID\\\"}) { id } }\"}"
fi
