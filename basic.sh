#!/usr/bin/env bash
set -euo pipefail

animus generate \
  --image ./examples/image.png \
  --prompt "the woman blinks" \
  --output ./out/sample.mp4 \
  --seed 42 \
  --steps 30 \
  --fps 24
