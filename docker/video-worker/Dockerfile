# Damini's video worker: RunPod's ComfyUI worker plus the custom nodes Wan 2.2 Animate needs
# to read body poses and faces from a reference video. Models live on the network volume.
FROM runpod/worker-comfyui:5.10.0-base
LABEL org.opencontainers.image.source=https://github.com/prtmjal/ai.damini

COPY install_nodes.sh /tmp/install_nodes.sh
RUN bash /tmp/install_nodes.sh
