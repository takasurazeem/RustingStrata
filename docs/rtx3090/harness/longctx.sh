#!/bin/sh
# Long-context speed: prefill a code prompt to each depth, then decode 64 tokens there. One rep per depth.
E=${ENGINE:-./target/release/rustingstrata}
M=${MODELS:-$HOME/models/Qwen4-35B-A3B}
OUT=${EVAL_DIR:-$HOME/qwen4-eval}/bench/longctx; mkdir -p $OUT
run() { # quant name ctx kv pp-list
  q=$1; n=$2; ctx=$3; kv=$4; pp=$5
  r=$($E bench --model $M/$q/Qwen4-35B-A3B-$q-00001-of-00002.gguf --gpu --mtp 0 --ctx $ctx --kv $kv --pp $pp --tg 64 --reps 1 \
      --prompt-file ${EVAL_DIR:-$HOME/qwen4-eval}/code_text.txt --json-out $OUT/$q-$n.json 2>&1)
  echo "$r" > $OUT/$q-$n.log
  echo "$q $n (ctx $ctx, kv $kv): $(echo "$r" | grep -oE 'resident experts [0-9/]+' | tail -1) chunk $(echo "$r" | grep -oE 'chunk [0-9]+' | tail -1)"
  echo "$r" | grep -E '^pp|error' | sed 's/^/   /'
}
for q in UD-Q4_K_XL UD-Q6_K; do
  run $q 128k-f16 131072 f16 16384,65536,131000
  run $q 256k-q8 262144 q8 262000
  run $q 1m-q4 1048576 q4 1048000
done
