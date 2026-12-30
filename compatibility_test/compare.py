#!/usr/bin/env python3
"""The same requests to hero_proxy (Rust) and blood_proxy, and what differs in the answers.

Only requests that change nothing, to doors that both have from the first start. Which differences are meant is in
MEANT, each with its reason; any other is an error.

    compare.py http://127.0.0.1:8080 http://127.0.0.1:8081 [box]
"""
import gzip, http.client, json, sys, urllib.parse

DOORS = ["admin", "admin0", "api", "business", "code", "code0", "components", "db", "geomind", "office", "planner0", "router", "router0", "ui", "vast", "voice_provider0", "nope"]
PATHS = ["/", "/index.html", "/a/../b", "/local/hero_router/ui/", "/local/hero_proc/api/proc/openrpc.json", "/hero_proc/api/proc/openrpc.json", "/local/none/ui/", "/health", "/.well-known/hero/doors.json"]
ODD = [
    ("GET", "/%2e%2e/x", {}), ("GET", "/a%2fb", {}), ("GET", "/a//b", {}), ("GET", "/a%00b", {}), ("GET", "/a%zz", {}), ("HEAD", "/", {}), ("OPTIONS", "/", {}),
    ("GET", "/", {"Accept": "text/html"}), ("GET", "/", {"X-Vid": "3"}), ("GET", "/local/hero_proc/api/proc/openrpc.json", {"Origin": "http://admin.localhost"}),
    ("OPTIONS", "/local/hero_proc/api/proc/rpc", {"Origin": "http://admin.localhost", "Access-Control-Request-Method": "POST"}),
    ("GET", "/local/hero_proc/api/proc/openrpc.json", {"Origin": "http://evil.example"}), ("GET", "/", {"X-Hero-Person": "me", "X-Forwarded-For": "1.2.3.4"}),
]
LOOK = ["location", "content-type", "x-hero-error", "access-control-allow-origin", "access-control-allow-credentials", "vary", "allow", "cache-control", "content-range", "accept-ranges", "last-modified", "content-encoding", "set-cookie", "x-hero-person", "x-one", "x-two"]
# (what differs, a test on the two values, the reason)
MEANT = [
    ("vary", lambda a, b: "accept-encoding" in (a or "") , "Rust says it of every answer, blood_proxy only of text, which is all that gets smaller"),
    ("cache-control", lambda a, b: a is None and b == "no-store", "a door can be moved: no browser may remember where it led"),
    ("allow", lambda a, b: (a or "").replace(" ", "") == (b or "").replace(" ", ""), "a space"),
    ("behind only 2", lambda a, b: a == ("connection", "close"), "one connection for each request to a service"),
    ("behind only 1", lambda a, b: a[0] in ("te", "keep-alive", "x-gone", "connection"), "headers of one connection do not go on"),
    ("behind only 1", lambda a, b: "_" in a[0], "x_hero_person is read as x-hero-person by many servers"),
    ("behind path", lambda a, b: b == "/base" + a, "Rust forgets the path in the URL of a door that strips a prefix"),
    ("status", lambda a, b: (a, b) in ((405, 200), (405, 404), (405, 303)), "the web framework of Rust takes only GET at /, also where a door leads elsewhere"),
    ("status", lambda a, b: (a, b) == (416, 200), "a range that cannot be read is ignored, as the standard says"),
    ("content-range", lambda a, b: b is None, "the same"),
    ("content-encoding", lambda a, b: a == "gzip" and b is None, "not worth it below 860 bytes"),
    ("content-encoding", lambda a, b: a == "br", "packed on the way with gzip only"),
]
# In the box of integration_tests/e2e/both_proxies there are more doors, and a web server behind them that says what it was asked.
FORM = {"Content-Type": "text/plain"}
BOX = [
    ("GET", "up", "/x/y?q=1&r=%20", {}), ("HEAD", "up", "/x", {}), ("DELETE", "up", "/x", {}), ("OPTIONS", "up", "/x", {}), ("PATCH", "up", "/x", FORM, b"abc"),
    ("POST", "up", "/x", FORM, b"hello"), ("POST", "up", "/x", FORM, b"z" * 300000), ("PUT", "up", "/x", FORM, [b"one", b"two" * 50000]), ("POST", "up", "/x", FORM, b""),
    ("GET", "up", "/x", {"X-Hero-Person": "me", "X-Hero-Lang": "nl", "X-Vid": "4", "X-Proxy-User": "u", "X-Forwarded-For": "1.2.3.4", "X-Forwarded-Proto": "https", "X-Real-Ip": "9.9.9.9", "Forwarded": "for=1", "X-Forwarded-Prefix": "/p", "Cookie": "a=b", "Authorization": "Bearer t"}),
    ("GET", "up", "/x", {"Connection": "close, x-gone", "X-Gone": "1", "Keep-Alive": "5", "TE": "trailers"}), ("GET", "up", "/x", {"X-Hero_Person": "me", "X_Hero_Person": "me"}),
    ("GET", "up", "/chunks", {}), ("GET", "up", "/bytes?100000", {}), ("GET", "up", "/bytes?0", {}), ("GET", "up", "/a/../b", {}), ("GET", "up", "/a%2Fb/%C3%A9", {}), ("GET", "up", "//a", {}),
    *[("GET", "up", f"/status?{n}", {}) for n in (204, 301, 304, 400, 404, 500, 503)], ("GET", "up", "/x", {"Accept-Encoding": "gzip"}), ("GET", "up", "/x", {"Accept-Encoding": "gzip, br", "Accept": "text/html"}),
    ("GET", "strip", "/in/a", {}), ("GET", "strip", "/in", {}), ("GET", "strip", "/inside", {}), ("GET", "strip", "/", {}), ("GET", "strip", "/in/?q", {}),
    ("GET", "deny", "/", {}), ("GET", "deny", "/health", {}), ("GET", "down", "/", {}), ("GET", "down", "/", {"Accept": "text/html"}), ("GET", "down", "/x.js", {}),
    ("GET", "head", "/x", {}), ("GET", "go", "/", {}), ("GET", "go", "/deep?x=1", {}), ("POST", "go", "/", FORM, b"x"), ("GET", "sock", "/local/hero_router/ui/", {}), ("GET", "sock", "/health", {}), ("GET", "sock", "/local/hero_proc/api/system/openrpc.json", {}), ("GET", "tls", "/", {}),
    ("GET", "some", "/hero_proc/api/system/openrpc.json", {}), ("GET", "some", "/local/hero_foundry/api/vfs/openrpc.json", {}), ("GET", "some", "/", {}),
    *[("POST", "calls", "/hero_proc/api/system/rpc", {"Content-Type": "application/json"}, b) for b in (b'{"jsonrpc":"2.0","id":1,"method":"ping","params":{}}', b'{"jsonrpc":"2.0","id":1,"method":"system_status","params":{}}', b'[{"jsonrpc":"2.0","id":1,"method":"ping"}]', b"nonsense", b"")],
    ("GET", "calls", "/hero_proc/api/system/openrpc.json", {}), ("POST", "calls", "/hero_proc/api/jobs/rpc", {}, b'{"jsonrpc":"2.0","id":1,"method":"ping","params":{}}'),
    *[("GET", "dir", p, {}) for p in ("/", "/index.html", "/sub", "/sub/", "/sub/a%20b.txt", "/none", "/.hidden", "/out", "/x.css", "/big.bin", "/%2e%2e/x", "/numbers.txt", "/numbers.txt/", "/sub/..%2fx.css")],
    ("HEAD", "dir", "/numbers.txt", {}), ("POST", "dir", "/", {}, b"x"), ("POST", "dir", "/sub/", {}, b"x"), ("OPTIONS", "dir", "/x.css", {}), ("GET", "plain", "/", {}), ("GET", "plain", "/a%20b.txt", {}),
    *[("GET", "dir", "/numbers.txt", {"Range": r}) for r in ("bytes=0-9", "bytes=-5", "bytes=108890-", "bytes=999999-", "bytes=5-2", "bytes=0-1,4-5", "lines=1")],
    ("GET", "dir", "/x.css", {"If-Modified-Since": "Fri, 02 Jan 2026 03:04:05 GMT"}), ("GET", "dir", "/x.css", {"If-Modified-Since": "Thu, 01 Jan 2026 03:04:05 GMT"}), ("GET", "dir", "/x.css", {"If-Unmodified-Since": "Thu, 01 Jan 2026 03:04:05 GMT"}),
    ("GET", "dir", "/numbers.txt", {"Accept-Encoding": "gzip"}),
]


