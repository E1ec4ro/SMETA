#!/usr/bin/env bash
set -euo pipefail

NODE_ROLE="${1:-master}"
MASTER_IP="${2:-127.0.0.1}"
K3S_TOKEN="${3:-smeta-cluster-token-2026}"

echo ">>> Настройка ноды в роли: ${NODE_ROLE}"

if [ "${NODE_ROLE}" == "master" ]; then
    echo ">>> Установка K3s Master (Server)..."
    curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--node-name j1 --write-kubeconfig-mode 644 --token ${K3S_TOKEN}" sh -
    echo ">>> K3s Master успешно запущен!"
    sudo kubectl get nodes
else
    echo ">>> Подключение worker ноды к мастеру ${MASTER_IP}..."
    curl -sfL https://get.k3s.io | K3S_URL="https://${MASTER_IP}:6443" K3S_TOKEN="${K3S_TOKEN}" sh -
    echo ">>> Worker успешно подключен к кластеру!"
fi
