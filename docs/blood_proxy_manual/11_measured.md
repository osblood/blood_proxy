# Measured

**For one request this proxy needs about a quarter of the processor time of the Rust one, on most of what we measured.** It takes more memory after large files, and packs text less tightly.

Measured on 30 December 2026 in two containers of one image, each on the same two cores. The machine had much other work, so go by processor time: requests per second changed up to three times between runs. All rows, and how it was done, are in `docs/performance.md` of the repo.

```chart
type  = "bar"
title = "Processor Time per Request (microseconds — lower is faster)"
x     = ["100B (8v)", "100B (256v)", "1MB upstream", "64kB upload", "1MB static", "20kB gzip", "Router RPC"]

[[series]]
name = "Rust hero_proxy"
data = [325, 284, 1533, 424, 1763, 1229, 301]

[[series]]
name = "Blood hproxy"
data = [69, 81, 577, 101, 948, 87, 73]
```

| Processor time for one request, in microseconds | Rust | Blood | Rust / Blood |
|---|--:|--:|--:|
| 100 bytes from a web server, 8 visitors | 325 | 69 | 4.7 |
| the same, 256 visitors | 284 | 81 | 3.5 |
| 1 MB from a web server | 1,533 | 577 | 2.7 |
| 64 kB sent to a web server | 424 | 101 | 4.2 |
| file of 1 MB from a folder | 1,763 | 948 | 1.9 |
| 20 kB of text, packed with gzip | 1,229 | 87 | 14.2 |
| contract of a service, through the router | 301 | 73 | 4.1 |

| Requests per second | Rust | Blood | Blood / Rust |
|---|--:|--:|--:|
| 100 bytes from a web server, 8 visitors | 4,910 | 12,394 | 2.5 |
| the same, 64 visitors | 12,800 | 15,360 | 1.2 |
| 1 MB from a web server | 868 | 1,518 | 1.8 |
| through the router | 3,450 | 6,144 | 1.8 |

| | Rust | Blood |
|---|--:|--:|
| Program, MB | 35.65 | 9.159 |
| Memory at rest, MB | 29.01 | 23.5 |
| Memory after the load, MB | **32.75** | 79 |
| Threads | **12** | 175 |

1,213,528 answers were read. None was wrong or missing, on either side.

## What the numbers do not say

- **This is not Blood against Rust.** Our Rust program is built to be small (`opt-level = "z"`), not fast.
- **The packing is not equal work.** Rust made 3.4 kB of the 20 kB, Blood 4.8 kB. Over a slow line the smaller one can arrive first.
- **It was an earlier build:** before the certificates, before Blood 0.0.28. The program with both is 9.9 MB.
- **Not measured:** TLS, Mycelium, and visitors who are far away.
