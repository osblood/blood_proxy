# Recipes

**Each of these is one or two commands, and works at once.** A name that ends in `.localhost` leads to your own machine without any DNS.

## A site from a folder

```bash
hproxy folder docs.localhost ~/sites/docs
```

## A web server that you are making

```bash
proxy domain_add '{"params":{"domain":"shop.localhost","target_type":"http","target":"http://127.0.0.1:3000"}}'
```

`proxy` is the function in [The methods](05_methods.md).

## The pages of a service

```bash
hproxy services                                    # which ones have pages (http_rpc) or files (vfs)
hproxy open books.localhost blood_publisher
```

## The page of a service, from the router

```bash
hproxy page tool.localhost my_tool
```

The page, its files (WebAssembly too), its calls and its streams all go through this one door. It calls as a stranger, so it can do what the services allow strangers.

**The Navigator in WebAssembly does not work through such a door yet.** `hero_router` gives the happs only to its own Hero and its admins, and behind the proxy nobody is one. Open it at the router: `http://127.0.0.1:<port of hero_router>/local/blood_navigator/ui/`.

## One service on a public name

The first door gives one service. The second closes all other names of `example.com`:

```bash
proxy domain_add '{"params":{"domain":"code.example.com","target_type":"router_ui","target":"unix:hero_router/rpc.sock","strip_prefix":"/local/hero_code/ui","rewrite":"mount","allowed_services":"hero_code"}}'
proxy domain_add '{"params":{"domain":"*.example.com","target_type":"redirect","target":"https://example.com/","auth_mode":"deny"}}'
```

## https by itself

```bash
hproxy listen '[::]:80'
hproxy listen '[::]:443' --certificates
```

What it needs, and what to know first: [Certificates](07_certificates.md).

## The pages of a service on another Hero

```bash
hproxy open friend.example.org friend/blood_whiteboard
```

The other Hero has to allow it: [A service of another Hero](04_services.md#a-service-of-another-hero).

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
