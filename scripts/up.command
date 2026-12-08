#!/bin/zsh -l
# Запуск Docker Desktop (если не запущен) и сборка/старт всех контейнеров
cd "$(dirname "$0")/.."
mkdir -p logs
if ! docker info >/dev/null 2>&1; then
  echo "Запускаю Docker Desktop..."
  open -a Docker
  for i in {1..90}; do docker info >/dev/null 2>&1 && break; sleep 2; done
fi
[ -f .env ] || cp .env.example .env
docker compose up -d --build 2>&1 | tee logs/up.log
# шлюз заново разрешает адреса сервисов после их пересоздания
docker compose restart gateway >> logs/up.log 2>&1
echo
docker compose ps
docker compose ps > logs/ps.log 2>&1
echo "UP_DONE" >> logs/up.log
