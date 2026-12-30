"""Inside the box: certificates of an authority, from the first question to the renewal. Ends with 1 when one thing is wrong."""
import concurrent.futures, hashlib, json, os, pathlib, socket, ssl, subprocess, sys, time

HOME = pathlib.Path.home()
ROUTER = f"{HOME}/hero/var/sockets/local/hero_router/rpc.sock"
KEPT = HOME / "hero/var/blood_proxy/certificates"
bad = 0


def say(ok, what, more=""):
    global bad
    bad += not ok
    print("ok   " if ok else "WRONG", what, "" if ok else more, flush=True)
    return ok


def curl(*a):
    return subprocess.run(["curl", "-sS", "-m", "20", *a], capture_output=True)


def rpc(method, params):
    r = curl("--unix-socket", ROUTER, "http://x/local/blood_proxy/api/proxy/rpc", "-H", "content-type: application/json", "-d", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}))
    return json.loads(r.stdout)


def certs():
    return {c["domain"]: c for c in rpc("certificate_list", {})["result"]}


def until(what, f, seconds=60):
    end = time.time() + seconds
    while time.time() < end:
        got = f()
        if got:
            return say(True, what)
        time.sleep(0.5)
    return say(False, what, json.dumps(certs()))


def door(name, **more):
    r = rpc("domain_add", {"params": {"domain": name, "target_type": "http", "target": "http://127.0.0.1:8090", **more}})
    return r["result"]["sid"]


def shake(name, roots, version=None):
    """The certificate that a visitor gets for this name, or None. Checked against the roots."""
    c = ssl.create_default_context(cadata=roots) if roots else ssl._create_unverified_context()
    if version:
        c.maximum_version = version
    try:
        with socket.create_connection(("127.0.0.1", 443), 10) as s, c.wrap_socket(s, server_hostname=name) as t:
            return ssl.DER_cert_to_PEM_cert(t.getpeercert(True)), t.version()
    except (OSError, ssl.SSLError):
        return None


state = lambda n: certs().get(n, {}).get("state")
error = lambda n: certs().get(n, {}).get("error") or ""

r = rpc("listener_add", {"params": {"address": "[::]:443", "tls": "acme", "tls_terminated_upstream": True}})
say("exclude each other" in json.dumps(r), "tls and a front together are refused", r)
l = rpc("listener_add", {"params": {"address": "[::]:443", "tls": "acme"}})["result"]
say(rpc("listener_start", {"sid": l["sid"]}).get("result") is True, "a listener with tls opens") or sys.exit(1)
sid = door("books.hero-test.org")
door("wiki.hero-test.org", enabled=False)
door("shut.hero-test.org", auth_mode="deny")
until("without port 80 it waits, and says why", lambda: "port 80" in error("books.hero-test.org") and state("books.hero-test.org") == "waiting", 20)
say(shake("books.hero-test.org", None) is None, "no certificate, no handshake")
say(set(certs()) == {"books.hero-test.org"}, "only open doors with a public name", certs())
l80 = rpc("listener_add", {"params": {"address": "[::]:80"}})["result"]
say(rpc("listener_start", {"sid": l80["sid"]}).get("result") is True, "a listener on port 80 opens")
door("*", target_type="redirect", target="https://books.hero-test.org/")
door("gone.hero-test.org", target_type="redirect", target="https://books.hero-test.org/")
door("refused.hero-test.org")
door("nowhere.hero-test.org")
until("the first is active", lambda: state("books.hero-test.org") == "active", 100) or sys.exit(1)
until("a second name has its own", lambda: state("gone.hero-test.org") == "active")
until("a name that the authority refuses fails, and says why", lambda: state("refused.hero-test.org") == "failed" and error("refused.hero-test.org"))
say("DNS" in error("nowhere.hero-test.org") and state("nowhere.hero-test.org") == "waiting", "a name without DNS waits", certs())
print("     the refusal reads:", error("refused.hero-test.org"))

roots = curl("-k", "https://localhost:15000/roots/0").stdout.decode()
pathlib.Path(HOME / "roots.pem").write_text(roots)
web = ["--cacert", str(HOME / "roots.pem")]
first = shake("books.hero-test.org", roots)
say(first is not None and first[1] == "TLSv1.3", "a browser trusts it", first)
say(shake("wiki.hero-test.org", None) is None, "a name without a certificate is refused")
r = json.loads(curl(*web, "https://books.hero-test.org/there?x=1", "-H", "x-forwarded-proto: http", "-H", "x-forwarded-for: 9.9.9.9").stdout or "{}")
h = dict(r.get("headers", []))
say(r.get("path") == "/there?x=1" and h.get("x-forwarded-proto") == "https" and "9.9.9.9" not in json.dumps(h), "the service hears https, and the real visitor", r)
r = curl("-o", "/dev/null", "-w", "%{http_code} %{redirect_url}", "http://books.hero-test.org/.well-known/acme-challenge/unknown").stdout.decode()
say(r.startswith("200"), "a proof that is not ours goes to the door", r)

