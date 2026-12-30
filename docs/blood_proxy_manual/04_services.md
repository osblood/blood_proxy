# Pages, calls and files of a service

A service has no web server of its own (*Take HTTP out of a Hero service*). The proxy speaks HTTP for it, and calls it over `rpc_bin.sock`. It always calls as a stranger, never as this Hero.

## Pages: `http_rpc`

For a service with the domain `http`, such as `blood_publisher`. Only that domain is called, so the door opens nothing else.

- Bodies go in parts of 1 MiB. An upload is at most 64 MiB.
- An answer that goes on and on (`text/event-stream`) passes as it comes.
- `Authorization` reaches the service: it can have logins of its own.
- On another Hero, the router there must let ours call `http.*`.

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
