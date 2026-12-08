#!/bin/zsh -l
cd "$(dirname "$0")/.."
mkdir -p logs
printf '\e[8;46;96t'; clear
./scripts/run_tests.sh 2>&1 | tee logs/tests.log
echo TESTS_DONE >> logs/tests.log
