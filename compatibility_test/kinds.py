#!/usr/bin/env python3
"""The doors that need more than a request and an answer, tried on both proxies in the box: WebSockets, calls over a
WebSocket, services that answer pages themselves, and file systems. Prints what each says; `differs` is an error.

    kinds.py http://127.0.0.1:8080 http://127.0.0.1:8081
"""
import base64, hashlib, http.client, json, os, socket, struct, sys, urllib.parse


class Ws:
    def __init__(self, base, host, path="/", origin=None):
        u = urllib.parse.urlsplit(base)
        self.s = socket.create_connection((u.hostname, u.port), 10)
        key = base64.b64encode(os.urandom(16)).decode()
        head = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: Upgrade\r\nUpgrade: websocket\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: {key}\r\n"
        self.s.sendall((head + (f"Origin: {origin}\r\n" if origin else "") + "\r\n").encode())
        self.buf = b""
        while b"\r\n\r\n" not in self.buf:
            got = self.s.recv(4096)
            if not got:
                break
            self.buf += got
        head, _, self.buf = self.buf.partition(b"\r\n\r\n")
        self.status = int(head.split(b" ")[1]) if head else 0
        want = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
        self.good = self.status == 101 and want in head

    def send(self, data, op=1, fin=True):
        data = data if isinstance(data, bytes) else data.encode()
        n = len(data)
        size = bytes([128 | n]) if n < 126 else bytes([254]) + struct.pack(">H", n) if n < 65536 else bytes([255]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        self.s.sendall(bytes([(128 if fin else 0) | op]) + size + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def take(self, n):
        while len(self.buf) < n:
            got = self.s.recv(65536)
            if not got:
                raise EOFError
            self.buf += got
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self):
        a, b = self.take(2)
        n = b & 127
        n = struct.unpack(">H", self.take(2))[0] if n == 126 else struct.unpack(">Q", self.take(8))[0] if n == 127 else n
        mask = self.take(4) if b & 128 else b"\0\0\0\0"
        return a & 15, bytes(x ^ mask[i % 4] for i, x in enumerate(self.take(n)))

    def call(self, text):
        self.send(text if isinstance(text, (str, bytes)) else json.dumps(text))
        op, data = self.recv()
        try:
            return op, json.loads(data)
        except ValueError:
            return op, data[:80]


def get(base, host, path, method="GET", headers={}, body=None):
    u = urllib.parse.urlsplit(base)
    c = http.client.HTTPConnection(u.hostname, u.port, timeout=20)
    c.request(method, path, body, {"Host": host, **headers})
    r = c.getresponse()
    data = r.read()
    return r.status, r.getheader("content-type"), r.getheader("content-range"), r.getheader("etag") is not None, len(data), hashlib.sha1(data).hexdigest()[:8]


def rpc(service, method, params, domain="proxy"):
    s = socket.socket(socket.AF_UNIX)
    s.connect(os.path.expanduser("~/hero/var/sockets/local/hero_router/rpc.sock"))
    c = http.client.HTTPConnection("x")
    c.sock = s
    c.request("POST", f"/local/{service}/api/{domain}/rpc", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), {"Content-Type": "application/json"})
    return json.loads(c.getresponse().read())


def meant(x, y):
    """Differences that are on purpose: see docs, "What differs from the Rust one"."""
    if x == y:
        return True
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y) == 6 and isinstance(x[0], int):
        if x[0] == 405 and x[4] == 0:
            return True  # the web framework of Rust takes only GET at /, and says nothing with it
        if x[0] == 404 and y[0] == 405:
            return True  # writing where nothing is: we say first that nothing can be written here
        return x[:4] == y[:4] and x[1] in ("application/json", "application/xml; charset=utf-8", "text/html; charset=utf-8") and x[0] in (200, 207)  # the same list, in our order and without the locks nobody can take
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y) == 4:
        x, y = (json.loads(v[3]) if isinstance(v[3], bytes) and v[3][:1] == b"{" else v[3] for v in (x, y))
        if isinstance(x, dict) and isinstance(y, dict) and "error" in x and "error" in y:
            return x["id"] == y["id"] and x["error"]["code"] == y["error"]["code"]  # the words are ours
        return x == y
    return x in ("EOFError", "BrokenPipeError", "ConnectionResetError") and (y == 8 or isinstance(y, tuple) and y[0] in (405, 413))  # we say why before we close


