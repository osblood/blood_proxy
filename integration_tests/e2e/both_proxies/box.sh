#!/usr/bin/env bash
# Inside a box: both proxies beside each other, before the same router and the same services.
#   box.sh start     starts all of it. hero_proxy is on port 8080 and blood_proxy on 8081, both on 127.0.0.1
#   box.sh doors     the same extra doors in both, made with the same calls
set -euo pipefail
SOCKETS=$HOME/hero/var/sockets/local
RUST=http://127.0.0.1:8080 BLOOD=http://127.0.0.1:8081
service() { hero_proc -q service add "$1"; hero_proc -q service add-job "$1" "$1" --exec "exec $2" --restart always; hero_proc -q service start "$1"; }
until_ok() { for _ in $(seq 300); do "$@" >/dev/null 2>&1 && return 0; sleep 0.1; done; echo "never good: $*" >&2; return 1; }
# rpc SERVICE METHOD PARAMS, through the router as the owner of this Hero
rpc() { curl -sS -m 20 --unix-socket "$SOCKETS/hero_router/rpc.sock" "http://x/local/$1/api/proxy/rpc" -H 'content-type: application/json' -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"$2\",\"params\":$3}"; }
case $1 in
start)
  until_ok hero_proc system ping
  service hero_router "/opt/hero/bin/hero_router --server"
  until_ok curl -sSf -m 3 --unix-socket "$SOCKETS/hero_router/rpc.sock" http://x/health
  mkdir -p "$HOME/www/sub" "$HOME/hero/code"
  echo '<h1>index</h1>' > "$HOME/www/index.html"; echo 'a text' > "$HOME/www/sub/a b.txt"; seq 1 20000 > "$HOME/www/numbers.txt"
  head -c 3000000 /dev/zero | tr '\0' 'x' > "$HOME/www/big.bin"; printf 'body{}' > "$HOME/www/x.css"; echo secret > "$HOME/www/.hidden"
  ln -sf /etc/hostname "$HOME/www/out"; touch -d '2026-01-02 03:04:05Z' "$HOME"/www/*.* "$HOME/www/sub/a b.txt"
  service hero_foundry "/opt/hero/bin/hero_foundry --server"
  until_ok test -S "$SOCKETS/hero_foundry/rpc_bin.sock"
  service upstream "python3 /opt/hero/bin/upstream.py 8090"
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 2 -subj /CN=localhost -addext subjectAltName=DNS:localhost -keyout "$HOME/key.pem" -out "$HOME/cert.pem" 2>/dev/null
  service tls_upstream "openssl s_server -accept 8443 -www -quiet -key $HOME/key.pem -cert $HOME/cert.pem"
  service hero_proxy "/opt/hero/bin/hero_proxy --server"
  service hproxy "/opt/hero/bin/hproxy --server"
  [ -x /opt/hero/bin/hpub ] && service hpub "/opt/hero/bin/hpub --server"
  until_ok curl -sSf -m 3 $RUST/_ping
  until_ok hproxy listen 127.0.0.1:8081
  until_ok curl -sSf -m 3 $BLOOD/_ping
  # The router finds a new service a moment after it is there.
  for s in hero_proxy blood_proxy; do until_ok eval "rpc $s domain_list '{}' | jq -e .result"; done
  echo started ;;
doors)
  while read -r door; do
    for s in hero_proxy blood_proxy; do
      got=$(rpc $s domain_add "{\"params\":$door}")
      jq -e .result.sid <<<"$got" >/dev/null || { echo "$s: $door: $got" >&2; exit 1; }
    done
  done <<EOF
{"domain":"up.localhost","target_type":"http","target":"http://127.0.0.1:8090"}
{"domain":"strip.localhost","path_prefix":"/in","strip_prefix":"/in","target_type":"http","target":"http://127.0.0.1:8090/base"}
{"domain":"dir.localhost","target_type":"dir","target":"$HOME/www","browse":true}
{"domain":"plain.localhost","target_type":"dir","target":"$HOME/www/sub"}
{"domain":"deny.localhost","target_type":"http","target":"http://127.0.0.1:8090","auth_mode":"deny"}
{"domain":"down.localhost","target_type":"http","target":"http://127.0.0.1:9","unavailable_note":"back <soon>"}
{"domain":"head.localhost","target_type":"http","target":"http://127.0.0.1:8090","response_headers":"X-One: 1\nX-Two: 2"}
{"domain":"go.localhost","target_type":"redirect","target":"http://up.localhost/there"}
{"domain":"tls.localhost","target_type":"https","target":"https://localhost:8443"}
{"domain":"sock.localhost","target_type":"socket","target":"$SOCKETS/hero_router/rpc.sock"}
{"domain":"some.localhost","target_type":"router_ui","target":"unix:hero_router/rpc.sock","rewrite":"api","allowed_services":"hero_proc"}
{"domain":"calls.localhost","target_type":"router_ui","target":"unix:hero_router/rpc.sock","rewrite":"api","allowed_methods":"hero_proc.system.ping"}
EOF
  echo made ;;
esac
