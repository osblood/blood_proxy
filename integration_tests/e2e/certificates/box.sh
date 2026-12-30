#!/usr/bin/env bash
# Inside the box.   names: as root, the names that are here and the authority that is trusted   start: all programs
set -euo pipefail
case $1 in
names)
  echo "127.0.0.1 books.hero-test.org wiki.hero-test.org refused.hero-test.org gone.hero-test.org" >> /etc/hosts
  cat /opt/hero/bin/ca.pem >> /etc/ssl/certs/ca-certificates.crt
  # Ports below 1024, for a user that is not root. The right goes to a copy: the program itself is only mounted.
  cp /opt/hero/bin/hproxy /usr/local/bin/hproxy
  setcap cap_net_bind_service=+ep /usr/local/bin/hproxy ;;
start)
  S=$HOME/hero/var/sockets/local
  service() { hero_proc -q service add "$1"; hero_proc -q service add-job "$1" "$1" --exec "exec $2" --restart always; hero_proc -q service start "$1"; }
  until_ok() { for _ in $(seq 300); do "$@" >/dev/null 2>&1 && return 0; sleep 0.1; done; echo "never good: $*" >&2; return 1; }
  until_ok hero_proc system ping
  service hero_router "/opt/hero/bin/hero_router --server"
  until_ok curl -sSf -m 3 --unix-socket "$S/hero_router/rpc.sock" http://x/health
  service upstream "python3 /opt/hero/bin/upstream.py 8090"
  # Two of ten nonces are refused, as happens with the real one.
  service pebble "env PEBBLE_VA_NOSLEEP=1 PEBBLE_WFE_NONCEREJECT=20 /opt/hero/bin/pebble -config /opt/hero/bin/pebble.json"
  service hproxy "env BLOOD_PROXY_TEST_AUTHORITY=https://localhost:14000/dir /usr/local/bin/hproxy --server"
  until_ok test -S "$S/blood_proxy/rpc_bin.sock"
  until_ok curl -sf --unix-socket "$S/hero_router/rpc.sock" http://x/local/blood_proxy/api/proxy/rpc -H 'content-type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"domain_list","params":{}}'
  echo started ;;
esac
