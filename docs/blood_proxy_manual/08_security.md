# Security

**The proxy lets strangers in, so it promises little and believes nobody.** It decides which name leads where. What a stranger may see there is up to the service.

## Who may do what

| Who | May |
|---|---|
| a visitor | go through open doors, as a stranger |
| who has the login of a door with a password | anything: for the router they are this Hero itself |
| somebody who can call the service through the router | read doors, listeners, certificates and checks |
| the machine itself, and the admins of the router | read settings, and change anything |

A visitor cannot change a door through a door: the proxy passes everybody on as nobody.

## What it refuses

- **What a visitor says about who they are.** `X-Hero-*`, `X-Proxy-*`, `X-Forwarded-*` and `X-Real-IP` are taken away, also when written with `_`. Only an address in `trusted_upstreams` is believed about who the visitor is.
- **A path that can be read in two ways:** `..`, `//`, a coded `/` or `\`, a broken escape. 400, and never put right.
- **Two `Host` headers** in one request, and a head above 64 kB or 128 headers.
- **A public door to the whole router.** Behind the router is every service, also those that ask nobody who they are. The door must name what it gives: [Public names](03_doors.md#public-names).
- **`*.localhost` from another machine.** Those doors are for who sits here.
- **A WebSocket for calls, opened by a page of another site.**
- **A link that leads out of a folder.**

## What to look at yourself

- **`Forwarded`, `Cookie` and `Authorization` go on as they come.** A web server that believes the header `Forwarded` believes the visitor.
- **`X-VID` goes on too**, so a visitor chooses the vault. Set `context` on the door to choose it yourself.
- **`/health` and `/_ping` answer strangers** on names without a web server or service of their own. They say the version, and `/health` also whether the router is well.
- **A door to another Hero calls as your router.** Its grant there is what visitors get: [A service of another Hero](04_services.md#a-service-of-another-hero).
- **With `allowed_methods`, list only what everybody may do.**
- **There is no limit on requests for each visitor**, and no list of addresses to keep out.
- **The TLS is AWS-LC, and the code that connects Blood to it is not audited.** It is used by a listener with certificates and by a door to an `https` server, and not by plain doors or behind a gateway.

- **A door with a password is as strong as that password.** Behind it are all services, a terminal too. The setting `logins` has a salted SHA-256 of it, which does not protect a short one from who can read the setting.
- **`trusted_upstreams` is believed about the address, https and the name.** Name only a front that writes these itself.

## What it keeps

It writes a line for each answer of 400 and above, without what comes after `?`, and at most 50 lines a second. It sets no cookies. The keys of certificates are files that only this user can read.
