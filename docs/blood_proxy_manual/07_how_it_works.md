# How it works

**One loop has all connections; workers do what would make it wait.**

| Part | File in `server/` | Does |
|---|---|---|
| the loop | `relay.blood` | reads, decides and passes on, for up to 8,192 visitors in one thread |
| the decision | `decide.blood` | from a request to an answer or a target. It touches nothing, so every rule is tested without a network |
| rules for a door | `doors.blood`, `proxy_rules.blood` | what may be stored, and what is let through |
| paths | `paths.blood` | one way to read a path; one that can be read in two ways is refused (400) |
| workers | `work.blood` | 128: names of other machines, TLS, folders, services |
| pages, files | `files.blood`, `dav.blood` | folders, and the domain `vfs` |
| WebSockets with calls | `talk.blood` | a second loop, for `allowed_methods` |
| TLS | `front.blood` | four loops for listeners with certificates. They give the first loop the same bytes in the clear |
| certificates | `certificates.blood`, `acme.blood` | one task: which names need one, asking for it, renewing it |
| the state | `keeper.blood` | open listeners and closed services |

## What follows from it

- A request to the router, a socket or a plain web server never waits for a worker. A folder, an `https` target or a service does take one. When all 128 are busy the visitor gets 503.
- A door is looked up in memory. After each change the loop gets the new doors whole.
- What a slow visitor does not take is not read from the target either: memory does not grow.
- Text is packed with gzip on the way when the visitor can read that: from files and services always, from others up to 128 kB.

## Limits

| What | Limit |
|---|---|
| head of a request | 64 kB, 128 headers |
| visitor who sends no whole head | 30 seconds |
| upload to an `http_rpc` door | 64 MiB |
| service that does not answer | 120 seconds |
| lines in the log | 50 a second |