def ask(base, method, host, path, headers, body=None):
    u = urllib.parse.urlsplit(base)
    c = http.client.HTTPConnection(u.hostname, u.port, timeout=10)
    try:
        c.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
        c.putheader("Host", host)
        for k, v in headers.items():
            c.putheader(k, v)
        if isinstance(body, list):
            c.putheader("Transfer-Encoding", "chunked")
            c.endheaders(iter(body), encode_chunked=True)
        elif body is not None:
            c.putheader("Content-Length", str(len(body)))
            c.endheaders(body)
        else:
            c.endheaders()
        r = c.getresponse()
        got = r.read()
        if r.getheader("content-encoding") == "gzip":
            got = gzip.decompress(got)
        return {"status": r.status, "body": got, **{k: r.getheader(k) for k in LOOK}}
    except Exception as e:
        return {"status": type(e).__name__, "body": b"", **{k: None for k in LOOK}}
    finally:
        c.close()


def echoes(a, b):
    """What the web server behind them saw, when both answers are of that kind."""
    try:
        x, y = json.loads(a), json.loads(b)
        if "sha" not in x or "sha" not in y:
            return None
    except (ValueError, TypeError):
        return None
    out = [(f"behind {k}", x[k], y[k]) for k in ("method", "path", "length", "sha") if x[k] != y[k]]
    m, n = [tuple(h) for h in x["headers"]], [tuple(h) for h in y["headers"]]
    return out + [("behind only 1", h, None) for h in m if h not in n] + [("behind only 2", h, None) for h in n if h not in m]


