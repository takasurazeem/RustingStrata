"""Re-run the hidden tests on saved answers (after a test fix), no model needed.
usage: python3 -I rescore.py RUN_DIR..."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tasks import TASKS
import re
def extract(text):
    b = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    return max(b, key=len) if b else text
for d in sys.argv[1:]:
    res = []
    for t in TASKS:
        a = json.load(open(f"{d}/{t['id']}.json"))
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(extract(a["content"]) + "\n\n" + t["tests"])
        try: ok = subprocess.run([sys.executable, "-I", f.name], capture_output=True, timeout=30).returncode == 0
        except subprocess.TimeoutExpired: ok = False
        os.unlink(f.name); res.append((t["id"], ok, a["finish"], a["completion_tokens"]))
    s = json.load(open(f"{d}/summary.json")); s["rescored"] = sum(o for _, o, _, _ in res); s["rescored_results"] = res
    json.dump(s, open(f"{d}/summary.json", "w"), indent=1)
    print(d, f"{s['rescored']}/10", "fails:", [(i, fin) for i, o, fin, _ in res if not o])
