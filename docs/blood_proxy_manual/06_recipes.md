# Recipes

## A site from a folder

```bash
hproxy folder docs.localhost ~/sites/docs
```

## A web server that you are making

```bash
proxy domain_add '{"params":{"domain":"shop.localhost","target_type":"http","target":"http://127.0.0.1:3000"}}'
```

`proxy` is the function in [The methods](05_methods.md).

## One service on a public name

The first door gives one service. The second closes all other names of `example.com`:

```bash
proxy domain_add '{"params":{"domain":"code.example.com","target_type":"router_ui","target":"unix:hero_router/rpc.sock","strip_prefix":"/local/hero_code/ui","rewrite":"mount","allowed_services":"hero_code"}}'
proxy domain_add '{"params":{"domain":"*.example.com","target_type":"redirect","target":"https://example.com/","auth_mode":"deny"}}'
```

## https with certificates of Let's Encrypt

The name must lead to this machine, and ports 80 and 443 must be open to the internet.

```bash
hproxy listen '[::]:80'
hproxy listen '[::]:443' --certificates
hproxy certificates          # active  books.example.com
```

- Every open door with a public name gets a certificate of its own, some seconds after you make it. It is renewed when a third of its time is left.
- Port 80 is needed: Let's Encrypt looks there for the proof. Set `https_redirect` on a door to send its other visitors to https.
- A name without DNS is looked up again each minute, and not asked for. After a failure it waits a minute, then 15: Let's Encrypt allows five failures an hour for a name.
- To try without those limits: `listener_add` with `"tls":"acme_staging"`. Browsers do not trust those certificates.

## Behind a gateway that has the certificate

1. `proxy listener_add '{"params":{"address":"[::]:9997","tls_terminated_upstream":true}}'`, and `listener_start` with its sid. The proxy then knows that visitors of this port came over https.
2. `proxy settings_set '{"params":{"key":"trusted_upstreams","value":"10.0.0.2"}}'`, with the address of the gateway. Now it is believed about who the visitor is.

## Safety headers on every answer

```bash
proxy domain_update '{"params":{"sid":"0101","response_headers":"Strict-Transport-Security: max-age=31536000\nX-Content-Type-Options: nosniff"}}'
```

## Copy the doors of the Rust proxy

Both have the same rows:

```bash
curl -sS --unix-socket ~/hero/var/sockets/local/hero_router/rpc.sock http://x/local/hero_proxy/api/proxy/rpc \
  -H 'content-type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"export","params":{"dir":"'$HOME'/hero/var/hero_proxy/copy"}}'
proxy plan '{"dir":"'$HOME'/hero/var/hero_proxy/copy"}'       # what would change
proxy apply '{"dir":"'$HOME'/hero/var/hero_proxy/copy"}'
```

`apply` makes it the same as the folder: a door that is not in it goes.
