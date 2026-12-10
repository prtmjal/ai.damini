#!/bin/bash
set -ex
PY=$(command -v python || command -v python3)
pipi() { if command -v uv >/dev/null; then uv pip install --python "$PY" --no-cache "$@"; else "$PY" -m pip install --no-cache-dir "$@"; fi; }
cd /comfyui/custom_nodes
for repo in kijai/ComfyUI-WanAnimatePreprocess Kosinkadink/ComfyUI-VideoHelperSuite kijai/ComfyUI-KJNodes; do
  git clone --depth 1 "https://github.com/$repo"
  name=$(basename "$repo")
  if [ -f "$name/requirements.txt" ]; then pipi -r "$name/requirements.txt"; fi
done
pipi huggingface_hub onnxruntime-gpu
# Pose and face detection models for ComfyUI-WanAnimatePreprocess (models/detection).
mkdir -p /comfyui/models/detection
"$PY" - <<'PYEOF'
from huggingface_hub import list_repo_files, hf_hub_download
import shutil, os
dst = "/comfyui/models/detection"
for repo in ["Wan-AI/Wan2.2-Animate-14B", "Kijai/vitpose_comfy", "JunkyByte/easy_ViTPose"]:
    try:
        files = list_repo_files(repo)
        print("REPO", repo, [f for f in files if f.endswith((".onnx", ".data", ".pth"))][:60])
    except Exception as e:
        print("REPO", repo, "ERR", e); continue
    for f in files:
        base = os.path.basename(f)
        want = (repo.startswith("Wan-AI") and f.startswith("process_checkpoint/det/") and f.endswith(".onnx")) or \
               (repo == "Kijai/vitpose_comfy" and "wholebody" in f.lower() and (f.endswith(".onnx") or f.endswith(".data")) and ("_l_" in f.lower() or "-l-" in f.lower() or "large" in f.lower() or "vitpose_h" in f.lower() or "vitpose-h" in f.lower()))
        if want:
            p = hf_hub_download(repo, f)
            shutil.copy(p, os.path.join(dst, base)); print("GOT", repo, f)
print("DETECTION", os.listdir(dst))
PYEOF
ls -la /comfyui/models/detection
