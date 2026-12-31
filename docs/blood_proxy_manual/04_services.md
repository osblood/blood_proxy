# Pages, calls and files of a service

**A service has no web server of its own: the proxy speaks HTTP for it**, and calls it over `rpc_bin.sock`. A service of this Hero is always called as a stranger. One of another Hero is called as our router: see the end of this page.

The **Services** tab in Hero Navigator lists every discovered Hero service, shows whether it can publish pages (`http_rpc`) or files (`vfs`), reports live socket health, and lets you close a service to visitors (`503`) during maintenance without editing its doors.

<!-- mdbooklet:image width="100%" align="center" caption="Services tab in Hero Navigator: discovered Hero services, publishable target kinds, live probe status, and one-click visitor maintenance controls" -->
![Services tab in Hero Navigator](img/05_services.png)

## Pages: `http_rpc`

For a service with the domain `http`, such as `blood_publisher`. Only that domain is called, so the door opens nothing else.

- Bodies go in parts of 1 MiB. An upload is at most 64 MiB.
- An answer that goes on and on (`text/event-stream`) passes as it comes.
- `Authorization` reaches the service: it can have logins of its own.

## Calls and live streams

With `allowed_methods` the door also takes a WebSocket, on any path. The service needs nothing for it. Messages are JSON-RPC 2.0, one call each:

```text
-> {"jsonrpc":"2.0","id":1,"method":"books.book_list","params":{"filter":{}}}
<- {"jsonrpc":"2.0","id":1,"result":[..]}

-> {"jsonrpc":"2.0","id":2,"method":"follow","params":{"method":"run.run_follow","params":{"run_sid":"0a"}}}
<- {"jsonrpc":"2.0","id":2,"result":true}
<- {"jsonrpc":"2.0","method":"event","params":{"follow":2,"event":"run.event","data":{..}}}
<- {"jsonrpc":"2.0","method":"end","params":{"follow":2}}

-> {"jsonrpc":"2.0","id":3,"method":"unfollow","params":{"follow":2}}
```

- **List only what everybody may do.**
- A stream is given only when every method with the same stream is listed, and when what narrows it is said.
- A page of another site is refused (403).
- At most 32 calls and streams at a time on one connection, and 1 MiB for a message.

## Files: `vfs`

For a service with the shared domain `vfs`, such as the foundry. The first part of the path is a file system of the service.

```bash
curl https://files.example.com/                                  # one name a line
curl -H 'accept: application/json' https://files.example.com/docs/
curl -C - -O https://files.example.com/docs/guide.pdf            # go on with a download
```

The same address opens in a browser, and as a network drive (WebDAV). It only reads: a change is 405. What the service does not show to everybody is not there.

## A service of another Hero

Write the Hero before the service, by the name that your router has for it or by its router key of 64 characters:

```bash
hproxy open friend.example.org friend/blood_whiteboard
```

**On the other Hero we are your router, not a stranger.** The router there looks at the grant that it has for the key of your router. No grant: the visitor gets an error, 503 for a page. The admin there gives it, for this service and only for the domain `http` (pages) or `vfs` (files):

```json
{"subject":"<the key of your router>","admin":false,
 "access":[{"service":"blood_whiteboard","domain":"http","method":"*"}]}
```

That is the value of `data` for the method `remoting.access_grant_set` of their router.

- **Whatever your router may read there, every visitor of this door can read.** For files that counts most: ask for a grant that is no wider than what may be public.
- The door calls only the domains `http` and `vfs`, whatever else the grant allows. In a request for a page, `X-Hero-Person` is still empty, so the service can see that it is a visitor.
- Calls over a WebSocket (`allowed_methods`) and the live stream of a page still go as a stranger, and get nothing from this grant.

No test of the repo covers this kind of door yet. The website of Blood OS uses one.
