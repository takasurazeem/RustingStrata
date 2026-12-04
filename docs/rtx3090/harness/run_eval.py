"""Send each task to a running `rustingstrata serve`, extract the code, run the hidden tests.
usage: python3 -I run_eval.py PORT LABEL OUTDIR [SEED]   (no SEED = greedy)"""
import json, os, re, subprocess, sys, tempfile, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tasks import TASKS

port, label, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else None
os.makedirs(outdir, exist_ok=True)
SYSTEM = "You are an expert Python programmer. Reply with one complete ```python code block containing the full solution (imports included) and nothing after it. No tests, no example usage."


def ask(prompt):
    body = {"model": "q", "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            "max_tokens": 8192}
    if seed is not None:
        body.update(temperature=0.6, top_p=0.95, top_k=20, seed=seed)
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=3600) as r:
        resp = json.load(r)
    return resp, time.time() - t


def extract(text):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    return max(blocks, key=len) if blocks else text


results = []
for t in TASKS:
    resp, secs = ask(t["prompt"])
    msg = resp["choices"][0]["message"]
    content = msg.get("content") or ""
    code = extract(content)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code + "\n\n" + t["tests"])
    try:
        p = subprocess.run([sys.executable, "-I", f.name], capture_output=True, text=True, timeout=30)
        ok, err = p.returncode == 0, p.stderr[-600:]
    except subprocess.TimeoutExpired:
        ok, err = False, "timeout"
    os.unlink(f.name)
    u = resp.get("usage", {})
    r = {"task": t["id"], "pass": ok, "secs": round(secs, 1), "completion_tokens": u.get("completion_tokens"),
         "finish": resp["choices"][0].get("finish_reason"), "error": "" if ok else err}
    results.append(r)
    with open(os.path.join(outdir, f"{t['id']}.json"), "w") as f:
        json.dump({**r, "reasoning": msg.get("reasoning_content"), "content": content}, f, indent=1, ensure_ascii=False)
    print(f"{label} {t['id']:15} {'PASS' if ok else 'FAIL'} {secs:6.1f}s {u.get('completion_tokens')} tok", flush=True)

with open(os.path.join(outdir, "summary.json"), "w") as f:
    json.dump({"label": label, "seed": seed, "passed": sum(r["pass"] for r in results), "total": len(results),
               "results": results}, f, indent=1)
print(f"{label}: {sum(r['pass'] for r in results)}/{len(results)}")
