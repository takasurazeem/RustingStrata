"""Run every task's hidden tests against a reference solution, to prove the tests are right."""
import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tasks import TASKS

REF = {
"lru_cache": '''
from collections import OrderedDict
class LRUCache:
    def __init__(self, capacity): self.c, self.d = capacity, OrderedDict()
    def get(self, k):
        if k not in self.d: return -1
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        self.d[k] = v; self.d.move_to_end(k)
        if len(self.d) > self.c: self.d.popitem(last=False)
''',
"merge_intervals": '''
def merge_intervals(iv):
    out = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out
''',
"eval_expr": '''
import re
def evaluate(expr):
    toks = re.findall(r"\\d+\\.?\\d*|\\.\\d+|[-+*/()]", expr); i = 0
    def peek(): return toks[i] if i < len(toks) else None
    def take():
        nonlocal i; i += 1; return toks[i-1]
    def e():
        v = t()
        while peek() in ("+", "-"): v = v + t() if take() == "+" else v - t()
        return v
    def t():
        v = f()
        while peek() in ("*", "/"): v = v * f() if take() == "*" else v / f()
        return v
    def f():
        x = take()
        if x == "-": return -f()
        if x == "(": v = e(); take(); return v
        return float(x)
    return e()
''',
"topo_sort": '''
import heapq
def build_order(deps):
    nodes = set(deps) | {d for v in deps.values() for d in v}
    indeg = {n: 0 for n in nodes}; users = {n: [] for n in nodes}
    for n, ds in deps.items():
        for d in ds: indeg[n] += 1; users[d].append(n)
    h = [n for n in nodes if indeg[n] == 0]; heapq.heapify(h); out = []
    while h:
        n = heapq.heappop(h); out.append(n)
        for u in users[n]:
            indeg[u] -= 1
            if indeg[u] == 0: heapq.heappush(h, u)
    if len(out) != len(nodes): raise ValueError("cycle")
    return out
''',
"roman": '''
V = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),(50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
def to_roman(n):
    s = ""
    for v, r in V:
        while n >= v: s += r; n -= v
    return s
TABLE = {to_roman(n): n for n in range(1, 4000)}
def from_roman(s):
    if s not in TABLE: raise ValueError(s)
    return TABLE[s]
''',
"dijkstra": '''
import heapq
def shortest_path(edges, start, goal):
    g = {}
    for a, b, w in edges: g.setdefault(a, []).append((b, w))
    h = [(0, start, [start])]; seen = set()
    while h:
        c, n, p = heapq.heappop(h)
        if n == goal: return (c, p)
        if n in seen: continue
        seen.add(n)
        for m, w in g.get(n, []): heapq.heappush(h, (c + w, m, p + [m]))
    return None
''',
"rate_limiter": '''
from collections import deque
class SlidingWindowLimiter:
    def __init__(self, limit, window): self.l, self.w, self.q = limit, window, {}
    def allow(self, key, now):
        q = self.q.setdefault(key, deque())
        while q and q[0] <= now - self.w: q.popleft()
        if len(q) < self.l: q.append(now); return True
        return False
''',
"json_flatten": '''
def flatten(obj, sep="."):
    out = {}
    def go(o, p):
        if isinstance(o, dict) and o:
            for k, v in o.items(): go(v, f"{p}{sep}{k}" if p else str(k))
        elif isinstance(o, list) and o:
            for i, v in enumerate(o): go(v, f"{p}{sep}{i}" if p else str(i))
        elif (isinstance(o, (dict, list))) and p == "": pass
        else: out[p] = o
    go(obj, "")
    return out
''',
"edit_distance": '''
def edit_script(a, b):
    n, m = len(a), len(b)
    D = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1): D[i][0] = i
    for j in range(m+1): D[0][j] = j
    for i in range(1, n+1):
        for j in range(1, m+1):
            D[i][j] = min(D[i-1][j]+1, D[i][j-1]+1, D[i-1][j-1] + (a[i-1] != b[j-1]))
    ops = []; i, j = n, m
    while i or j:
        if i and j and a[i-1] == b[j-1] and D[i][j] == D[i-1][j-1]: i -= 1; j -= 1
        elif i and j and D[i][j] == D[i-1][j-1] + 1: ops.append(f"replace {a[i-1]} {b[j-1]}"); i -= 1; j -= 1
        elif i and D[i][j] == D[i-1][j] + 1: ops.append(f"delete {a[i-1]}"); i -= 1
        else: ops.append(f"insert {b[j-1]}"); j -= 1
    return D[n][m], ops[::-1]
''',
"word_wrap": '''
def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        while len(w) > width:
            if cur: lines.append(cur); cur = ""
            lines.append(w[:width]); w = w[width:]
        if not w: continue
        if cur and len(cur) + 1 + len(w) <= width: cur += " " + w
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines
''',
}

bad = 0
for t in TASKS:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(REF[t["id"]] + "\n" + t["tests"])
    p = subprocess.run([sys.executable, "-I", f.name], capture_output=True, text=True)
    os.unlink(f.name)
    print(t["id"], "ok" if p.returncode == 0 else "FAIL\n" + p.stderr[-800:])
    bad += p.returncode != 0
sys.exit(bad)
