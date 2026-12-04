#!/bin/sh
# For each quant: start `rustingstrata serve`, run the coding eval greedy and with 3 seeds, stop the server.
# usage: run_all.sh TAG [extra serve flags...]   (results in ${EVAL_DIR:-$HOME/qwen4-eval}/eval/TAG/...)
set -u
TAG=$1; shift
ENGINE=${ENGINE:-./target/release/rustingstrata}
M=${MODELS:-$HOME/models/Qwen4-35B-A3B}
EV=${EVAL_DIR:-$HOME/qwen4-eval}
H=$(cd "$(dirname "$0")" && pwd)  # run_eval.py lives next to this script
PORT=8090
for q in ${QUANTS:-UD-Q4_K_XL UD-Q6_K}; do
  out=$EV/eval/$TAG/$q; mkdir -p "$out"
  "$ENGINE" serve --model "$M/$q/Qwen4-35B-A3B-$q-00001-of-00002.gguf" --gpu --ctx 16384 --mtp 0 \
      --addr 127.0.0.1:$PORT "$@" > "$out/serve.log" 2>&1 &
  pid=$!
  until curl -sf http://127.0.0.1:$PORT/v1/models > /dev/null; do
    kill -0 $pid 2>/dev/null || { echo "serve died"; tail "$out/serve.log"; exit 1; }
    sleep 2
  done
  python3 -I "$H/run_eval.py" $PORT "$q greedy" "$out/greedy"
  for s in ${SEEDS:-1 2 3}; do python3 -I "$H/run_eval.py" $PORT "$q seed$s" "$out/seed$s" $s; done
  kill $pid; wait $pid 2>/dev/null
done
