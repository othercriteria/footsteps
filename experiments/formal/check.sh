#!/usr/bin/env bash
# Run inside the default development shell. Keep full counterexamples in the output.
set -eu
src=$(cd "$(dirname "$0")" && pwd)
run=$(mktemp -d)
trap 'rm -r -- "$run"' EXIT
cd "$run"
cp "$src/LastStep.tla" "$src/Sealed.tla" .
check() {
  local model=$1 seats=$2 fault=$3 expected=$4 status=0
  sed -e "s/SeatCount = 2/SeatCount = $seats/" \
      -e "s/Fault = \"none\"/Fault = \"$fault\"/" -e "s/LeakCount = FALSE/LeakCount = $fault/" "$src/$model.cfg" > "$model.cfg"
  echo "$model Seats=$seats fault=$fault"
  tlc -workers 1 "$model" > checker.log 2>&1 || status=$?
  cat checker.log
  if [[ -z "$expected" ]]; then
    [[ $status -eq 0 ]] && grep -q 'Model checking completed. No error has been found.' checker.log
  else
    [[ $status -ne 0 ]] && grep -Fq "Invariant $expected is violated." checker.log
  fi
}
check LastStep 2 none ''
check LastStep 3 none ''
check LastStep 2 strict-tie FinalStep
check LastStep 2 bag-first FinalStep
check LastStep 2 late-history InformedOffer
check Sealed 2 FALSE ''
check Sealed 3 FALSE ''
check Sealed 2 TRUE Indistinguishable
