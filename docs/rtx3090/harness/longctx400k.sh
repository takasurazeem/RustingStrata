#!/bin/sh
# 400k context: prefill a code prompt to ~400k, then decode 64 tokens. Q8 KV for both quants, then f16 KV for Q4.
E=~/Developer/RustingStrata/target/release/rustingstrata
M=~/models/Qwen4-35B-A3B
OUT=~/Developer/qwen4-eval/bench/longctx; mkdir -p $OUT
N=python3; NP=${NOTIFY:-/dev/null}  # set NOTIFY to a notify script for Telegram updates
run() { # quant name ctx kv pp
  q=$1; n=$2; ctx=$3; kv=$4; pp=$5
  $N $NP "⏳ 400k test: $q, KV $kv starting (~8 min)" >/dev/null 2>&1
  r=$($E bench --model $M/$q/Qwen4-35B-A3B-$q-00001-of-00002.gguf --gpu --mtp 0 --ctx $ctx --kv $kv --pp $pp --tg 64 --reps 1 \
      --prompt-file ~/Developer/qwen4-eval/code_text.txt --json-out $OUT/$q-$n.json 2>&1)
  echo "$r" > $OUT/$q-$n.log
  s="$q $n (ctx $ctx, kv $kv): $(echo "$r" | grep -oE 'resident experts [0-9/]+' | tail -1)
$(echo "$r" | grep -E '^pp|error|rror' | tail -3)"
  echo "$s"
  $N $NP "✅ $s" >/dev/null 2>&1
}
run UD-Q4_K_XL 400k-q8 409600 q8 409000
run UD-Q6_K    400k-q8 409600 q8 409000
run UD-Q4_K_XL 400k-f16 409600 f16 409000
$N $NP "🏁 400k tests finished" >/dev/null 2>&1
