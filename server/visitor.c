/* Who is at the other end of a TCP connection: see visitors.blood. The proxy decides by this address who may pass, so it
 * comes from the kernel and never from what was sent. */
#include <netinet/in.h>
#include <stdint.h>
#include <string.h>
#include <sys/socket.h>

/* 16 bytes, an IPv4 address as ::ffff:a.b.c.d. One half for each call; 0 and 0 (`::`) when there is nobody. */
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
