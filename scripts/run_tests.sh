#!/bin/sh
# Запуск автотестов всех сервисов в одноразовых контейнерах Python
set -e
cd "$(dirname "$0")/.."
for svc in auth-service catalog-service loan-service; do
  echo "===== $svc ====="
  docker run --rm -v "$PWD/services/$svc":/srv -w /srv python:3.12-slim \
    sh -c "pip install -q --root-user-action=ignore \
           --disable-pip-version-check \
           -r requirements.txt -r requirements-dev.txt && \
           python -m pytest -v --no-header -p no:cacheprovider"
done
