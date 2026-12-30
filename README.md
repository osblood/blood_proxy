# blood_proxy

**The web entrance of a Hero, written in Blood.** It gives names to services, opens or closes each name, and lets every visitor in as somebody nobody knows. It is the port of the Rust `hero_proxy`: the same contract, the same method ids and the same answers.

```bash
make run                                   # build, install as `hproxy`, start under hero_proc
hproxy doors                               # the names, and where each leads
hproxy open books.localhost blood_publisher
hproxy listen 127.0.0.1:8090
hproxy check                               # what does not work
```

It runs beside `hero_proxy` under a name of its own, `blood_proxy`, with its own doors. Where `hero_proxy` is installed, its listener on port 8080 is there but does not start.

| You want to | Read |
|---|---|
| use it | [Guide](docs/desktop_guide.md) |
| all of it: doors, listeners, calls, recipes | [Manual](docs/blood_proxy_manual/01_introduction.md) |
| what it does not do, or does otherwise than Rust | [What differs](docs/blood_proxy_manual/08_what_differs.md) |
| how fast it is, beside Rust | [Performance](docs/performance.md) |

## The repo

| Folder | What |
|---|---|
| `services/hero_proxy/` | the contract and the screens. It goes in the program |
| `server/` | the program |
| `lib/vfs/` | the client of the shared domain `vfs`, made by `make vfs` |
| `compatibility_test/` | the same requests to both proxies, and which differences are on purpose |
| `integration_test/` | the running service, with doors of its own |
| `integration_tests/e2e/` | both proxies in a container: `make -C integration_tests/e2e both`, and `performance` |

`make` shows all targets, `make check` is what must be good before a push.
