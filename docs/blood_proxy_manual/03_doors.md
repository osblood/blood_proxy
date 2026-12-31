# Doors

**A door is a name and what it leads to.** You make one with `hproxy open`, `hproxy page` or `hproxy folder`, in the Navigator ([5-Minute Walkthrough](02_run.md)), or with the method `domain_add` when it needs more.

```mindmap
# Proxy Doors
- Match Order
  - Exact host name
  - Wildcard *.parent
  - Catch-all *
  - Longest path_prefix + priority
- Access Modes
  - Open (auth_mode = none)
  - Closed (auth_mode = deny -> 404)
  - Off (enabled = false)
- Target Kinds
  - Hero services (http_rpc, vfs)
  - Static folder (dir)
  - Web server (http, https)
  - Router UI (router_ui)
  - Redirect (303)
  - Socket & Mycelium
```

## How a door is found

1. The whole name first, then `*.` and the name above it, then `*`. Upper and lower case are the same.
2. Among those the longest `path_prefix`, and then the highest `priority`. A prefix covers whole parts of a path: `/docs` covers `/docs/a`, not `/docsify`.
3. None: 404. Only who sits at this machine or comes over Mycelium gets to the router then, as a stranger. A door for `*` with `auth_mode` `deny` closes every name you did not think of.

## What it can lead to

| `target_type` | `target` | |
|---|---|---|
| `http_rpc` | a service, or `<hero>/<service>` | a service that answers pages over binary RPC: [Pages, calls and files](04_services.md) |
| `vfs` | a service, or `<hero>/<service>` | the files of a service, to read |
| `http`, `https` | a URL | another web server. The path in the URL goes before that of the visitor |
| `dir` | a folder, with its whole path | static files |
| `redirect` | a whole URL | sends every visitor there (303) |
| `router_ui` | the router | a page or the API of any service: *Through the router*, below |
| `socket` | a path below the sockets folder | HTTP on a Unix socket |
| `mycelium` | a Mycelium address or public key, with `:port` or not (then 8080) | the proxy of another Hero, which finds a door of its own |

## The other fields

| Field | Means |
|---|---|
| `auth_mode` | `none` is open, `deny` is closed: 404, the same as a name that is not there. `passwd` asks for a name and a password (`hproxy guard`, `hproxy login`), and who has them is this Hero itself. The others are sign-ins of before: such a door answers 403 until you change it |
| `enabled` | off: as if the door is not there |
| `strip_prefix` | taken from the path before it goes on. For `router_ui`: see below |
| `home_path` | where a visitor of `/` is sent |
| `response_headers` | `Name: value`, one a line, set on every answer of the target |
| `allowed_services` | `router_ui`: only these services, others 403 |
| `allowed_methods` | `router_ui`: only these calls. `http_rpc`: these calls over a WebSocket |
| `context` | the vault (`X-VID`) for all that goes through this door |
| `browse` | `dir`: shows a list where a folder has no `index.html` |
| `https_redirect` | who comes without https is sent to it |
| `unavailable_note` | a line on the page that says that the service is not there |
| `notes`, `service` | for you: why it is there, and whose it is |

## A web server

All goes through as it comes: every method, bodies both ways, WebSockets. The server is told who asked in `X-Forwarded-For`, `X-Forwarded-Proto` and `X-Forwarded-Host`. A visitor cannot write those, so the server can believe them. The certificate of an `https` target is checked against those the system trusts; when that fails nothing is sent. The server must have TLS 1.3.

## A folder

`/x/` gives `x/index.html`. Parts of a file (`Range`), `HEAD`, `If-Modified-Since`, and a `.br` or `.gz` beside a file work. A link that leads out of the folder is not followed. It only reads.

## Through the router

`rewrite` says how the path of the visitor becomes a path of the router:

| `rewrite` | `strip_prefix` | `/x` becomes |
|---|---|---|
| `mount` | `/local/hero_code/ui` | `/local/hero_code/ui/x`. Calls to an API stay as they are |
| `mount_all` | the same | the same, for every path |
| `segment` | `admin` | `/<service>/x` becomes `/local/<service>/admin/x` |
| `api` | empty | `/<service>/api/…` becomes `/local/<service>/api/…`, and pages of `*.localhost` may call it |

## Public names

**The router has every service behind it, also those that ask nobody who they are.** So an open door of a public name says which services it gives:

- `router_ui`: with `allowed_services`, or `mount_all` below one service
- `socket`, `http`, `https` to the router: a path of one service, `/local/<service>`; or `/p_`, for guest Heroes

Any other door to the router is refused when you write it, and answers 404 if it is stored already. Close the rest of the name with a second door on `/` that has `deny`.