up = os.urandom(6_000_000)
(HOME / "up.bin").write_bytes(up)
r = json.loads(curl(*web, "https://books.hero-test.org/x", "--data-binary", f"@{HOME}/up.bin", "-H", "expect:").stdout or "{}")
say(r.get("length") == len(up) and r.get("sha") == hashlib.sha1(up).hexdigest(), "6 MB up, the same bytes", r)


def down(_):
    return hashlib.sha1(curl(*web, "https://books.hero-test.org/bytes?3000000").stdout).hexdigest()


want = hashlib.sha1(b"y" * 3_000_000).hexdigest()
with concurrent.futures.ThreadPoolExecutor(24) as pool:
    got = list(pool.map(down, range(96)))
say(all(g == want for g in got), "96 times 3 MB down, 24 at once", f"{sum(g != want for g in got)} differ")
r = curl(*web, "https://books.hero-test.org/chunks").stdout
say(r.count(b"part") == 5, "an answer in pieces", r)
r = curl(*web, "https://books.hero-test.org/broken")
say(r.returncode != 0, "an answer that breaks off is seen as broken", r.returncode)
r = curl(*web, "--http1.1", "-m", "3", "-i", "-N", "https://books.hero-test.org/ws", "-H", "connection: upgrade", "-H", "upgrade: websocket", "-H", "sec-websocket-version: 13", "-H", "sec-websocket-key: dGhlIHNhbXBsZSBub25jZQ==").stdout
say(b"101" in r[:20] and b"s3pPLMBiTxaQ9kYGzzhZRbK+xOo=" in r, "a WebSocket opens", r[:200])

silent = [socket.create_connection(("127.0.0.1", 443)) for _ in range(300)]
t = time.time()
say(shake("books.hero-test.org", roots) is not None and time.time() - t < 2, "300 that say nothing hold nobody up")
silent[0].settimeout(15)
say(silent[0].recv(10) == b"" and time.time() - t < 14, "and are sent away after 10 seconds")
for s in silent:
    s.close()
for junk in [b"GET / HTTP/1.1\r\n\r\n", b"\x16\x03\x01\xff\xff" + os.urandom(300), os.urandom(5000)]:
    with socket.create_connection(("127.0.0.1", 443)) as s:
        s.sendall(junk)
say(shake("books.hero-test.org", roots) is not None, "nonsense does no harm")
say(shake("books.hero-test.org", None, ssl.TLSVersion.TLSv1_2) is None, "TLS 1.2 is refused, as the manual says")

modes = {str(p.relative_to(KEPT)): oct(p.stat().st_mode & 0o777) for p in [KEPT, *KEPT.rglob("*")]}
say(all(m == ("0o700" if (KEPT / p).is_dir() else "0o600") for p, m in modes.items()), "only this user can read the keys", modes)
key, chain = KEPT / "production/books.hero-test.org/key.pem", KEPT / "production/books.hero-test.org/chain.pem"
a = subprocess.run(["openssl", "pkey", "-in", key, "-pubout"], capture_output=True).stdout
b = subprocess.run(["openssl", "x509", "-in", chain, "-noout", "-pubkey"], capture_output=True).stdout
say(a and a == b, "openssl reads both files, and they fit")

now = shake("books.hero-test.org", roots)
until("it is renewed by itself before its end", lambda: (n := shake("books.hero-test.org", roots)) and now and n[0] != now[0], 60)
subprocess.run(["hero_proc", "-q", "service", "stop", "pebble"], capture_output=True)
before = shake("books.hero-test.org", roots)
subprocess.run(["hero_proc", "-q", "service", "restart", "hproxy"], capture_output=True)
t = time.time()
while time.time() - t < 20 and not (before and shake("books.hero-test.org", roots) == before):
    time.sleep(0.05)
say(time.time() - t < 1.5, "after a restart it is there at once, from the disk", f"{time.time() - t:.1f} s")
until("without the authority the renewal fails, and the certificate stays in use", lambda: state("books.hero-test.org") == "active" and error("books.hero-test.org"), 40)
rpc("domain_remove", {"sid": sid})
until("it goes with its door", lambda: "books.hero-test.org" not in certs() and shake("books.hero-test.org", None) is None, 15)
print(f"{bad} wrong")
sys.exit(bad > 0)
