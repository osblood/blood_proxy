/* Load on a proxy, and a web server to put behind it: the same for both proxies, so what differs is the proxy.
 *
 *   load serve PORT SOCKET          answers GET /N with N bytes of text and /bN with N bytes that are no text; reads any body
 *   load run HOST PATH CONNS SECONDS PORT [close] [gzip] [post=N] [want=STATUS]
 *   load hold HOST CONNS SECONDS PORT          connections that asked once and then stay open
 *
 * Each connection of `run` sends its next request when it has the whole answer. An answer with another status, or whose
 * length is not what the head says, is counted as wrong. Prints one line of JSON.
 * cc -O2 -pthread load.c -o load */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/tcp.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/epoll.h>
#include <sys/resource.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/uio.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

static uint64_t now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000000000ull + t.tv_nsec; }

/* ── the web server: one loop for each of two threads, all in epoll ── */
#define MOST (4 << 20)
static char *text, *bytes;
typedef struct { int fd; char in[16384]; size_t have, skip; const char *out; size_t left; char head[300]; size_t hat, hlen; int close; } Peer;
static int listeners[2];

static int flush_peer(Peer *p) { /* 0 all sent, 1 later, -1 gone */
  while (p->hat < p->hlen || p->left) {
    struct iovec v[2]; struct msghdr m = {0}; int k = 0;
    if (p->hat < p->hlen) { v[k].iov_base = p->head + p->hat; v[k++].iov_len = p->hlen - p->hat; }
    if (p->left) { v[k].iov_base = (void *)p->out; v[k++].iov_len = p->left; }
    m.msg_iov = (void *)v; m.msg_iovlen = k;
    ssize_t n = sendmsg(p->fd, &m, MSG_NOSIGNAL);
    if (n < 0) return errno == EAGAIN ? 1 : -1;
    size_t h = p->hlen - p->hat; if ((size_t)n < h) { p->hat += n; continue; }
    p->hat = p->hlen; n -= h; p->out += n; p->left -= n;
  }
  return p->close ? -1 : 0;
}
static int serve_peer(Peer *p) {
  for (;;) {
    int f = flush_peer(p); if (f) return f;
    if (p->skip) { size_t s = p->skip < p->have ? p->skip : p->have; memmove(p->in, p->in + s, p->have - s); p->have -= s; p->skip -= s; }
    char *end = p->skip ? 0 : memmem(p->in, p->have, "\r\n\r\n", 4);
    if (end) {
      size_t used = end + 4 - p->in; *end = 0;
      char *cl = strcasestr(p->in, "\ncontent-length:"); p->skip = cl ? strtoul(cl + 16, 0, 10) : 0;
      char *path = strchr(p->in, ' '); path = path ? path + 2 : p->in; int raw = *path == 'b';
      size_t n = strtoul(path + raw, 0, 10); if (n > MOST) n = MOST;
      p->close = strcasestr(p->in, "\nconnection: close") != 0;
      p->hlen = snprintf(p->head, sizeof p->head, "HTTP/1.1 200 OK\r\ncontent-type: %s\r\ncontent-length: %zu\r\n%s\r\n", raw ? "application/octet-stream" : "text/plain", n, p->close ? "connection: close\r\n" : "");
      p->hat = 0; p->out = raw ? bytes : text; p->left = n;
      memmove(p->in, p->in + used, p->have - used); p->have -= used;
      if (p->skip) { /* the body first */ size_t s = p->skip < p->have ? p->skip : p->have; memmove(p->in, p->in + s, p->have - s); p->have -= s; p->skip -= s;
        while (p->skip) { ssize_t r = recv(p->fd, p->in, p->skip < sizeof p->in ? p->skip : sizeof p->in, 0); if (r == 0) return -1; if (r < 0) { if (errno != EAGAIN) return -1; usleep(20); continue; } p->skip -= r; } }
      continue;
    }
    if (p->have == sizeof p->in) return -1;
    ssize_t r = recv(p->fd, p->in + p->have, sizeof p->in - p->have, 0);
    if (r == 0) return -1;
    if (r < 0) return errno == EAGAIN ? 1 : -1;
    p->have += r;
  }
}
static void *serving(void *x) {
  int ep = epoll_create1(0); struct epoll_event e, all[256];
  for (int i = 0; i < 2; i++) { e.events = EPOLLIN | EPOLLEXCLUSIVE; e.data.u64 = i; epoll_ctl(ep, EPOLL_CTL_ADD, listeners[i], &e); }
  for (;;) {
    int n = epoll_wait(ep, all, 256, -1);
    for (int i = 0; i < n; i++) {
      if (all[i].data.u64 < 2) {
        int fd = accept4(listeners[all[i].data.u64], 0, 0, SOCK_NONBLOCK); if (fd < 0) continue;
        int one = 1; setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
        Peer *p = calloc(1, sizeof *p); p->fd = fd; e.events = EPOLLIN | EPOLLOUT | EPOLLET; e.data.ptr = p; epoll_ctl(ep, EPOLL_CTL_ADD, fd, &e); continue;
      }
      Peer *p = all[i].data.ptr; if (serve_peer(p) < 0) { close(p->fd); free(p); }
    }
  }
  return 0;
}
static int serve(int port, const char *path) {
  text = malloc(MOST); bytes = malloc(MOST); uint32_t r = 1;
  for (size_t i = 0; i < MOST; i++) { r = r * 1103515245 + 12345; bytes[i] = r >> 16; text[i] = "the quick brown fox jumps over a lazy dog\n"[(i + (r >> 28) / 14) % 42]; }
  struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port), .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
  struct sockaddr_un u = {.sun_family = AF_UNIX}; strncpy(u.sun_path, path, sizeof u.sun_path - 1); unlink(path);
  int one = 1; listeners[0] = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0); setsockopt(listeners[0], SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
  listeners[1] = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK, 0);
  if (bind(listeners[0], (void *)&a, sizeof a) || listen(listeners[0], 4096) || bind(listeners[1], (void *)&u, sizeof u) || listen(listeners[1], 4096)) { perror("serve"); return 1; }
  pthread_t t; pthread_create(&t, 0, serving, 0); serving(0); return 0;
}

