# When it does not work

**Start with `hproxy check`, then `hproxy --logs`.** The first says which listeners, services and certificates are not well. The second has a line for every answer of 400 and above.

In Hero Navigator, open the **Checks** tab and press **Check now** to run the same live diagnostics, probe local TCP ports, and inspect Mycelium connectivity.

<!-- mdbooklet:image width="100%" align="center" caption="Checks tab in Hero Navigator: live listener, TCP port, and Hero service socket diagnostics after pressing Check now" -->
![Checks tab in Hero Navigator](img/06_checks_health.png)

<!-- mdbooklet:avoid-break-start -->

## The visitor sees

| Answer | Why | Do |
|---|---|---|
| no connection | nobody listens on that port | `hproxy listeners`: a `*` is open. Look at the firewall too |
| the browser refuses https | the name has no certificate | `hproxy certificates` |
| 400 | the path or the head can be read in two ways | write the address without `//`, `..` or `%2f` |
| 403 | the service is not in `allowed_services`, the call not in `allowed_methods`, a WebSocket is of another site, or the door has a sign-in of before | `domain_list` shows the door |
| 404 | no door for the name, a closed one, one that is off, or no such page | `hproxy doors` says `open`, `shut` or `off` |
| 404 for `x.localhost` | it was asked from another machine | give it a public name |
| 413 | an upload above 64 MiB to an `http_rpc` door | smaller parts |
| 503 | the service does not answer, was closed with `endpoint_stop`, or all 128 workers are busy | `hproxy services`, then the log of the service |

<!-- mdbooklet:avoid-break-end -->

An answer that the proxy makes itself because a target fails has the header `X-Hero-Error`, such as `unknown_host` or `service_not_allowed`.

## You see

| Message | Means |
|---|---|
| `cannot listen on [::]:80` | the port is taken, or below 1024 and the program has no right to it: [A port below 1024](02_run.md#a-port-below-1024) |
| `it does not start by itself` | the listener is there and not open. At the first start that is so when `hero_proxy` has the port |
| `is a public name, and this door would give everybody every service` | name the service: [Public names](03_doors.md#public-names) |
| `does not answer the domain http` | the service has no pages. `hproxy services` shows which have |
| `has a door for / already` | one name and path has one door. Close the other one first |
| `the proof needs an open listener on port 80, without tls` | `hproxy listen '[::]:80'` |
| `the name has no DNS yet` | it is looked up again each minute |
| `no TLS with this name`, in the log | an `https` target has a certificate that the system does not trust, or no TLS 1.3 |

## A door to another Hero gives 503

1. Does your router know the Hero by that name?
2. Has the router there a grant for the key of yours, for this service and the domain `http` or `vfs`?
3. Does the service run there? The log here says `door to <hero>/<service>:` and the reason.

## All visitors seem to be the gateway

The proxy does not believe the gateway. Put its address in `trusted_upstreams`: [Behind a gateway](06_recipes.md#behind-a-gateway-that-has-the-certificate).
