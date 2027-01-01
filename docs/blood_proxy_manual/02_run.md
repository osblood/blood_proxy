# Install and run

**You build it from its repo, and it starts under `hero_proc`.** You need a Hero with `hero_proc` and `hero_router` running, and the repos `blood_proxy`, `blood_lib` and `blood_oschema` beside each other in `~/hero/code`. The first build also installs Blood 0.0.29 when it is not there.

```bash
make run              # build, install in ~/hero/bin, start under hero_proc
hproxy --status       # does it run?
hproxy --version
```

At the first start it makes 45 doors under `.localhost` (`code.localhost`, `api.localhost` and so on) and one listener on `[::]:8080`. What you remove stays away. When `hero_proxy` is on the same machine, the listener is made but not started, for both cannot have the port.

## 5-Minute Walkthrough

You can publish your first static site or service in five minutes using either the **Proxy** app in Hero Navigator (`hnav`) or the `hproxy` CLI — changes take effect immediately without restarting.

### 1. Open the Proxy app in Hero Navigator

Open **Proxy** from the Navigator sidebar (under *Platform*), or launch the bundled happ directly against your running service:

```bash
hnav --app services/hero_proxy/happs2/proxy
```

The **Doors** tab lists every configured domain, its target, its kind (*Folder*, *Pages of a service*, *Files of a service*, *Web server*, *Redirect*, *Through the router*), its audience (*Everybody* or *This machine*), and its state (*Open*, *Closed*, or *Off*).

### 2. Publish a friendly domain to a static folder

To serve a folder of HTML, CSS, or documentation files at `docs.localhost` (local only, works without DNS) or `docs.example.org` (public DNS pointing to your Hero):

1. Click **+ New door** in the top-right corner of the **Doors** tab (or run `hproxy folder docs.localhost /srv/www/docs`).
2. Enter the **Name** (for example `docs.example.org` or `docs.localhost`) and leave **Only below this path** empty to cover the whole host.
3. Choose **A folder** under **Leads to**, and enter the absolute folder path in **Where** (for example `/srv/www/docs`).
4. Optionally enable **Show a list of the files where a folder has no index.html** (`browse`) and **Send visitors to https** (`https_redirect`), then click **Make the door**.

Click any row in the Doors table to open its detail drawer, copy the full URL, temporarily switch the door off, or edit its fields.

<!-- mdbooklet:image width="100%" align="center" caption="Door detail drawer in Hero Navigator: inspecting the static folder door docs.example.org with one-click Copy, Edit, Switch off, and Remove actions" -->
![Door detail drawer for docs.example.org](img/02_door_detail_static.png)

<!-- mdbooklet:image width="100%" align="center" caption="Door editor modal in Hero Navigator: configuring a static folder target, directory browsing, open/closed mode, and HTTPS redirect" -->
![Door editor modal for a static folder door](img/03_door_editor_modal.png)

### 3. Combine open doors with a closed (`deny`) catch-all

Every door is either **Open** (`auth_mode = none`), **Closed** (`auth_mode = deny`, answers 404 just like an unknown name), or **Off** (`enabled = false`).

When exposing a public domain such as `example.org`, create open doors only for the exact subdomains you intend to publish (such as `docs.example.org` and `books.example.org`), then add a wildcard door for `*.example.org` with **Closed: say that nothing is there** checked. Unknown subdomains immediately receive `404` instead of falling through.

```bash
hproxy folder docs.example.org /srv/www/docs
hproxy open books.example.org blood_publisher
hproxy doors
hproxy check
```

### 4. Verify listeners and health

Switch to the **Listeners** tab to confirm that at least one port (such as `[::]:8080`, or `[::]:80` and `[::]:443` for public HTTPS) shows **Listens**, then run **Check now** on the **Checks** tab (or `hproxy check` in a terminal) to verify ports and backend sockets.

## Commands

| Command | Does |
|---|---|
| `hproxy doors` | the names, and where each leads |
| `hproxy open NAME SERVICE` | a door to a service that answers pages itself |
| `hproxy page NAME SERVICE [ONLY]` | a door to the page that the router has of a service, such as an app in WebAssembly. `ONLY` names the services it may call, as `a,b`: a public name needs it |
| `hproxy guard NAME SERVICE USER` | the same page behind a name and a password, read from standard input. Who has them may do all that this Hero may |
| `hproxy login NAME USER` | another password for that door, or one more user |
| `hproxy folder NAME DIR` | a door to the files of a folder |
| `hproxy close SID` | takes a door away |
| `hproxy listeners` | where visitors come in; `*` is open |
| `hproxy listen ADDRESS` | opens one now, and at each start: `[::]:8080`, `127.0.0.1:8090` |
| `hproxy listen ADDRESS --certificates` | the same with TLS, and certificates of Let's Encrypt: [Certificates](07_certificates.md) |
| `hproxy certificates` | the names that have one, and what is wrong with the others |
| `hproxy unlisten SID` | takes one away |
| `hproxy services` | what can be behind a door |
| `hproxy check` | what does not work |

<!-- mdbooklet:avoid-break-start -->

These are the same in every Hero app:

| Command | Does |
|---|---|
| `--start` `--stop` `--restart` | under `hero_proc`, or in `screen` when that does not answer |
| `--status` `--health` `--list` | does it run, does it answer, what runs of it. `--json` for a script |
| `--logs -n 200`, `--logs -f` | the last lines, or follow |
| `--version` `--info` `--meta` | who it is, and which schemas and screens are inside |
| `--delete` | stops it and takes it out of `hero_proc`. Doors and app stay |
| `--server` | runs it here, in the foreground |

<!-- mdbooklet:avoid-break-end -->

## Where things are

| What | Where |
|---|---|
| methods | `~/hero/var/sockets/local/blood_proxy/rpc_bin.sock`; as JSON through the router, `/local/blood_proxy/api/proxy/rpc` |
| doors, listeners, settings | one SQLite file in `~/hero/var/blood_proxy/` |
| certificates and their keys | `~/hero/var/blood_proxy/certificates/`, for this user only. Copy it with the rest, but show it to nobody |
| log | `hproxy --logs` |

There is no configuration file. A change works at once, without a restart.

## A port below 1024

Linux gives those only to root. Give the app the right to them. A new file does not have it, so do this again after each install, and then restart:

```bash
sudo setcap cap_net_bind_service=+ep ~/hero/bin/hproxy
```

## The log

One line for every answer of 400 and above: status, method, address and time until the answer. What comes after `?` is left out, and so are parts of a path that let somebody in. At most 50 lines a second.

```text
503 GET shop.localhost/cart 2 ms
```
