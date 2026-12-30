# Performance: hero_proxy in Rust and in Blood

Measured 2026-12-30 with `make -C integration_tests/e2e performance`, which writes this page. Rust: `hero_proxy 0.6.0 build 49 (d09a3ac)`, as it is installed. Blood: `blood_proxy 0.1.0 (commit not known)`. Both are release builds.

## Processor time for one request

This is the number to go by: it changes little when the machine has other work. Median, with the lowest and highest run.

| What | Visitors at once | Rust, µs | Blood, µs | Rust / Blood |
|---|--:|--:|--:|--:|
| 100 bytes from a web server | 1 | 316 (297 to 395) | 103 (95 to 136) | 3.1 |
| 100 bytes from a web server | 8 | 328 (299 to 367) | 72 (56 to 82) | 4.6 |
| 100 bytes from a web server | 64 | 266 (235 to 288) | 73 (53 to 76) | 3.6 |
| 100 bytes from a web server | 256 | 288 (265 to 346) | 81 (76 to 87) | 3.5 |
| the same, over a Unix socket | 8 | 257 (248 to 279) | 42 (30 to 45) | 6.1 |
| the same, a new connection each time | 8 | 386 (355 to 523) | 95 (80 to 105) | 4.1 |
| 64 kB from a web server | 8 | 500 (449 to 536) | 112 (104 to 120) | 4.5 |
| 1 MB from a web server | 8 | 1,485 (1,243 to 1,592) | 598 (577 to 624) | 2.5 |
| 64 kB sent to a web server | 8 | 408 (376 to 455) | 109 (95 to 117) | 3.7 |
| 20 kB of text, packed with gzip | 8 | 1,279 (1,149 to 1,429) | 128 (117 to 143) | 10.0 |
| file of 4 kB from a folder | 8 | 340 (316 to 357) | 99 (88 to 110) | 3.4 |
| file of 1 MB from a folder | 8 | 1,869 (1,741 to 1,963) | 1,183 (1,129 to 1,261) | 1.6 |
| redirect, by the proxy itself | 8 | 125 (111 to 139) | 14 (13 to 16) | 8.9 |
| contract of a service, through the router | 8 | 361 (290 to 417) | 99 (88 to 116) | 3.6 |

## Requests per second, and how long one takes

| What | Visitors at once | Rust, per second | Blood, per second | Blood / Rust | Rust, p50 / p99 ms | Blood, p50 / p99 ms |
|---|--:|--:|--:|--:|--:|--:|
| 100 bytes from a web server | 1 | 1,874 (1,063 to 2,337) | 4,810 (2,554 to 5,881) | 2.6 | 0.33 / 4.24 | 0.12 / 3.11 |
| 100 bytes from a web server | 8 | 4,350 (3,212 to 7,505) | 11,119 (9,799 to 16,865) | 2.6 | 1.36 / 8.46 | 0.57 / 4.02 |
| 100 bytes from a web server | 64 | 6,279 (4,250 to 16,280) | 12,005 (11,518 to 17,609) | 1.9 | 9.93 / 21.88 | 4.96 / 11.02 |
| 100 bytes from a web server | 256 | 5,350 (3,504 to 6,744) | 11,132 (9,636 to 12,530) | 2.1 | 40.64 / 74.18 | 22.25 / 39.50 |
| the same, over a Unix socket | 8 | 5,258 (3,453 to 10,283) | 21,924 (19,475 to 32,019) | 4.2 | 1.15 / 7.11 | 0.33 / 1.48 |
| the same, a new connection each time | 8 | 3,108 (2,168 to 4,242) | 8,708 (7,092 to 12,009) | 2.8 | 1.82 / 11.21 | 0.73 / 4.25 |
| 64 kB from a web server | 8 | 1,968 (1,699 to 2,331) | 6,978 (6,392 to 7,992) | 3.5 | 2.79 / 17.90 | 0.91 / 5.30 |
| 1 MB from a web server | 8 | 628 (555 to 697) | 1,328 (1,226 to 1,374) | 2.1 | 11.39 / 32.65 | 5.29 / 13.05 |
| 64 kB sent to a web server | 8 | 2,376 (1,978 to 2,883) | 7,186 (6,764 to 7,617) | 3.0 | 2.32 / 16.34 | 0.87 / 5.44 |
| 20 kB of text, packed with gzip | 8 | 1,046 (910 to 1,271) | 6,972 (5,732 to 7,134) | 6.7 | 6.59 / 21.34 | 1.03 / 4.70 |
| file of 4 kB from a folder | 8 | 3,516 (2,974 to 4,452) | 10,572 (9,481 to 12,690) | 3.0 | 1.80 / 7.03 | 0.56 / 4.28 |
| file of 1 MB from a folder | 8 | 562 (428 to 590) | 822 (680 to 850) | 1.5 | 13.87 / 30.09 | 9.71 / 20.74 |
| redirect, by the proxy itself | 8 | 8,187 (5,458 to 9,695) | 52,096 (43,930 to 64,595) | 6.4 | 0.61 / 10.59 | 0.10 / 2.21 |
| contract of a service, through the router | 8 | 1,210 (751 to 2,001) | 1,504 (916 to 2,206) | 1.2 | 5.85 / 19.27 | 3.88 / 21.29 |

8 runs for each number. 1,673,879 answers were read; wrong or missing: 0 of Rust, 0 of Blood.

## At rest

| | Rust | Blood |
|---|--:|--:|
| Program, MB | 35.65 | 9.147 |
| From start to the first answer, ms | 1,310 | 1,287 |
| Memory at rest, MB | 29.11 | 23.88 |
| of that its own, not the program file | 5.734 | 13.75 |
| Processor at rest, % | 0.4 | 0 |
| Threads | 14 | 175 |
| Memory after the load, MB | 32.25 | 127.8 |
| with 2,000 visitors who wait, MB | 66.37 | 138.4 |
