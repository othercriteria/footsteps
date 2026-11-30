#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
src=$PWD
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
cd "$work"
cp "$src/FinalOpening.tla" .
for fault in none premature stale reoffer; do
  sed "s/\"none\"/\"$fault\"/" "$src/FinalOpening.cfg" > FinalOpening.cfg
  status=0
  tlc -workers 1 FinalOpening > checker.log 2>&1 || status=$?
  echo "FinalOpening: $fault"
  cat checker.log
  case "$fault" in
    none) test "$status" -eq 0 && grep -Fq 'No error has been found' checker.log ;;
    premature|stale) test "$status" -ne 0 && grep -Fq 'Invariant Order is violated' checker.log ;;
    reoffer) test "$status" -ne 0 && grep -Fq 'Temporal properties were violated' checker.log ;;
  esac || exit 1
done
