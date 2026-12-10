#!/bin/sh
# Calibrate Q4_K_XL under the server's conditions (256k context, q8 KV, 1536 MB margin, the standalone MTP head),
# with coding prompts long enough (512/4k/16k) that the prefill chunk is searched too.
# STRATA_EXPERT_MB matches the server's expert cap (see RTX3090.md, the --vram-margin note).
M=${MODELS:-$HOME/models/Qwen4-35B-A3B}
STRATA_EXPERT_MB=${STRATA_EXPERT_MB:-14800} ${ENGINE:-./target/release/rustingstrata} calibrate \
  --model $M/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf --gpu --ctx 262144 --kv q8 \
  --vram-margin 1536 --mtp-model $M/MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf --task coding \
  --pp 512,4096,16384 --tg 128 --out ${OUT:-.}
