# Install and run

```bash
make run              # build, install in ~/hero/bin, start under hero_proc
hproxy --status       # --start --stop --restart --logs --health --delete
hproxy --version
```

At the first start it makes 45 doors under `.localhost` (`code.localhost`, `api.localhost` and so on) and one listener on `[::]:8080`. What you remove stays away. When `hero_proxy` is on the same machine, the listener is made but not started, for both cannot have the port.

## Commands

| Command | Does |
|---|---|
| `hproxy doors` | the names, and where each leads |
| `hproxy open NAME SERVICE` | a door to a service that answers pages itself |
| `hproxy folder NAME DIR` | a door to the files of a folder |
| `hproxy close SID` | takes a door away |
| `hproxy listeners` | where visitors come in; `*` is open |
| `hproxy listen ADDRESS` | opens one now, and at each start: `[::]:8080`, `127.0.0.1:8090` |
| `hproxy listen ADDRESS --certificates` | the same with TLS, and certificates of Let's Encrypt: [recipe](06_recipes.md) |
| `hproxy certificates` | the names that have one, and what is wrong with the others |
| `hproxy unlisten SID` | takes one away |
| `hproxy services` | what can be behind a door |
| `hproxy check` | what does not work |

## Where things are

| What | Where |
|---|---|
| methods | `~/hero/var/sockets/local/blood_proxy/rpc_bin.sock`; as JSON through the router, `/local/blood_proxy/api/proxy/rpc` |
| doors, listeners, settings | one SQLite file in `~/hero/var/blood_proxy/` |
| certificates and their keys | `~/hero/var/blood_proxy/certificates/`, for this user only. Copy it with the rest, but show it to nobody |
| log | `hproxy --logs` |

There is no configuration file. A change works at once, without a restart.

## A port below 1024

Linux gives those only to root. Let the program have them once, after each install:

```bash
sudo setcap cap_net_bind_service=+ep ~/hero/bin/hproxy
```

## The log

One line for every answer of 400 and above: status, method, address and time until the answer. What comes after `?` is left out, and so are parts of a path that let somebody in. At most 50 lines a second.

```text
503 GET shop.localhost/cart 2 ms
```
