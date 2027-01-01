# Certificates

**Open a listener with `--certificates`, and every public name gets a certificate of Let's Encrypt, renewed by itself.** There is nothing to configure for each name.

> **Know this first.** This was tested against Let's Encrypt staging; this proxy did not ask for a production certificate yet. Our own sites use certificates that the Rust proxy asked for. The TLS is AWS-LC, a library in C that is much used, but the code of Blood that connects to it is new and not audited. For a site that matters, put a gateway with the certificate before the proxy: [recipe](06_recipes.md).

<!-- mdbooklet:image width="100%" align="center" caption="How a public door name obtains and renews a Let's Encrypt certificate over HTTP-01" -->
![How a name gets its certificate](svg/03_certificate.svg)

## Listeners in Hero Navigator

You can add cleartext, Let's Encrypt, or upstream-gateway listeners directly in the **Listeners** tab of the Proxy app in Hero Navigator. Active listeners show **Listens**; configured listeners that are not yet bound show **Start** so you can bind them on demand.

<!-- mdbooklet:image width="100%" align="center" caption="Listeners tab in Hero Navigator: managing bound ports, encryption modes (None, Let's Encrypt, or upstream gateway), and live start/remove controls" -->
![Listeners tab in Hero Navigator](img/04_listeners.png)

## Turn it on

The name must lead to this machine, and ports 80 and 443 must be open to the internet. For those ports the app needs a right: [A port below 1024](02_run.md#a-port-below-1024).

```bash
hproxy listen '[::]:80'
hproxy listen '[::]:443' --certificates
hproxy certificates          # active  books.example.com
```

**Port 80 stays needed**, also for renewals: Let's Encrypt looks there for the proof (HTTP-01). Set `https_redirect` on a door to send its other visitors to https.

By asking, you accept the terms of Let's Encrypt: the proxy makes an account there and says yes to them. It gives no mail address. To see whether all is well, look at `hproxy certificates` or `hproxy check`.

## Which names get one

- Every open door with a public name, a certificate for each. So a name that is wrong never takes another one down.
- A door that is off or closed (`deny`) gets none, and neither does an address of numbers.
- **A door for `*.example.com` gets none.** Port 80 cannot prove such a name. Make a door for each name that needs https.

## When

| What happens | What the proxy does |
|---|---|
| a new door | it is seen within 5 seconds, and asked for |
| the name has no DNS, or port 80 is not open | waits, looks again each minute, and does not ask Let's Encrypt |
| Let's Encrypt says no | tries again after 1 minute, then every 15: they allow five failures an hour for a name |
| a third of the time is left | asks for a new one. When that fails, the old one stays in use |
| a restart | uses what is on the disk |
| the door goes | the certificate is no longer used |

## What visitors need

TLS 1.3, which browsers have since 2018. An older client cannot connect. The proxy speaks HTTP/1.1 over it, not HTTP/2.

A visitor who asks for a name without a certificate is refused before any page. One who names no server gets the first certificate.

## Where they are kept

In `~/hero/var/blood_proxy/certificates/`, folders `production` and `staging`: `<name>/chain.pem` and `<name>/key.pem`, and the key of the account. Only this user can read them. Copy them with your backup, and show them to nobody.

## Try it without the limits

Let's Encrypt has a second authority for trying. Browsers do not trust its certificates:

```bash
proxy listener_add '{"params":{"address":"[::]:443","tls":"acme_staging"}}'
proxy listener_start '{"sid":"..."}'               # the sid that it gave
```

`proxy` is the function in [The methods](05_methods.md).

## What was tested

**Against Let's Encrypt staging,** on 30 December 2026: a public name was active after 15 seconds. That is a report of who did it; the repo has no test for it.

**Against Pebble,** the small test server of Let's Encrypt: `make -C integration_tests/e2e certificates` runs the proxy in a container, beside Pebble. It passed on 30 December 2026, with Blood 0.0.28. Among what it looks at:

- the first certificate, a second name, a name that is refused, one without DNS, and no port 80
- a renewal before the end, a restart without the authority, and a renewal that fails
- 6 MB up, 96 times 3 MB down with 24 at once, a WebSocket, and an answer that breaks off
- 300 visitors who say nothing: they hold nobody up, and are sent away after 10 seconds
- TLS 1.2 is refused, and `openssl` can read the files
