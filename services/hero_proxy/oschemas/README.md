# hero_proxy_server — OSchema source

Schema source of truth for the `hero_proxy` management API, laid out as the
canonical OSchema **domain directory** (one subdirectory per domain). Files
inside a domain are merged in filename order before parsing, so the two-digit
numeric prefixes set both merge order and reading order.

```
oschema/                     ← root to pass to serve_service! / binary_client!
  proxy/                     ← domain "proxy"  → /api/proxy/rpc
    00_enums.oschema         ← shared enums for the whole domain
    05_errors.oschema        ← declared errors (Forbidden, NotFound, InvalidParams)
    10_routing.oschema       ← DomainRoute [rootobject]
    30_listener.oschema      ← Listener [rootobject] + ListenerStatus, Certificate
    50_discovery.oschema     ← ServiceInfo, DiagTest, MyceliumInfo
    50_inputs.oschema        ← method input structs (DomainAdd, ListenerAdd, …)
    60_system.oschema        ← Setting [rootobject]
    90_rpc.oschema           ← service HeroProxyService (custom methods)
  ui/                        ← domain "ui"     → /api/ui/rpc
    ui.oschema               ← service UiService (the canvas served as data)
```

The `users/` domain is gone (hero_proxy#232): the proxy keeps no users,
groups, roles, network entries or audit log, and mints no claims. The
sign-in records (`OauthProvider`, `Session`, `PendingOauthState`,
`PendingRegistration`, `DoorPassword`) and their methods went with identity
issue 681: the proxy signs no one in.

## Domains map to the served RPC paths

The two `service` blocks are the two groupings served on the single
`hero_proxy/rpc.sock`, each at its own path: `/api/proxy/rpc` and
`/api/ui/rpc`. Methods are named `<subject>_<action>` and that snake_case name
**is** the wire method name — `service_list`, `endpoint_stop`, `domain_add`,
`listener_add`. The names this surface carried before the oschema review
(`proxy_list_services`, `proxy_stop_endpoint`, `oauth_set_provider`, …) and
the older dotted spelling (`proxy.list_services`) are not served and answer
`-32601`. The `ui` domain is the one exception: its
`arrangement` / `arrangements` are bare because the shared renderer calls
that contract on every service that serves one.

## Three rootobjects in `proxy`

`DomainRoute` and `Listener` (hero_proxy#234) and `Setting` are
`[rootobject]`s: the
macro injects `sid`, `created_at` and `updated_at`, each record lives in
hero_foundry, and `osis_methods!` in
`src/rpc/proxy_domain.rs` generates their CRUD (`<type>_get/set/delete/list/
list_full/exists/find/page/page_full`) and the domain's
`export/seed/apply/plan`. Do not declare those base fields or a method named
like a generated verb. There is no other persistent entity and no SQLite:
every stored thing in this service is one of the three.

A `Setting` value may be sensitive. The hooks in `src/rpc/proxy_domain.rs`
therefore answer every write, every corpus verb and every read of `Setting`
records to the operator only: an admin of the box as hero_lib decides it
(`HeroRequestContext::is_admin`), which is a call on the proxy's own
`rpc.sock` that no relay wrote a header on, or a person or peer key on
`HERO_ADMIN_PEERS` (`require_operator`). The generated reads of
`DomainRoute` and `Listener` stay open. The generated verbs also require
context `0`: proxy state is box-global.

The custom `domain_*`, `listener_*` and `settings_*` methods carry the
validation (route shape, service allowlist, defaults, known setting keys);
the generated verbs are the operator's raw access.

## Method inputs follow the one-input rule

The OSchema convention is **one input per method** (a single scalar, enum, list,
or struct). Every mutating method here takes a single `params: <Name>` struct,
declared in the domain's `*_inputs.oschema` file — `domain_add(params:
DomainAdd)`, `listener_add(params: ListenerAdd)`, and so on. Each struct's field names, types and optionality
mirror the live JSON-RPC handlers 1:1, so the by-name params object on the
wire is unchanged.

Single-value methods stay bare — do **not** wrap a lone `sid: str` /
`name: str` in a one-field struct.
