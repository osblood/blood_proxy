# Install and run

**You build it from its repo, and it starts under `hero_proc`.** You need a Hero with `hero_proc` and `hero_router` running, and the repos `blood_proxy`, `blood_lib` and `blood_oschema` beside each other in `~/hero/code`. The first build also installs Blood 0.0.28 when it is not there.

```bash
make run              # build, install in ~/hero/bin, start under hero_proc
hproxy --status       # does it run?
hproxy --version
```

At the first start it makes 45 doors under `.localhost` (`code.localhost`, `api.localhost` and so on) and one listener on `[::]:8080`. What you remove stays away. When `hero_proxy` is on the same machine, the listener is made but not started, for both cannot have the port.

## Commands

| Command | Does |
|---|---|
| `hproxy doors` | the names, and where each leads |
| `hproxy open NAME SERVICE` | a door to a service that answers pages itself |
| `hproxy page NAME SERVICE [ONLY]` | a door to the page that the router has of a service, such as a program in WebAssembly. `ONLY` names the services it may call, as `a,b`: a public name needs it |
| `hproxy folder NAME DIR` | a door to the files of a folder |
| `hproxy close SID` | takes a door away |
| `hproxy listeners` | where visitors come in; `*` is open |
| `hproxy listen ADDRESS` | opens one now, and at each start: `[::]:8080`, `127.0.0.1:8090` |
| `hproxy listen ADDRESS --certificates` | the same with TLS, and certificates of Let's Encrypt: [Certificates](07_certificates.md) |
| `hproxy certificates` | the names that have one, and what is wrong with the others |
| `hproxy unlisten SID` | takes one away |
| `hproxy services` | what can be behind a door |
| `hproxy check` | what does not work |

These are the same in every Hero program:

| Command | Does |
|---|---|
| `--start` `--stop` `--restart` | under `hero_proc`, or in `screen` when that does not answer |
| `--status` `--health` `--list` | does it run, does it answer, what runs of it. `--json` for a program |
| `--logs -n 200`, `--logs -f` | the last lines, or follow |
| `--version` `--info` `--meta` | who it is, and which schemas and screens are inside |
| `--delete` | stops it and takes it out of `hero_proc`. Doors and program stay |
| `--server` | runs it here, in the foreground |

## Where things are

| What | Where |
|---|---|
| methods | `~/hero/var/sockets/local/blood_proxy/rpc_bin.sock`; as JSON through the router, `/local/blood_proxy/api/proxy/rpc` |
| doors, listeners, settings | one SQLite file in `~/hero/var/blood_proxy/` |
| certificates and their keys | `~/hero/var/blood_proxy/certificates/`, for this user only. Copy it with the rest, but show it to nobody |
| log | `hproxy --logs` |

There is no configuration file. A change works at once, without a restart.

## A port below 1024

Linux gives those only to root. Give the program the right to them. A new file does not have it, so do this again after each install, and then restart:

```bash
sudo setcap cap_net_bind_service=+ep ~/hero/bin/hproxy
```

## The log

One line for every answer of 400 and above: status, method, address and time until the answer. What comes after `?` is left out, and so are parts of a path that let somebody in. At most 50 lines a second.

```text
503 GET shop.localhost/cart 2 ms
```
