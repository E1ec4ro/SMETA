#!/usr/bin/env bash
set -euo pipefail

echo ">>> Настройка NVIDIA Container Runtime на Jetson..."
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

sudo nvidia-ctk runtime configure --runtime=containerd
sudo systemctl restart containerd
sudo systemctl restart k3s || true

echo ">>> NVIDIA Container Runtime успешно настроен!"