def tunnel(base):
    w = Ws(base, "up.localhost", "/ws")
    out = [w.status, w.good]
    for data in ("hello", b"\0" * 70000):
        w.send(data, 1 if isinstance(data, str) else 2)
        op, got = w.recv()
        out.append((op, got == (data if isinstance(data, bytes) else data.encode())))
    return out


CALL = {"jsonrpc": "2.0", "id": 7, "method": "books.book_list", "params": {"filter": {}}}


def step(f):
    try:
        return f()
    except (OSError, EOFError, http.client.HTTPException) as e:
        return type(e).__name__


def calls(base):
    """Each on a connection of its own: one that is closed does not hide the next."""
    def one(*messages):
        w = Ws(base, "talk.localhost")
        for m in messages[:-1]:
            w.send(*m)
        op, data = w.call(messages[-1]) if not isinstance(messages[-1], tuple) else (w.send(*messages[-1]), w.recv())[1]
        return w.status, w.good, op, data
    asked = [CALL, "nonsense", "[]", {"id": 1}, {"id": 2, "method": "sites.site_list"}, {"id": 3, "method": "books.book_list", "params": []}, {"id": 4, "method": "unfollow", "params": {"follow": 9}},
             {"id": 5, "method": "follow", "params": {"method": "books.book_list"}}, {"id": "t", "method": "http.nope"}, {"id": 6, "method": "http.http_request", "params": {"req": {}}},
             {"id": 8, "method": "follow", "params": {"method": "http.http_follow", "params": {}}}, {"id": 10, "method": "follow", "params": {"method": "http.http_follow", "params": {"follow": "nope"}}}]
    out = [step(lambda: one(x)) for x in asked]
    out.append(step(lambda: one((b"\1\2", 2))))
    out.append(step(lambda: one(('{"id":9,"meth', 1, False), ('od":"x"}', 0))))
    out.append(step(lambda: one(("are you there", 9))))
    out.append(step(lambda: one((b"\x03\xe8", 8))[2]))
    out.append(step(lambda: one((b"x" * 1100000, 1))[2]))
    return out


def strangers(base):
    return [Ws(base, "talk.localhost", origin=o).status for o in ("http://talk.localhost", "https://evil.example", "null")]


def pages(base):
    out = [step(lambda: get(base, "pub.localhost", p)) for p in ("/", "/none", "/a%20b?x=1")]
    out += [step(lambda: get(base, "pub.localhost", "/", m)) for m in ("HEAD", "POST", "OPTIONS")]
    return out + [step(lambda: get(base, "pub.localhost", "/", "POST", body=b"z" * n)) for n in (10, 1048576, 3000000)] + [get(base, "gone.localhost", "/")[0]]


def drive(base):
    out = [step(lambda: get(base, "files.localhost", p, m, h)) for m, p, h in (
        ("GET", "/", {}), ("GET", "/", {"Accept": "application/json"}), ("GET", "/none/", {}), ("OPTIONS", "/", {}), ("PROPFIND", "/", {"Depth": "0"}), ("PROPFIND", "/", {"Depth": "1"}), ("PROPFIND", "/", {}), ("PUT", "/x", {}), ("DELETE", "/x", {}), ("GET", "/%2e%2e/", {}))]
    for f in FILES:
        out += [step(lambda: get(base, "files.localhost", f"/{f}", m, h)) for m, h in (("GET", {}), ("HEAD", {}), ("GET", {"Range": "bytes=2-5"}), ("GET", {"Range": "bytes=99999999-"}), ("PROPFIND", {"Depth": "0"}))]
    return out


