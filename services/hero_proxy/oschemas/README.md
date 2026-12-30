# The contract of hero_proxy, in Blood

One domain, `proxy`: doors (`10_routing`), listeners (`30_listener`), what can be behind a door and the
checks (`50_discovery`), settings (`60_system`), and the methods (`90_rpc`).

It is the contract of the Rust `hero_proxy`: every method has the same id, which `make contract-ids`
checks. What differs:

- the domain `ui` is gone. It gave screens as data; the happs in `../happs` and `../happs2` do that now
- comments that were no longer true are corrected
- the setting `trusted_upstreams` takes the place of the secret `HERO_PROXY_TRUSTED_UPSTREAMS`, and
  `owner_context_migrated`, a mark of one move of data, is gone
