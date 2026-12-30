# Introduction

**The proxy is the web entrance of a Hero.** Services listen on private sockets. The proxy takes HTTP from browsers and gateways, finds the door for the name that was asked, and passes the request on.

```text
browser or gateway ── HTTP ──> blood_proxy ──┬── socket ──> hero_router ──> every service
                                             ├── rpc_bin.sock ──> a service with pages or files
                                             ├── HTTP(S) ──> another web server
                                             ├── Mycelium ──> another Hero
                                             └── a folder of this machine
```

| Word | Means |
|---|---|
| **door** | a name, with a path below it if wanted, and what it leads to |
| **listener** | an address and port where visitors come in |
| **public name** | any name but `localhost`, `*.localhost` and an address of the machine itself |

## What it does for each visitor

1. It takes away all that a visitor could make up: every `X-Hero-*`, `X-Proxy-*` and `X-Forwarded-*` header, but `X-Hero-Lang` and `X-VID`.
2. It finds the door. There is none: 404.
3. It sends `X-Hero-Person` empty. **That is how a service knows that this is a stranger**, and not the machine itself.
4. It passes the request on, and the answer back as it comes.

It has no users, sessions, cookies or sign-in. Who somebody is, the router says; what they may do, the service.

It is a Hero service as any other: one program (`hproxy`), its methods on `rpc_bin.sock`, and its screens inside the program.
