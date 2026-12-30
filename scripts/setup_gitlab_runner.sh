#!/usr/bin/env bash
set -euo pipefail

GITLAB_URL="${1:-https://gitlab.example.com/}"
REGISTRATION_TOKEN="${2:-}"

if [ -z "${REGISTRATION_TOKEN}" ]; then
    echo "ОШИБКА: Укажите регистрационный токен раннера GitLab первым аргументом:"
    echo "  ./setup_gitlab_runner.sh https://gitlab.example.com/ <TOKEN>"
    exit 1
fi

echo ">>> Установка GitLab Runner для архитектуры ARM64 (Jetson)..."
curl -L --output /usr/local/bin/gitlab-runner "https://gitlab-runner-downloads.s3.amazonaws.com/latest/binaries/gitlab-runner-linux-arm64"
chmod +x /usr/local/bin/gitlab-runner

useradd --comment 'GitLab Runner' --create-home gitlab-runner --shell /bin/bash || true
gitlab-runner install --user=gitlab-runner --working-directory=/home/gitlab-runner

echo ">>> Регистрация Runner в GitLab..."
gitlab-runner register \
  --non-interactive \
  --url "${GITLAB_URL}" \
  --registration-token "${REGISTRATION_TOKEN}" \
  --executor "shell" \
  --description "jetson-k3s-cluster-runner" \
  --tag-list "jetson,arm64,k3s,test" \
  --run-untagged="true" \
  --locked="false"

gitlab-runner start
echo ">>> GitLab Runner успешно зарегистрирован и запущен!"
