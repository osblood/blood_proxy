# Proxy

> The web entrance of a Hero: which name leads to what, and where visitors come in.

## Overview

The services of a Hero listen on private sockets, where no browser can come. The proxy takes visitors from the web and brings each one to the right service. A name it knows is a **door**. A door is open, closed, or off.

**The proxy knows nobody.** It tells every service that the visitor is a stranger, and what a stranger may see is up to the service. There is one exception, which you make yourself: a door with a password (`hproxy guard`). Who has that password may do all that this Hero may.

## User

Open **Proxy** in the Navigator.

| Tab | What you do there |
|---|---|
| Doors | see every address, find one, make one, switch it off, remove it |
| Listeners | see on which ports the Hero can be reached, add or remove one |
| Services | see what can be behind a door, and close a service to visitors while you repair it |
| Checks | see what does not work, and whether something listens on a port |
| Settings | say which gateway may be believed about who the visitor is |

**Make a door.** Press *New door*, give it a name, and choose what it leads to:

| Leads to | For example |
|---|---|
| Pages of a service | the books of the publisher |
| Files of a service | a drive of the foundry, to read |
| A web server | `http://127.0.0.1:3000` |
| A folder | `/home/me/site` |
| Another address | the new site of an old name |
| A page of the router | `/local/hero_code/ui` |
| Another Hero | its Mycelium address |

A name that ends in `.localhost` works at once, on this machine only. For any other name, its DNS has to lead to this Hero or to the gateway before it.

## Admin

- **Who may change it:** the machine itself, and the admins of the router. A visitor cannot, through no door.
- **https by itself:** *Listeners*, listen on `[::]:443` with *Let's Encrypt*, and on `[::]:80` too. Each door with a public name then gets a certificate, and it is renewed in time. This was tested against Let's Encrypt staging; no production certificate was asked for yet. The list below the listeners says what is wrong with a name.
- **Or behind a gateway** that has the certificates. Name its address under *Settings*, or every visitor seems to come from the gateway.
- **A public name never opens the whole router**, for that has every service behind it. The proxy refuses such a door, and says what to write instead.
- **A service on another Hero:** write `<hero>/<service>`. The router there must allow yours to call it, and every visitor of the door gets what your router may see there.
- **When a page does not load:** `hproxy check`, then `hproxy --logs`. Every answer of 400 and above is in the log, without what comes after `?` and without keys.