def same_kind(a, b):
    """The same JSON in another order, or a page of our own: its look is ours, the status and headers are compared."""
    try:
        x, y = json.loads(a), json.loads(b)
        for v in (x, y):
            if isinstance(v, dict):
                for k in ("version", "commit", "owner_context", "service", "info", "reason", "request", "timestamp", "components", "methods"):
                    v.pop(k, None)
                if "doors" in v:
                    v["doors"] = [d for d in v["doors"] if d["domain"] != "proxy.localhost"]
        return x == y
    except ValueError:
        return b"<!doctype html" in a[:20].lower() and b"<!doctype html" in b[:20].lower()


def main(one, two, box=None):
    todo = [("GET", f"{d}.localhost", p, {}) for d in DOORS for p in PATHS]
    todo += [(m, f"{d}.localhost", p, h) for d in ["admin", "admin0", "api", "code"] for (m, p, h) in ODD]
    todo += [(m, h, p, {}) for h in ["localhost", "127.0.0.1", "example.com"] for m, p in [("GET", "/"), ("GET", "/home"), ("GET", "/openrpc.json"), ("GET", "/_ping"), ("GET", "/local/hero_router/ui/")]]
    todo = [(*x, None) for x in todo]
    if box:
        todo += [(x[0], f"{x[1]}.localhost", x[2], x[3], x[4] if len(x) > 4 else None) for x in BOX]
    bad = 0
    for method, host, path, headers, sent in todo:
        a, b = ask(one, method, host, path, headers, sent), ask(two, method, host, path, headers, sent)
        if a["content-encoding"] == "br" != b["content-encoding"]:
            a["body"] = b["body"]
        diff = [(k, a[k], b[k]) for k in ["status"] + LOOK if a[k] != b[k]]
        seen = echoes(a["body"], b["body"])
        if seen is not None:
            diff += seen
        ours = b["body"] and same_kind(a["body"], b["body"])
        meant = [k for k, x, y in diff if any(m[0] == k and m[1](x, y) for m in MEANT)]
        # Another status is another answer: then there is nothing more to compare.
        diff = [] if "status" in meant else [f"{k}: {x!r} | {y!r}" for k, x, y in diff if k not in meant]
        if a["body"] != b["body"] and seen is None and not ours and "status" not in meant:
            diff.append(f"body: {len(a['body'])} | {len(b['body'])} bytes  {a['body'][:70]!r} | {b['body'][:70]!r}")
        if diff:
            bad += 1
            print(f"{method} {host}{path} {headers or ''}\n    " + "\n    ".join(diff))
    print(f"{len(todo)} requests, {bad} differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
