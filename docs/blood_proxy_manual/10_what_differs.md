# What differs from the Rust proxy

**It has the same contract, the same method ids and, where we did not choose otherwise, the same answers.** The comparison in `compatibility_test/` sends the same 306 requests to both, and a second one tries WebSockets, services and files. What is below is all that they find, or what they cannot see.

## Not there

| What | Then |
|---|---|
| **TLS 1.2** on a listener with certificates | TLS 1.3 only: browsers since 2018 have it. An older client needs a gateway |
| **TLS 1.2** to an `https` target | TLS 1.3 only there too. A server that has only 1.2 cannot be behind a door |
| web pages for administration (`/ui`, `/admin`, `proxy.localhost`) | the screens in the Navigator |
| the secrets `HERO_PROXY_*` | the setting `trusted_upstreams`; listeners are rows |
| `--export`, `--seed`, `--plan`, `--apply` on the command line | the methods with the same names |

## Otherwise

| What | Rust | Blood |
|---|---|---|
| `auth_mode` `passwd` | a sign-in of before: 403 | a door with a name and a password, for who runs this Hero |
| `X-Forwarded-Host` of a trusted upstream | not looked at | the name that the visitor asked for |
| default doors | brought up to date at each start with those of the app | made at the first start only |
| the path in the URL of a door that also has `strip_prefix` | forgotten | goes before the rest, as without `strip_prefix` |
| `socket` with a path that is not whole | below the folder where the app was started | below the sockets folder |
| headers of one connection (`TE`, `Keep-Alive`, those named in `Connection`), and names with `_` | go on to the target | do not |
| a message on a WebSocket that is too long | breaks the connection off | says why, and closes |
| a range that makes no sense | 416 | the whole file, as the standard says |
| `/` with another method than `GET` | 405 for many doors | what the target says |
| redirects | may be remembered | `no-store`, for a door can be moved |
| packing | brotli and gzip, everything | gzip, and only text of 860 bytes and more |
| the log | nearly every request, who answered it, and a line when one takes longer than 10 seconds | answers of 400 and above |
| proof for Let's Encrypt | on port 443 (TLS-ALPN-01) | on port 80 (HTTP-01): a listener there is needed too |
| a renewal | by the library `rustls-acme` | when a third of the time is left |
| a visitor who names no server in TLS | refused | gets the first certificate |
| certificates of an `https` target | the roots in the app | the roots of the system |

**The TLS is AWS-LC, a library in C that is much used. The code of Blood that connects to it is new, and nobody has audited it.** That matters for a listener with certificates and for an `https` door. The way in from a gateway does not use it. Certificates were tested against Let's Encrypt staging; no production certificate was asked for yet.
