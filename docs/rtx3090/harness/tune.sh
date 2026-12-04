#!/bin/sh
# Speed sweep of the 3090 knobs: one bench per (quant, setting), 4096-token prompt, 128 decoded, 2 reps.
E=${ENGINE:-./target/release/rustingstrata}
M=${MODELS:-$HOME/models/Qwen4-35B-A3B}
OUT=${EVAL_DIR:-$HOME/qwen4-eval}/bench/tune; mkdir -p $OUT
run() { # quant name flags...
  q=$1; n=$2; shift 2
  r=$($E bench --model $M/$q/Qwen4-35B-A3B-$q-00001-of-00002.gguf --gpu --pp 4096 --tg 128 --reps 2 \
      --prompt-file ${EVAL_DIR:-$HOME/qwen4-eval}/code_text.txt --json-out $OUT/$q-$n.json "$@" 2>&1)
  echo "$q $n: $(echo "$r" | grep -E '^pp' | sed 's/  */ /g') | $(echo "$r" | grep -oE 'resident experts [0-9/]+')"
}
for q in UD-Q4_K_XL UD-Q6_K; do
  run $q base --mtp 0
  run $q mtp1 --mtp 1
  run $q mtp2 --mtp 2
  run $q mtp3 --mtp 3
  run $q thr8 --mtp 0 --threads 8
  run $q thr28 --mtp 0 --threads 28
  run $q margin256 --mtp 0 --vram-margin 256
done
