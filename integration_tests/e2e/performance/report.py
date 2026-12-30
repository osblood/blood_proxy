#!/usr/bin/env python3
"""Runs the scenario `performance` and writes docs/performance.md from what its flows gave. report.py [RUN_ID ...] reads
runs that are there already."""
import datetime, json, os, re, socket, statistics as st, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
SOCKET = os.path.expanduser("~/hero/var/sockets/local/hero_router/rpc.sock")
def rpc(domain, method, params):
    out = subprocess.run(["curl", "-sS", "-m", "20", "--unix-socket", SOCKET, f"http://x/local/hero_reflex/api/{domain}/rpc", "--data-binary", "@-"],
                         input=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), capture_output=True, text=True).stdout
    d = json.loads(out)
    if "error" in d: sys.exit(f"{method}: {d['error']}")
    return d["result"]
ids = sys.argv[1:]
if not ids:
    p = subprocess.run(["lab", "test", "--hflow", "--scenario", "performance", ROOT], capture_output=True, text=True)
    for l in p.stdout.splitlines():
        if re.search(r"PASS|FAIL|SKIP|passed", l): print(l)
    ids = re.findall(r"\.hflow\s+run (\w+)", p.stdout)
    if p.returncode: print(p.stdout[-6000:], p.stderr[-2000:]); sys.exit(1)
rows, hold, start = [], {}, {}
def walk(v):
    if isinstance(v, dict):
        for k, x in v.items():
            if k in ("rust_start", "blood_start"): start[k[:-6]] = json.loads(x)
            else: walk(x)
    elif isinstance(v, list):
        for x in v: walk(x)
    elif isinstance(v, str) and v.startswith("{"):
        for l in v.splitlines():
            d = json.loads(l)
            if "case" in d: rows.append(d)
            elif "held_mb" in d: hold[d["proxy"]] = d
for i in ids:
    r = rpc("run", "run_inspect", {"run_sid": i})
    ref = (r["run"].get("outputs") or {}).get("ref")
    if ref:
        p = rpc("run", "run_payload", {"req": {"run_sid": i, "ref": ref, "offset": 0, "limit": 4000000}})
        text = p.get("content") or p.get("data") or p.get("text") or json.dumps(p)
        walk(json.loads(text) if isinstance(text, str) else text)
names = {"small": "100 bytes from a web server", "socket": "the same, over a Unix socket", "new": "the same, a new connection each time", "answer_64k": "64 kB from a web server", "answer_1m": "1 MB from a web server",
         "body_64k": "64 kB sent to a web server", "text_20k": "20 kB of text, packed with gzip", "file_4k": "file of 4 kB from a folder", "file_1m": "file of 1 MB from a folder", "redirect": "redirect, by the proxy itself", "api": "contract of a service, through the router"}
def version(p): return subprocess.run([p, "--version"], capture_output=True, text=True).stdout.strip().splitlines()[0]
g = {}
for d in rows: g.setdefault((d["case"], d["conns"]), {}).setdefault(d["proxy"], []).append(d)
m = lambda d, k: st.median(x[k] for x in d)
low = lambda d, k: f"{m(d, k):,.0f} ({min(x[k] for x in d):,.0f} to {max(x[k] for x in d):,.0f})"
out = ["# Performance: hero_proxy in Rust and in Blood", "",
       f"Measured {datetime.date.today()} with `make -C integration_tests/e2e performance`, which writes this page. Rust: `{version(os.path.expanduser('~/hero/bin/hero_proxy'))}`, as it is installed. Blood: `{version(ROOT + '/target/hproxy')}`. Both are release builds.", "",
       "## Processor time for one request", "", "This is the number to go by: it changes little when the machine has other work. Median, with the lowest and highest run.", "",
       "| What | Visitors at once | Rust, µs | Blood, µs | Rust / Blood |", "|---|--:|--:|--:|--:|"]
for (case, n), d in g.items():
    out.append(f"| {names[case]} | {n} | {low(d['rust'], 'cpu_us')} | {low(d['blood'], 'cpu_us')} | {m(d['rust'], 'cpu_us') / max(0.1, m(d['blood'], 'cpu_us')):.1f} |")
out += ["", "## Requests per second, and how long one takes", "", "| What | Visitors at once | Rust, per second | Blood, per second | Blood / Rust | Rust, p50 / p99 ms | Blood, p50 / p99 ms |", "|---|--:|--:|--:|--:|--:|--:|"]
for (case, n), d in g.items():
    q = lambda x: f"{m(x, 'p50_ms'):.2f} / {m(x, 'p99_ms'):.2f}"
    out.append(f"| {names[case]} | {n} | {low(d['rust'], 'per_second')} | {low(d['blood'], 'per_second')} | {m(d['blood'], 'per_second') / max(1, m(d['rust'], 'per_second')):.1f} | {q(d['rust'])} | {q(d['blood'])} |")
bad = {w: sum(x["wrong"] + x["broken"] for x in rows if x["proxy"] == w) for w in ("rust", "blood")}
out += ["", f"{len(rows) // max(1, len(g)) // 2} runs for each number. {sum(x['good'] for x in rows):,} answers were read; wrong or missing: {bad['rust']} of Rust, {bad['blood']} of Blood.", ""]
if start and hold:
    out += ["## At rest", "", "| | Rust | Blood |", "|---|--:|--:|"]
    for label, k, src in [("Program, MB", "program_mb", start), ("From start to the first answer, ms", "start_ms", start), ("Memory at rest, MB", "idle_rss_mb", start), ("of that its own, not the program file", "idle_anon_mb", start), ("Processor at rest, %", "idle_cpu_percent", start), ("Threads", "threads", start), ("Memory after the load, MB", "before_mb", hold), ("with 2,000 visitors who wait, MB", "held_mb", hold)]:
        out.append(f"| {label} | {src['rust'][k]:,.4g} | {src['blood'][k]:,.4g} |")
note = os.path.join(os.path.dirname(__file__), "notes.md")
if os.path.exists(note): out += ["", open(note).read().strip()]
os.makedirs(f"{ROOT}/docs", exist_ok=True); open(f"{ROOT}/docs/performance.md", "w").write("\n".join(out) + "\n")
json.dump({"rows": rows, "hold": hold, "start": start}, open(f"{ROOT}/target/performance.json", "w"))
print("\n".join(out))
if sum(bad.values()): sys.exit("answers were wrong or missing")
