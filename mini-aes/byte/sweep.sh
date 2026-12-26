#!/usr/bin/env bash
# Data-complexity sweep: run the attack with a cap of 2^20 ... 2^27 chosen pairs and
# record "log2(cap) chosen_pairs_used keys_eliminated" per run (out of 65535 wrong keys).
set -e
cd "$(dirname "$0")"
make -s idAttack
: > output.txt
for c in $(seq 20 27); do
	./idAttack "$c" | head -1 >> output.txt
done
cat output.txt
