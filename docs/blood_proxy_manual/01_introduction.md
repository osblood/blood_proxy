# Introduction

**The proxy is the front door of your Hero on the web: you give it a name, and it shows visitors what you put behind that name.** That can be the pages of a service, a folder, a web server, or something on the Hero of a friend. The app is called `hproxy`.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hproxy` is one of them.

## Why we made it

The services of a Hero listen on private sockets, where no browser can come. That is good, until you want to show something: the photos of last summer, a book, or a website that you are making.

Then somebody has to let strangers in, and that is where it goes wrong. A visitor can write anything in a request, such as "I am the owner". And behind one careless door can be all your services. So the door is an app of its own. It lets everybody in as a stranger, and only to what you named. There was one in Rust, `hero_proxy`. This one is written in Blood, and has the same methods.

## What it does

- **Opens a name with one command**, and it works at once: `hproxy open books.example.org blood_publisher`.
- **Leads to nine kinds of things:** pages or files of a service, a folder, a web server, another address, another Hero, and more. See [Doors](03_doors.md).
- **Gets certificates for `https`** from Let's Encrypt, and renews them by itself.
- **Passes WebSockets and live streams on**, as they come.
- **Says what does not work, and why:** `hproxy check`.

<!-- mdbooklet:image width="100%" align="center" caption="Proxy in Hero Navigator (hnav): browsing open and closed doors across static folders, Hero services, web servers, redirects, and router mounts" -->
![The doors of a Hero in Hero Navigator](img/01_doors_overview.png)

## How it fits together

<!-- mdbooklet:image width="100%" align="center" caption="From a visitor, through a door, to what is behind it" -->
![Visitors, the proxy, where doors lead, and where its data is](svg/parts.svg)

1. It takes away what a visitor could make up about who they are: every `X-Hero-*`, `X-Proxy-*`, `X-Forwarded-*` and `X-Real-IP` header. `X-Hero-Lang` and `X-VID` (the vault) may stay.
2. It finds the door for the name and the path. There is none: 404.
3. It sends `X-Hero-Person` empty. **That is how a service knows that this is a stranger**, and not the machine itself.
4. It passes the request on, and the answer back as it comes.

| Word | Means |
|---|---|
| **door** | a name, with a path below it if wanted, and what it leads to |
| **listener** | an address and port where visitors come in |
| **public name** | any name but `localhost`, `*.localhost` and an address of the machine itself |

It is a Hero service as any other: one app, its methods on one socket, and its screens inside the app. Doors and listeners are in one SQLite file, and certificates in a folder that only you can read. More in [How it works](09_how_it_works.md).

## What makes it different

- **A visitor is always a stranger.** The proxy has no users and no cookies. Who somebody is, the router says, and what they may do, the service. There is one exception that you make yourself: a [door with a password](02_run.md), and who has that password may do all that this Hero may.
- **A public door must say what it gives.** A door to all services at once cannot even be stored.
- **It speaks to services in their own way.** A service needs no web server to have pages: it answers a call, and the proxy makes the web of it.
- **No file to edit, and no restart.** A door is a row, and it counts from the moment you make it.
- **One slow visitor holds up nobody.** One loop serves up to 8,192 visitors, and what a slow phone does not take is not read yet.

Others do other things better. A web server such as nginx speaks HTTP/2, is in use for many years, and knows far more settings. And the Rust proxy uses less memory after large files: 33 MB against 79 in [our measurement](11_measured.md).

## How far it is

It is new, and it is in use: the website [bloodos.twin.tf](https://bloodos.twin.tf/) and four other sites go through it since 30 December 2026, with `https`. The certificates that they use now were still asked for by the Rust proxy.

| Works | Not yet, or with care |
|---|---|
| doors of nine kinds, for http and WebSockets | certificates were tested against Let's Encrypt staging; this proxy did not ask for a production certificate yet |
| the same answers as the Rust proxy, on 306 requests, but for [what we chose otherwise](10_what_differs.md) | TLS by AWS-LC; the code that connects Blood to it is new and not audited |
| certificates that come and are renewed by themselves, in a test with a small authority of our own | TLS 1.3 only, and HTTP/1.1 only |
| pages of a service on another Hero. Our website uses it, and no test covers it | WebSocket calls to another Hero go as a stranger |

**A door to another Hero is different:** there your visitors may do what that Hero allows your router. So its owner should allow little. See [A service of another Hero](04_services.md#a-service-of-another-hero).

## Where to go

| You want to | Read |
|---|---|
| install it, and open a first door | [Install and run](02_run.md) |
| know what a door can do | [Doors](03_doors.md), [Pages, calls and files of a service](04_services.md) |
| do one thing, step by step | [Recipes](06_recipes.md) |
| have `https` | [Certificates](07_certificates.md) |
| know what it refuses, and what you must look at | [Security](08_security.md) |
| know how it is made, and how fast it is | [How it works](09_how_it_works.md), [Measured](11_measured.md) |
| come from the Rust proxy | [What differs](10_what_differs.md) |
| repair something | [When it fails](12_when_it_fails.md) |
| call it from a program | [The methods](05_methods.md), [Schemas](14_schemas.md) |