/* ── the load ── */
static char *msg; static size_t msg_len; static uint64_t from, until; static int port, fresh, want = 200;
#define SLOTS 200000 /* of 10 us, so up to 2 s; the last one is all above */
typedef struct { uint64_t good, wrong, broken, bytes, worst; uint32_t *us; char sample[200]; } Out;

static int dial(void) {
  struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port), .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
  struct timeval tv = {20, 0}; int one = 1, fd = socket(AF_INET, SOCK_STREAM, 0);
  setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv); setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
  if (connect(fd, (void *)&a, sizeof a)) { close(fd); return -1; }
  return fd;
}
/* Reads one answer. 1 good, 0 wrong, -1 it broke off. Chunked ones too: how each proxy frames it is its own choice. */
static int answer(int fd, char *buf, size_t cap, uint64_t *got, char *sample) {
  size_t have = 0, body = 0, total = 0; int chunked = 0; size_t need = 0; char tail[8] = {0};
  for (;;) {
    ssize_t n = recv(fd, buf + (body ? 0 : have), cap - (body ? 0 : have) - 1, 0);
    if (n <= 0) return -1;
    if (!body) {
      have += n; buf[have] = 0; char *end = strstr(buf, "\r\n\r\n"); if (!end) { if (have + 1 >= cap) return -1; continue; }
      body = end + 4 - buf; *end = 0; char *cl = strcasestr(buf, "\ncontent-length:"); chunked = strcasestr(buf, "\ntransfer-encoding: chunked") != 0;
      if (!cl && !chunked) return -1;
      need = cl ? strtoul(cl + 16, 0, 10) : 0; total = have - body; if (chunked && total) { size_t k = total < 7 ? total : 7; memmove(tail, buf + have - k, k); }
    } else { total += n; if (chunked) { if (n >= 7) memcpy(tail, buf + n - 7, 7); else { memmove(tail, tail + n, 7 - n); memcpy(tail + 7 - n, buf, n); } } }
    if (chunked ? !memcmp(tail + 2, "0\r\n\r\n", 5) || (total == 5 && !memcmp(tail, "0\r\n\r\n", 5)) : total >= need) break;
  }
  *got += total; int status = atoi(buf + 9); (void)status;
  return total >= need;
}
static void *run(void *p) {
  Out *o = p; size_t cap = 262144; char *buf = malloc(cap); int fd = -1;
  while (now() < until) {
    uint64_t t = now();
    if (fd < 0 && (fd = dial()) < 0) { o->broken++; usleep(1000); continue; }
    size_t sent = 0; int ok = -1; char line[16] = {0};
    while (sent < msg_len) { ssize_t n = send(fd, msg + sent, msg_len - sent, MSG_NOSIGNAL); if (n <= 0) break; sent += n; }
    if (sent == msg_len) { ssize_t k; while ((k = recv(fd, line, 12, MSG_PEEK)) > 0 && k < 12) ; ok = answer(fd, buf, cap, &o->bytes, o->sample); }
    uint64_t d = now() - t;
    if (ok < 0) { if (t >= from) o->broken++; close(fd); fd = -1; continue; }
    if (atoi(line + 9) != want) { ok = 0; if (!*o->sample) snprintf(o->sample, sizeof o->sample, "status %d", atoi(line + 9)); }
    if (fresh) { close(fd); fd = -1; }
    if (t < from) continue; /* warming up */
    if (ok) o->good++; else o->wrong++;
    if (d > o->worst) o->worst = d;
    uint64_t s = d / 10000; o->us[s < SLOTS ? s : SLOTS - 1]++;
  }
  if (fd >= 0) close(fd);
  free(buf); return 0;
}
int main(int c, char **v) {
  struct rlimit r; getrlimit(RLIMIT_NOFILE, &r); r.rlim_cur = r.rlim_max; setrlimit(RLIMIT_NOFILE, &r);
  if (c == 4 && !strcmp(v[1], "serve")) return serve(atoi(v[2]), v[3]);
  if (c == 6 && !strcmp(v[1], "hold")) {
    int n = atoi(v[3]), ok = 0, *fd = calloc(n, sizeof(int)); port = atoi(v[5]); char m[300], b[4096]; size_t l = snprintf(m, sizeof m, "GET /10 HTTP/1.1\r\nhost: %s\r\n\r\n", v[2]);
    for (int i = 0; i < n; i++) { fd[i] = dial(); if (fd[i] >= 0 && send(fd[i], m, l, MSG_NOSIGNAL) > 0 && recv(fd[i], b, sizeof b, 0) > 0) ok++; }
    printf("{\"held\":%d}\n", ok); fflush(stdout); sleep(atoi(v[4])); return 0;
  }
  if (c < 7 || strcmp(v[1], "run")) { fprintf(stderr, "see the top of load.c\n"); return 2; }
  int conns = atoi(v[4]); double secs = atof(v[5]); port = atoi(v[6]); int gzip = 0; size_t post = 0;
  for (int i = 7; i < c; i++) { if (!strcmp(v[i], "close")) fresh = 1; else if (!strcmp(v[i], "gzip")) gzip = 1; else if (!strncmp(v[i], "post=", 5)) post = strtoul(v[i] + 5, 0, 10); else if (!strncmp(v[i], "want=", 5)) want = atoi(v[i] + 5); }
  msg = malloc(post + 1000);
  msg_len = sprintf(msg, "%s %s HTTP/1.1\r\nhost: %s\r\nuser-agent: load\r\naccept: */*\r\n%s%s", post ? "POST" : "GET", v[3], v[2], gzip ? "accept-encoding: gzip\r\n" : "", fresh ? "connection: close\r\n" : "");
  if (post) msg_len += sprintf(msg + msg_len, "content-type: application/octet-stream\r\ncontent-length: %zu\r\n", post);
  msg_len += sprintf(msg + msg_len, "\r\n"); memset(msg + msg_len, 'x', post); msg_len += post;
  Out *o = calloc(conns, sizeof *o); pthread_t *t = calloc(conns, sizeof *t);
  from = now() + 500000000ull; until = from + (uint64_t)(secs * 1e9);
  for (int i = 0; i < conns; i++) { o[i].us = calloc(SLOTS, 4); pthread_create(&t[i], 0, run, &o[i]); }
  Out s = {0}; s.us = calloc(SLOTS, 4); const char *sample = "";
  for (int i = 0; i < conns; i++) { pthread_join(t[i], 0); s.good += o[i].good; s.wrong += o[i].wrong; s.broken += o[i].broken; s.bytes += o[i].bytes; if (o[i].worst > s.worst) s.worst = o[i].worst; if (*o[i].sample) sample = o[i].sample; for (int k = 0; k < SLOTS; k++) s.us[k] += o[i].us[k]; }
  uint64_t all = s.good + s.wrong, sum = 0; double p50 = 0, p99 = 0;
  for (int k = 0; k < SLOTS; k++) { sum += s.us[k]; if (!p50 && sum * 2 >= all) p50 = (k + 1) / 100.0; if (!p99 && sum * 100 >= all * 99) p99 = (k + 1) / 100.0; }
  printf("{\"good\":%lu,\"wrong\":%lu,\"broken\":%lu,\"per_second\":%.0f,\"p50_ms\":%.2f,\"p99_ms\":%.2f,\"worst_ms\":%.1f,\"mb_per_second\":%.1f,\"sample\":\"%s\"}\n", s.good, s.wrong, s.broken, s.good / secs, p50, p99, s.worst / 1e6, s.bytes / 1e6 / (secs + 0.5), sample);
  return 0;
}
