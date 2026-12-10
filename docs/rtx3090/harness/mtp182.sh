#!/bin/sh
# RustingStrata 1.8.2 on the RTX 3090: test suite, then Q4_K_XL decode speed with and without drafts,
# using the server's own settings (262k context, q8 KV, 1536 MB VRAM margin). Telegram message after each step.
set -u
E=~/Developer/RustingStrata/target/release/rustingstrata
M=~/models/Qwen4-35B-A3B
Q4=$M/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf
HEAD=$M/MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf
DF=$M/MTP/dflash-Qwen4-35B-A3B-Q8_0.gguf
OUT=~/Developer/qwen4-eval/bench/v182; mkdir -p $OUT
PY=${NOTIFY_PY:-python3}  # optional: a Python with the Telegram notifier
N() { [ -n "${NOTIFY:-}" ] && $PY "$NOTIFY" "$1" >/dev/null 2>&1 || true; }

summ() { python3 -I - "$1" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1])); dr = d["drafts"]; ex = d["expert"]
acc = f", drafts accepted {dr['accepted']}/{dr['made']} ({100*dr['accepted']/dr['made']:.0f}%)" if dr["made"] else ""
rows = "; ".join(f"{r['pp']//1000}k: gen {r['decode_tok_s']['mean']:.1f} ({r['decode_tok_s']['min']:.0f}-{r['decode_tok_s']['max']:.0f}), "
                 f"prompt {r['prefill_tok_s']['mean']:.0f}" for r in d["results"])
print(f"{rows} | experts {ex['resident']}/{ex['total']}{acc}")
EOF
}
run() { # name pp reps flags...
  name=$1; pp=$2; reps=$3; shift 3
  $E bench --model $Q4 --gpu --ctx 262144 --kv q8 ${VM:---vram-margin 1536} --tg ${TG:-128} --pp $pp --reps $reps \
     --prompt-file ~/Developer/qwen4-eval/code_text.txt --json-out $OUT/$name.json "$@" > $OUT/$name.log 2>&1
  if [ -s $OUT/$name.json ]; then s="$name: $(summ $OUT/$name.json)"; else s="$name: FAILED: $(grep -iE 'error' $OUT/$name.log | tail -1)"; fi
  echo "$s"; N "📊 $s"
}

case "${1:-}" in
long)
  TG=256; N "📏 Long context: 128k and 256k prompts, 3 setups (~20 min)"
  run base-long      131000,260000 1 --mtp 0
  run new-mtp2-long  131000,260000 1 --mtp-model $HEAD --mtp 2
  run new-mtp1-long  131000,260000 1 --mtp-model $HEAD --mtp 1
  N "🏁 long-context runs done"; exit 0;;
recheck)
  TG=256; N "🔁 4k re-check: 3 reps of 256 tokens each (~15 min)"
  run base-4k-b      4096 3 --mtp 0
  run new-mtp2-4k-b  4096 3 --mtp-model $HEAD --mtp 2
  run new-mtp3-4k-b  4096 3 --mtp-model $HEAD --mtp 3
  run new-mtp1-4k-b  4096 3 --mtp-model $HEAD --mtp 1
  run base-4k-c      4096 3 --mtp 0
  # DFlash2 with the default margin (512 MB, expert slots only): the 1536 floor ran out at load
  VM="--vram-margin 512" run dflash-4k-m512 4096 3 --draft-model $DF
  N "🏁 re-check done"; exit 0;;
esac
N "🧪 1.8.2: running the test suite (~15 min)"
cd ~/Developer/RustingStrata
STRATA_TEST_BACKENDS=cuda,vulkan cargo +1.98.1 test --release --no-fail-fast -- --skip hiprtc_compiles_the_kernels > $OUT/tests.log 2>&1
t=$(grep -E '^test result' $OUT/tests.log | awk '{p+=$4; f+=$6} END {print p" passed, "f" failed"}')
echo "tests: $t"; N "🧪 tests: $t"

N "⏱️ Phase 1: 4k prompt, 7 setups (~15 min)"
run base-4k        4096 2 --mtp 0
run old-mtp2-4k    4096 2 --mtp 2
run old-mtp3-4k    4096 2 --mtp 3
run new-mtp2-4k    4096 2 --mtp-model $HEAD --mtp 2
run new-mtp3-4k    4096 2 --mtp-model $HEAD --mtp 3
run new-mtp4-4k    4096 2 --mtp-model $HEAD --mtp 4
run dflash-4k      4096 2 --draft-model $DF
N "🏁 Phase 1 done"
