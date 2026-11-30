#!/usr/bin/env bash
# Run in the default development shell. Keep generated imports outside the checkout.
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -r -- "$build"' EXIT
lean -o "$build/Route.olean" Route.lean
LEAN_PATH="$build" lean FinalTurn.lean