FILES = []


def fill():
    """Two small files, one with a space and an accent, and one above what goes in one answer."""
    made = rpc("hero_foundry", "server_create_repository", {"req": {"name": "test_files"}}, "server")
    if "error" in made:
        sys.exit(f"no store to test with: {made['error']['message']}")
    # A visitor is nobody: without this there is nothing to see, and both say 404.
    if "error" in (got := rpc("hero_foundry", "repo_access_set", {"req": {"repo_name": "test_files", "public_read": True, "listable": True}}, "repo")):
        sys.exit(f"the store is not public: {got['error']['message']}")
    store = "test_files"
    for path, data in (("a.txt", b"hello files\n" * 20), ("d \u00e9.html", b"<p>x</p>"), ("many.bin", bytes(range(256)) * 3000)):
        got = rpc("hero_foundry", "file_put", {"req": {"vfs": store, "path": path, "data": list(data), "check": {}}}, "vfs")
        if "error" in got:
            sys.exit(f"{path}: {got['error']['message']}")
        FILES.append(urllib.parse.quote(f"{store}/{path}"))
    FILES.extend([urllib.parse.quote(store), urllib.parse.quote(store) + "/", urllib.parse.quote(store) + "/none.txt"])


def files_are_there(base):
    """The rest of `drive` says nothing when all of it is 404."""
    return [get(base, "files.localhost", f"/{f}", "GET", {})[0] for f in FILES[:3]]


def main(one, two):
    doors = [
        {"domain": "talk.localhost", "target_type": "http_rpc", "target": "blood_publisher", "allowed_methods": "blood_publisher.books.*,blood_publisher.http.*"},
        {"domain": "pub.localhost", "target_type": "http_rpc", "target": "blood_publisher"},
        {"domain": "files.localhost", "target_type": "vfs", "target": "hero_foundry"},
        {"domain": "x1.localhost", "target_type": "vfs", "target": "hero_foundry", "browse": True}, {"domain": "x2.localhost", "target_type": "http_rpc", "target": "blood_publisher", "allowed_methods": "other.x.y"},
        {"domain": "bad.localhost", "target_type": "vfs", "target": "blood_publisher"}, {"domain": "gone.localhost", "target_type": "http_rpc", "target": "no_such_service"},
        {"domain": "up.localhost", "target_type": "http", "target": "http://x"}, {"domain": "p.example.com", "target_type": "socket", "target": "local/hero_router/rpc.sock"},
        {"domain": "r.localhost", "target_type": "redirect", "target": "/in"}, {"domain": "h.localhost", "target_type": "http", "target": "http://x", "response_headers": "Set-Cookie: a"}, 
    ]
    fill()
    bad = 0

    def show(name, a, b):
        nonlocal bad
        same = len(a) == len(b) and all(meant(x, y) for x, y in zip(a, b)) if isinstance(a, list) and isinstance(b, list) else a == b
        print(f"{'same   ' if same else 'differs'} {name}")
        if not same:
            bad += 1
            for x, y in zip(a, b) if isinstance(a, list) else [(a, b)]:
                if not meant(x, y):
                    print(f"    {str(x)[:300]}\n    {str(y)[:300]}")

    for d in doors:
        a, b = (rpc(s, "domain_add", {"params": d}) for s in ("hero_proxy", "blood_proxy"))
        x, y = ("error" in r and r["error"]["code"] for r in (a, b))
        show(f"door {d['domain']}: {'made' if not x else a['error']['message'][:120]}", x, y)
        if x and y and a["error"]["message"] != b["error"]["message"]:
            print(f"        {b['error']['message'][:200]}")
    for f in (tunnel, calls, strangers, pages, drive):
        got = []
        for base in (one, two):
            try:
                got.append(f(base))
            except Exception as e:
                got.append(f"{type(e).__name__}: {e}")
        show(f.__name__, *got)
    for base in (one, two):
        show(f"files are served by {base}", files_are_there(base), [200, 200, 200])
    print(f"{bad} differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
