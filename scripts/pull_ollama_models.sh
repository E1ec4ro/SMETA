#!/usr/bin/env bash
set -euo pipefail

MODEL_NAME="${1:-qwen2.5-vl}"

echo ">>> Загрузка модели ${MODEL_NAME} в Ollama..."
curl -s http://127.0.0.1:11434/api/pull -d "{\"name\": \"${MODEL_NAME}\"}"
echo ">>> Модель ${MODEL_NAME} готова к работе!"
