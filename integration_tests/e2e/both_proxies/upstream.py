#!/usr/bin/env python3
"""A web server that says what it was asked, for tests of a proxy: upstream.py PORT."""
import base64, hashlib, json, socketserver, sys, time
from http.server import BaseHTTPRequestHandler


class Echo(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def body(self):
        if "chunked" in (self.headers.get("transfer-encoding") or ""):
            out = b""
            while n := int(self.rfile.readline().split(b";")[0], 16):
                out += self.rfile.read(n)
                self.rfile.readline()
            self.rfile.readline()
            return out
        return self.rfile.read(int(self.headers.get("content-length") or 0))

    def answer(self):
        path = self.path.split("?")[0]
        if self.headers.get("upgrade", "").lower() == "websocket":
            return self.echo_ws()
        body = self.body()
        if path.endswith("/chunks"):
            self.send_response(200)
            self.send_header("transfer-encoding", "chunked")
            self.send_header("content-type", "text/plain")
            self.end_headers()
            for i in range(5):
                self.wfile.write(b"6\r\npart%d\n\r\n" % i)
                time.sleep(0.02)
            return self.wfile.write(b"0\r\n\r\n")
        if path.endswith("/broken"):
            self.send_response(200)
            self.send_header("content-length", "100")
            self.end_headers()
            self.wfile.write(b"half")
            self.close_connection = True
            return
        if path.endswith("/status"):
            code = int(self.path.split("?")[1])
            self.send_response(code)
            if code not in (204, 304):
                self.send_header("content-length", "2")
            self.end_headers()
            if code not in (204, 304) and self.command != "HEAD":
                self.wfile.write(b"ok")
            return
        if path.endswith("/bytes"):
            out, kind = b"y" * int(self.path.split("?")[1]), "application/octet-stream"
        else:
            seen = sorted([k.lower(), v] for k, v in self.headers.items())
            out, kind = json.dumps({"method": self.command, "path": self.path, "headers": seen, "length": len(body), "sha": hashlib.sha1(body).hexdigest()}).encode(), "application/json"
        self.send_response(200)
        self.send_header("content-type", kind)
        self.send_header("content-length", str(len(out)))
        self.send_header("set-cookie", "a=1")
        self.send_header("set-cookie", "b=2")
        self.send_header("x-hero-person", "somebody")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(out)

    def echo_ws(self):
        key = self.headers["sec-websocket-key"] + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
        self.send_response(101)
        self.send_header("upgrade", "websocket")
        self.send_header("connection", "Upgrade")
        self.send_header("sec-websocket-accept", base64.b64encode(hashlib.sha1(key.encode()).digest()).decode())
        self.end_headers()
        while data := self.connection.recv(65536):
            self.connection.sendall(data)
        self.close_connection = True

    do_GET = do_POST = do_PUT = do_HEAD = do_DELETE = do_OPTIONS = do_PATCH = answer


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 1024


Server(("127.0.0.1", int(sys.argv[1])), Echo).serve_forever()
