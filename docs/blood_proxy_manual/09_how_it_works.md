# How it works

**One loop has all connections; workers do what would make it wait.** So a visitor with a slow phone holds up nobody, and an open page costs no thread.

<!-- mdbooklet:image width="100%" align="center" caption="Inside hproxy: one non-blocking event loop owns all visitor connections while 128 workers handle blocking I/O" -->
![One loop owns the connections, workers do what has to wait](svg/02_inside.svg)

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
| connection to a target | 10 seconds |
| connection where nothing happens between requests | 75 seconds |
| handshake of TLS | 10 seconds |
| visitors | 8,192 at once |
| WebSockets with calls | 1,024 at once |
| lines in the log | 50 a second |

## How it is tested

| Command | Looks at |
|---|---|
| `make check` | the generated files, the linter and the unit tests. No service is needed |
| `make test-integration` | the service that runs here, with doors `test-*.localhost`, and a stop and start |
| `make test-compat` | the same requests to the Rust proxy and to this one, in a container |
| `make -C integration_tests/e2e certificates` | certificates, with a test authority. Two minutes |
| `make -C integration_tests/e2e performance` | both under the same load. It writes `docs/performance.md` |
