#!/usr/bin/env bash
# The installed program as a real service, under hero_proc and with the real hero_router. First: make run.
# It makes doors named test-*.localhost and a listener on 127.0.0.1:18941, and takes them away again.
# The Rust hero_proxy, if it runs here, is not touched.
set -euo pipefail
cd "$(dirname "$0")/.."
bin=${PATH_BIN:-$HOME/hero/bin}/hproxy
sockets=${PATH_SOCKETS:-$HOME/hero/var/sockets}/local
at=127.0.0.1:18941
fail() { echo "WRONG: $*" >&2; exit 1; }
code() { local c=0; "$bin" "$@" >/dev/null 2>&1 || c=$?; echo $c; }
rpc() { curl -sS -m 30 --unix-socket "$sockets/hero_router/rpc.sock" http://x/local/blood_proxy/api/proxy/rpc -H 'content-type: application/json' -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"$1\",\"params\":$2}"; }
get() { local name=$1 path=$2; shift 2; curl -sS -m 30 -H "Host: $name.localhost" "$@" "http://$at$path"; }
status() { get "$@" -o /dev/null -w '%{http_code}'; }
is() { [ "$2" = "$3" ] || fail "$1: '$2', not '$3'"; }
door() { rpc domain_add "{\"params\":$1}" | jq -er .result.sid || fail "no door: $1"; }
clean() {
  rpc domain_list '{}' | jq -r '.result[] | select(.domain | startswith("test-")) | .sid' | while read -r s; do rpc domain_remove "{\"sid\":\"$s\"}" >/dev/null; done
  rpc listener_list_full '{}' | jq -r --arg a $at '.result[] | select(.address == $a) | .sid' | while read -r s; do rpc listener_remove "{\"sid\":\"$s\"}" >/dev/null; done
  rpc endpoint_start '{"name":"hero_proc"}' >/dev/null
}

is "--status" "$(code --status)" 0
is "a wrong command" "$(code --nonsense)" 2
# After a restart of the router or of us it takes a moment until it finds us.
for _ in $(seq 100); do rpc domain_list '{}' | jq -e .result >/dev/null 2>&1 && break; sleep 0.1; done
clean
trap clean EXIT
"$bin" listen $at >/dev/null

# Each kind of door.
"$bin" folder test-dir.localhost "$PWD/docs" >/dev/null
is "a file" "$(get test-dir /desktop_guide.md | sha1sum)" "$(sha1sum < docs/desktop_guide.md)"
is "a part of it" "$(get test-dir /desktop_guide.md -r 2-6)" "$(head -c 7 docs/desktop_guide.md | tail -c 5)"
is "out of the folder" "$(status test-dir /..%2fMakefile --path-as-is)" 400
is "a name without a door" "$(status test-none /)" 404
door '{"domain":"test-go.localhost","target_type":"redirect","target":"http://test-dir.localhost/x"}' >/dev/null
is "a redirect" "$(get test-go / -o /dev/null -w '%{http_code} %{redirect_url}')" "303 http://test-dir.localhost/x"
door "{\"domain\":\"test-http.localhost\",\"target_type\":\"http\",\"target\":\"http://$at\"}" >/dev/null
is "a web server" "$(status test-http /_ping)" 200
door '{"domain":"test-api.localhost","target_type":"router_ui","target":"unix:hero_router/rpc.sock","rewrite":"api"}' >/dev/null
is "a call through the router" "$(get test-api /hero_proc/api/system/rpc -d '{"jsonrpc":"2.0","id":1,"method":"ping","params":{}}' | jq .result)" true

# The page of a service, with its files, its calls and its streams through one door. The Navigator, where it is installed.
"$bin" page test-page.localhost blood_navigator >/dev/null
is "a call of a page" "$(get test-page /local/hero_proc/api/system/rpc -d '{"jsonrpc":"2.0","id":1,"method":"ping","params":{}}' | jq .result)" true
if page=$(ls -d "${PATH_VAR:-$HOME/hero/var}"/www/blood_navigator/ui/app-*/ 2>/dev/null | tail -1) && [ -n "$page" ]; then
  is "a page" "$(get test-page / | grep -c '<base href="/">')" 1
  is "its WebAssembly" "$(status test-page "/$(basename "$page")/surface.wasm") $(get test-page "/$(basename "$page")/surface.wasm" -o /dev/null -w '%{content_type}')" "200 application/wasm"
  is "all of it" "$(get test-page "/$(basename "$page")/surface.wasm" | sha1sum)" "$(sha1sum < "$page/surface.wasm")"
fi
"$bin" page test-page.example.com blood_navigator >/dev/null 2>&1 && fail "a public name got a page that may call every service"

closed=$(door '{"domain":"test-shut.localhost","target_type":"dir","target":"/","auth_mode":"deny"}')
is "a closed door" "$(status test-shut /etc/hostname)" 404

# TLS, with a certificate that is good and one that is for another name.
door '{"domain":"test-tls.localhost","target_type":"https","target":"https://forge.ourworld.tf"}' >/dev/null
is "a web server over TLS" "$(status test-tls /robots.txt | cut -c1)" "$(curl -s -m 30 -o /dev/null -w '%{http_code}' https://forge.ourworld.tf/robots.txt | cut -c1)"
is "health of the router" "$(curl -sS http://$at/health.json | jq .router_healthy)" true

# What must be refused.
rpc domain_add '{"params":{"domain":"test-all.example.com","target_type":"router_ui","target":"unix:hero_router/rpc.sock","rewrite":"api"}}' | jq -e .error >/dev/null || fail "a public name got the whole router"
rpc domain_add '{"params":{"domain":"test-dir.localhost","target_type":"dir","target":"/"}}' | jq -e .error >/dev/null || fail "two doors for one address"

# A service that is closed to visitors.
rpc endpoint_stop '{"name":"hero_proc"}' >/dev/null
is "a service that is closed" "$(status test-api /hero_proc/api/system/openrpc.json)" 503
rpc endpoint_start '{"name":"hero_proc"}' >/dev/null
is "and open again" "$(status test-api /hero_proc/api/system/openrpc.json)" 200

# A change works at once, and all is there after a restart.
rpc domain_update "{\"params\":{\"sid\":\"$closed\",\"target\":\"$PWD/docs\",\"auth_mode\":\"none\"}}" >/dev/null
is "a door that was opened" "$(status test-shut /performance.md)" 200
"$bin" --restart >/dev/null
is "the same after a restart" "$(status test-shut /performance.md)" 200

"$bin" --stop >/dev/null
[ ! -e "$sockets/blood_proxy/rpc_bin.sock" ] || fail "a stopped server left its socket"
curl -s -m 2 http://$at/ >/dev/null && fail "a stopped server still listens"
is "--status of a stopped service" "$(code --status)" 3
"$bin" --start >/dev/null
for _ in $(seq 50); do [ "$(rpc domain_list '{}' | jq 'has("result")')" = true ] && break; sleep 0.1; done
echo "all good"
