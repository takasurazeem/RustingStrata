#!/bin/sh
# usage: [ENV=..] ppl.sh QUANT OUTNAME [extra flags]   -> kld/OUTNAME.bin, prints the perplexity lines
q=$1; name=$2; shift 2
${ENGINE:-./target/release/rustingstrata} perplexity \
  --model ${MODELS:-$HOME/models/Qwen4-35B-A3B}/$q/Qwen4-35B-A3B-$q-00001-of-00002.gguf \
  --file ${EVAL_DIR:-$HOME/qwen4-eval}/code_text.txt --ctx-len 512 --chunks 4 \
  --kld-base ${EVAL_DIR:-$HOME/qwen4-eval}/kld/$name.bin "$@" 2>&1 | grep -viE "shared memory|warning: not calibrated" | tail -3
