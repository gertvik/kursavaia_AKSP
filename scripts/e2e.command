#!/bin/zsh -l
cd "$(dirname "$0")/.."
mkdir -p logs
printf '\e[8;46;100t'; clear
./scripts/e2e.sh 2>&1 | tee logs/e2e.log
docker compose logs --tail 40 > logs/services.log 2>&1
