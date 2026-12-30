/* What Blood 0.0.26 has no call for, about TCP connections: see visitors.blood. */
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <stdint.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/socket.h>
#include <sys/time.h>

/* Who is at the other end: 16 bytes, an IPv4 address as ::ffff:a.b.c.d, and 0 when there is nobody. The proxy decides by
 * this address who may pass, so it comes from the kernel and never from what was sent. */
static int other_end(int32_t fd, uint8_t out[16]) {
    struct sockaddr_storage s;
    socklen_t n = sizeof s;
    memset(out, 0, 16);
    if (getpeername(fd, (struct sockaddr *)&s, &n) != 0) return 0;
    if (s.ss_family == AF_INET) {
        out[10] = out[11] = 0xff;
        memcpy(out + 12, &((struct sockaddr_in *)&s)->sin_addr, 4);
        return 1;
    }
    if (s.ss_family != AF_INET6) return 0;
    memcpy(out, &((struct sockaddr_in6 *)&s)->sin6_addr, 16);
    return 1;
}

int64_t hero_visitor_half(int32_t fd, int32_t second) {
    uint8_t a[16];
    uint64_t x = 0;
    if (!other_end(fd, a)) return 0;
    for (int i = 0; i < 8; i++) x = x << 8 | a[(second ? 8 : 0) + i];
    return (int64_t)x;
}

/* Small answers go out at once, and a peer that is gone without a word is noticed. */
int32_t hero_visitor_tune(int32_t fd) {
    int on = 1;
    setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &on, sizeof on);
    return setsockopt(fd, SOL_SOCKET, SO_KEEPALIVE, &on, sizeof on);
}

/* As many files as this user may have open, and how many that is. */
int64_t hero_visitor_room(void) {
    struct rlimit r;
    if (getrlimit(RLIMIT_NOFILE, &r) != 0) return 256;
    if (r.rlim_cur != r.rlim_max) {
        struct rlimit all = {r.rlim_max, r.rlim_max};
        if (setrlimit(RLIMIT_NOFILE, &all) == 0) r = all;
    }
    return r.rlim_cur > 1048576 ? 1048576 : (int64_t)r.rlim_cur;
}

/* A worker does not wait longer than this for one piece. */
int32_t hero_visitor_patience(int32_t fd, int64_t ms) {
    struct timeval t = {ms / 1000, (ms % 1000) * 1000};
    setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &t, sizeof t);
    return setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &t, sizeof t);
}

/* Whether the other end is closed. Not when it only said that it sends no more. */
int32_t hero_visitor_left(int32_t fd) {
    struct pollfd p = {fd, 0, 0};
    return poll(&p, 1, 0) > 0 && (p.revents & (POLLHUP | POLLERR | POLLNVAL)) ? 1 : 0;
}
