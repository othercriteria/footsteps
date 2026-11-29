#!/usr/bin/env bash
# Run inside the optional TLC shell. Keep full counterexamples in the output.
set -eu
src=$(cd "$(dirname "$0")" && pwd)
run=$(mktemp -d)
trap 'rm -r -- "$run"' EXIT
cd "$run"
cp "$src/LastStep.tla" .
check() {
  local seats=$1 fault=$2 expected=$3 status=0
  sed -e "s/SeatCount = 2/SeatCount = $seats/" \
      -e "s/Fault = \"none\"/Fault = \"$fault\"/" "$src/LastStep.cfg" > LastStep.cfg
  echo "Seats=$seats fault=$fault"
  tlc -workers 1 LastStep > checker.log 2>&1 || status=$?
  cat checker.log
  if [[ -z "$expected" ]]; then
    [[ $status -eq 0 ]] && grep -q 'Model checking completed. No error has been found.' checker.log
  else
    [[ $status -ne 0 ]] && grep -Fq "Invariant $expected is violated." checker.log
  fi
}
check 2 none ''
check 3 none ''
check 2 strict-tie FinalStep
check 2 bag-first FinalStep
check 2 late-history InformedOffer
