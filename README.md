# blood_proxy

**The web entrance of a Hero: it gives web addresses to services, folders, web servers and other Heroes, and lets every visitor in as a stranger.** The program is `hproxy`, written in Blood. It is the port of the Rust `hero_proxy`: the same contract, the same method ids, and the same answers but for [what we chose otherwise](docs/blood_proxy_manual/10_what_differs.md).

You want it when something on your Hero needs a name on the web. One command opens the door, and it works at once: no configuration file, no restart.

![The doors of a Hero, in the Navigator, with invented names](docs/blood_proxy_manual/images/proxy-doors.webp)

## Quick start

You need a Hero with `hero_proc` and `hero_router`, and [blood_lib](https://forge.ourworld.tf/blood_code/blood_lib) and [blood_oschema](https://forge.ourworld.tf/blood_code/blood_oschema) beside this repo in `~/hero/code`.

```bash
make run                                         # build, install as `hproxy`, start under hero_proc
hproxy listen 127.0.0.1:8090                     # where visitors come in
hproxy folder docs.localhost ~/sites/docs        # a folder of yours
hproxy open books.localhost blood_publisher      # the pages of a service
hproxy doors                                     # the names, and where each leads
hproxy check                                     # what does not work
```

Then open `http://docs.localhost:8090`. It runs beside `hero_proxy` as a service of its own, `blood_proxy`, with its own doors. Where `hero_proxy` is installed, its listener on port 8080 is there but does not start.

`hproxy --help` shows all commands. The screens are in the Navigator, under *Proxy*.

## https by itself

```bash
hproxy listen '[::]:80'                          # Let's Encrypt looks here for the proof
hproxy listen '[::]:443' --certificates
hproxy certificates                              # which names have one, and what is wrong with the others
```

Each open door with a public name gets a certificate of Let's Encrypt, and it is renewed by itself. Port 80 stays needed. [More](docs/blood_proxy_manual/07_certificates.md).

## How far it is

The website [bloodos.twin.tf](https://bloodos.twin.tf/) and four other sites go through it since 30 December 2026, with `https` and certificates. What is missing, or needs care:

- **Certificates were tested against Let's Encrypt staging; no production certificate was asked for yet.** The test in this repo uses Pebble, their small test server.
- **The TLS is AWS-LC, a library in C that is much used. The code of Blood that connects to it is new, and nobody has audited it.** It is used by `--certificates` and by doors to an `https` server. Behind a gateway that has the certificate it is not used.
- TLS 1.3 and HTTP/1.1 only: no TLS 1.2, no HTTP/2. No certificates for `*.` names.
- A door to a service on another Hero calls as your router, so visitors see what your router may see there. No test covers it yet. [More](docs/blood_proxy_manual/04_services.md#a-service-of-another-hero).
- It takes more memory than the Rust one after large files: 79 MB against 33 MB.

For one request it needs about a quarter of the processor time of the Rust one, on most of what we [measured](docs/performance.md). That one is built to be small, not fast.

## Read

| You want to | Read |
|---|---|
| use the screens | [Guide](docs/desktop_guide.md) |
| all of it: doors, certificates, methods, recipes, security | [Manual](docs/blood_proxy_manual/01_introduction.md), or as one file to download: [ebook](ebook/proxy-manual-ebook.html) |
| know what it does otherwise than Rust | [What differs](docs/blood_proxy_manual/10_what_differs.md) |
| know how fast it is | [Performance](docs/performance.md) |
| see it on the web | [bloodos.twin.tf/programs/hproxy](https://bloodos.twin.tf/programs/hproxy/) |

## The repo

| Folder | What |
|---|---|
| `services/hero_proxy/` | the contract and the screens. It goes in the program |
| `server/` | the program |
| `lib/` | libraries, copied from `blood_lib` by `make libs`. Only `lib/vfs/`, the client of the shared domain `vfs`, is made here, by `make vfs` |
| `compatibility_test/` | the same requests to both proxies, and which differences are on purpose |
| `integration_test/` | the running service, with doors of its own |
| `integration_tests/e2e/` | containers: both proxies side by side, certificates, performance |
| `docs/`, `ebook/` | the manual, and the same as one file |

## Build and test

```bash
make                    # all targets
make release            # the program, in target/hproxy
make check              # what must be good before a push: generated files, linter, unit tests
make test-integration   # the service that runs here. It stops and starts it
make test-compat        # the same requests to the Rust proxy, in a container
make -C integration_tests/e2e certificates      # certificates, against Pebble. Two minutes
make -C integration_tests/e2e performance       # writes docs/performance.md
make manual             # the ebook
```

Related: [blood_home](https://forge.ourworld.tf/blood_code/blood_home) (the whole of Blood OS), [blood_router](https://forge.ourworld.tf/blood_code/blood_router), [blood_publisher](https://forge.ourworld.tf/blood_code/blood_publisher).

## Licence

Apache License 2.0. Copyright 2026 Incubaid NV, Belgium: [LICENSE](LICENSE), [NOTICE](NOTICE). The program contains parts of Blood by Anomaly (MIT) and, through it, of other projects: [THIRD_PARTY.md](THIRD_PARTY.md).
