# The methods

**All that the program and the screens do, they do with these.** Call them as JSON through the router:

```bash
proxy() { curl -sS --unix-socket ~/hero/var/sockets/local/hero_router/rpc.sock \
  http://x/local/blood_proxy/api/proxy/rpc -H 'content-type: application/json' \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"$1\",\"params\":$2}"; }

proxy domain_list '{}'
proxy domain_add '{"params":{"domain":"shop.localhost","target_type":"http","target":"http://127.0.0.1:3000"}}'
proxy domain_update '{"params":{"sid":"0101","enabled":false}}'
```

| Methods | For |
|---|---|
| `domain_list` `domain_get` `domain_add` `domain_update` `domain_remove` | doors |
| `listener_add` `listener_start` `listener_remove` `listener_status` | listeners. Adding one does not start it. `tls`: `acme` or `acme_staging` |
| `certificate_list` | the names with a certificate, and what is wrong |
| `publishable_list` | which services can be behind a door, and as what |
| `service_list` `socket_list` | what runs here |
| `endpoint_stop` `endpoint_start` `endpoint_list_stopped` | close a service to visitors (503), and open it. It is forgotten at a restart |
| `diag_run` `diag_port_check` `mycelium_info` | checks |
| `settings_get` `settings_set` `settings_list` | settings |
| `domain_route_*` `listener_*` `setting_*` | whole rows: get, set, delete, list, find, page |
| `export` `seed` `plan` `apply` | all of it to a folder, and back |

Everybody who can call the service may read doors, listeners and checks. Settings, and every change, are for the machine itself and the admins of the router.

For visual data-model cards (`DomainRoute`, `Listener`, `Setting`, `Certificate`) and `input -> method -> output` RPC flow diagrams generated straight from the `.oschema` contract, see the **OSchema Diagrams** chapter at the end of this manual.

## Settings

| Key | Means |
|---|---|
| `trusted_upstreams` | IP addresses with a comma between them. Only from these are `X-Forwarded-For` and `X-Forwarded-Proto` believed |

<!-- mdbooklet:avoid-break-start -->

## Paths of the proxy itself

They answer on names that have no door of their own type:

| Path | Gives |
|---|---|
| `/health`, `/health.json` | that it runs, and `router_healthy` |
| `/_ping` | the same, without asking the router |
| `/openrpc.json` | the methods |
| `/.well-known/hero/doors.json` | the doors to the router. Only on this machine |

An `http`, `https`, `http_rpc` or `vfs` door has its whole name: there these paths go to the target.

<!-- mdbooklet:avoid-break-end -->
