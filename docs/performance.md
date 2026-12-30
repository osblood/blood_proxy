# Performance: hero_proxy in Rust and in Blood

Measured 2026-12-30 with `make -C integration_tests/e2e performance`, which writes this page. Rust: `hero_proxy 0.6.0 build 49 (d09a3ac)`, as it is installed. Blood: `blood_proxy 0.1.0 1e1d521f93d7e4ea62590e1de1cb83aef53c1f8f`. Both are release builds.

## Processor time for one request

This is the number to go by: it changes little when the machine has other work. Median, with the lowest and highest run.

| What | Visitors at once | Rust, µs | Blood, µs | Rust / Blood |
|---|--:|--:|--:|--:|
| 100 bytes from a web server | 1 | 329 (271 to 421) | 107 (105 to 111) | 3.1 |
| 100 bytes from a web server | 8 | 325 (297 to 385) | 69 (64 to 79) | 4.7 |
| 100 bytes from a web server | 64 | 239 (237 to 261) | 63 (50 to 81) | 3.8 |
| 100 bytes from a web server | 256 | 284 (256 to 298) | 81 (75 to 87) | 3.5 |
| the same, over a Unix socket | 8 | 294 (270 to 311) | 43 (41 to 45) | 6.9 |
| the same, a new connection each time | 8 | 392 (369 to 419) | 97 (95 to 105) | 4.0 |
| 64 kB from a web server | 8 | 510 (480 to 577) | 111 (104 to 119) | 4.6 |
| 1 MB from a web server | 8 | 1,533 (1,458 to 1,635) | 577 (497 to 601) | 2.7 |
| 64 kB sent to a web server | 8 | 424 (390 to 471) | 101 (91 to 111) | 4.2 |
| 20 kB of text, packed with gzip | 8 | 1,229 (1,117 to 1,593) | 87 (85 to 90) | 14.2 |
| file of 4 kB from a folder | 8 | 351 (335 to 374) | 92 (73 to 107) | 3.8 |
| file of 1 MB from a folder | 8 | 1,763 (1,708 to 1,919) | 948 (922 to 1,008) | 1.9 |
| redirect, by the proxy itself | 8 | 149 (135 to 154) | 9 (9 to 13) | 16.7 |
| contract of a service, through the router | 8 | 301 (295 to 379) | 73 (63 to 78) | 4.1 |

## Requests per second, and how long one takes

| What | Visitors at once | Rust, per second | Blood, per second | Blood / Rust | Rust, p50 / p99 ms | Blood, p50 / p99 ms |
|---|--:|--:|--:|--:|--:|--:|
| 100 bytes from a web server | 1 | 1,950 (1,189 to 2,119) | 5,735 (5,518 to 6,019) | 2.9 | 0.33 / 4.39 | 0.12 / 2.42 |
| 100 bytes from a web server | 8 | 4,910 (3,200 to 5,674) | 12,394 (11,232 to 13,437) | 2.5 | 1.27 / 6.98 | 0.57 / 2.73 |
| 100 bytes from a web server | 64 | 12,800 (9,555 to 13,517) | 15,360 (11,317 to 19,902) | 1.2 | 4.46 / 12.50 | 3.98 / 8.57 |
| 100 bytes from a web server | 256 | 5,116 (4,468 to 6,083) | 10,817 (10,196 to 12,137) | 2.1 | 42.89 / 88.19 | 22.70 / 35.70 |
| the same, over a Unix socket | 8 | 4,631 (3,133 to 5,151) | 19,688 (16,355 to 20,403) | 4.3 | 1.17 / 10.51 | 0.34 / 3.26 |
| the same, a new connection each time | 8 | 2,932 (2,772 to 3,178) | 8,214 (7,381 to 8,321) | 2.8 | 1.96 / 13.30 | 0.73 / 6.14 |
| 64 kB from a web server | 8 | 2,246 (2,138 to 2,425) | 7,747 (6,862 to 8,175) | 3.4 | 2.69 / 15.30 | 0.90 / 4.62 |
| 1 MB from a web server | 8 | 868 (702 to 1,184) | 1,518 (1,398 to 1,823) | 1.8 | 7.98 / 28.55 | 4.81 / 13.61 |
| 64 kB sent to a web server | 8 | 3,528 (2,541 to 6,778) | 8,516 (7,329 to 10,139) | 2.4 | 1.74 / 9.58 | 0.75 / 4.64 |
| 20 kB of text, packed with gzip | 8 | 3,044 (1,791 to 3,192) | 11,458 (11,038 to 11,677) | 3.8 | 2.57 / 4.60 | 0.70 / 1.04 |
| file of 4 kB from a folder | 8 | 5,864 (3,937 to 6,695) | 21,927 (13,848 to 26,637) | 3.7 | 1.18 / 4.84 | 0.30 / 1.47 |
| file of 1 MB from a folder | 8 | 947 (692 to 1,196) | 1,574 (1,290 to 1,699) | 1.7 | 7.32 / 21.00 | 4.32 / 13.61 |
| redirect, by the proxy itself | 8 | 21,284 (9,896 to 23,595) | 109,026 (80,222 to 116,984) | 5.1 | 0.35 / 1.03 | 0.07 / 0.18 |
| contract of a service, through the router | 8 | 3,450 (1,215 to 4,936) | 6,144 (5,025 to 6,836) | 1.8 | 1.50 / 9.77 | 1.00 / 6.53 |

4 runs for each number. 1,213,528 answers were read; wrong or missing: 0 of Rust, 0 of Blood.

## At rest

| | Rust | Blood |
|---|--:|--:|
| Program, MB | 35.65 | 9.159 |
| From start to the first answer, ms | 1,285 | 1,267 |
| Memory at rest, MB | 29.01 | 23.5 |
| of that its own, not the program file | 5.512 | 13.38 |
| Processor at rest, % | 0 | 0.2 |
| Threads | 12 | 175 |
| Memory after the load, MB | 32.75 | 79 |
| with 2,000 visitors who wait, MB | 66.8 | 89.5 |

## How it is measured, and what it does not say

- **The same for both.** Two containers of one image, each with one proxy, on the same two cores of 16. The program that asks and the web server behind it have cores of their own. Rust and Blood take turns, so that other work on the machine hits both.
- **The machine had much other work.** So requests per second go up and down, up to a factor of three between runs. Processor time does not, and says which one is cheaper. On a quiet machine both give more requests per second.
- **The Rust program is made to be small, not fast:** its release build has `opt-level = "z"`. With `opt-level = 3` it would be faster. How much was not measured, for that is another program than the one in use.
- **gzip is not the same work.** Rust packs 20 kB to 3.4 kB, Blood to 4.8 kB in much less time. Over a slow line the smaller one can arrive earlier.
- **The router is the slow part of a call.** So a visitor gains least `through the router`: 1.2 to 1.8 times in two measurements, though the proxy itself does a quarter of the work.
- **Both open a new connection to the service for each request.** Keeping them open would help both.
- **The log makes no difference.** Rust with its log off gives the same numbers.
- **Blood takes more memory after big files:** each of its 128 workers keeps the memory that it used once. It does not grow after that.
- **Not measured:** TLS, HTTP/2 and Mycelium, and visitors who are far away.
