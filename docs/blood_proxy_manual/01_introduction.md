# Introduction

**The proxy is the web entrance of a Hero.** The services of a Hero listen on private sockets, where no browser can come. `hproxy` takes visitors from the web, finds the door for the name they asked for, and passes the request on.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hproxy` is one of them.

You want it when something on your Hero needs a web address: the pages of a service, a folder, a web server that you are making, or a service on the Hero of a friend.

<!-- mdbooklet:image width="100%" align="center" caption="Proxy in Hero Navigator (hnav): browsing open and closed doors across static folders, Hero services, web servers, redirects, and router mounts" -->
![The doors of a Hero in Hero Navigator](img/01_doors_overview.png)

| Word | Means |
|---|---|
| **door** | a name, with a path below it if wanted, and what it leads to |
| **listener** | an address and port where visitors come in |
| **public name** | any name but `localhost`, `*.localhost` and an address of the machine itself |

## What it does for each visitor

1. It takes away what a visitor could make up about who they are: every `X-Hero-*`, `X-Proxy-*`, `X-Forwarded-*` and `X-Real-IP` header. `X-Hero-Lang` and `X-VID` (the vault) may stay.
2. It finds the door. There is none: 404.
3. It sends `X-Hero-Person` empty. **That is how a service knows that this is a stranger**, and not the machine itself.
4. It passes the request on, and the answer back as it comes.

It has no users, sessions, cookies or sign-in. Who somebody is, the router says; what they may do, the service.

It is a Hero service as any other: one app, its methods on one socket, and its screens inside the app.

## How far it is

It is new, and it is in use: the website [bloodos.twin.tf](https://bloodos.twin.tf/) and four other sites go through it since 30 December 2026, with `https` and certificates.

| Works | Not yet, or with care |
|---|---|
| doors of nine kinds, for http and WebSockets | certificates were tested against Let's Encrypt staging; no production certificate was asked for yet |
| the same answers as the Rust proxy, on 306 requests | TLS by AWS-LC; the code that connects Blood to it is new and not audited |
| certificates that come and are renewed by themselves | TLS 1.3 only, and HTTP/1.1 only |
| pages of a service on another Hero | WebSocket calls to another Hero go as a stranger |
