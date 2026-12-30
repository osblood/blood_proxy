#!/usr/bin/env bash
# Inside a box. Every line it prints is JSON, but for what goes wrong.
#   measure.sh start hero_proxy|hproxy                 starts all of it, makes the doors, and how long the proxy took
#   measure.sh run WHO CASE CONNECTIONS SECONDS        one run of load
#   measure.sh hold WHO CONNECTIONS                    memory with many visitors who do nothing
# The proxy has processors 2,3,10,11 (two whole cores), the load 6,7,14,15, all that is behind the proxy 4,5,12,13.
set -euo pipefail
SOCKETS=$HOME/hero/var/sockets/local
ROUTER=$SOCKETS/hero_router/rpc.sock
service() { hero_proc -q service add "$1"; hero_proc -q service add-job "$1" "$1" --exec "exec taskset -c $3 $2" --restart always; hero_proc -q service start "$1"; }
until_ok() { for _ in $(seq 1500); do "$@" >/dev/null 2>&1 && return 0; sleep 0.02; done; echo "never good: $*" >&2; return 1; }
rpc() { curl -sS -m 20 --unix-socket "$ROUTER" "http://x/local/$1/api/proxy/rpc" -H 'content-type: application/json' -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"$2\",\"params\":$3}"; }
answers() { rpc "$1" domain_list '{}' | jq -e .result; }
proxy() { pgrep -o -x 'hero_proxy|hproxy'; }
upstream() { pgrep -o -f '^load serve|^/opt/hero/bin/load serve'; }
ticks() { sed 's/.*) //' "/proc/$1/stat" | awk '{print $12 + $13}'; }
mem() { awk -v k="$2" '$1 == k ":" {print $2 / 1024}' "/proc/$1/status"; }
now() { date +%s%N; }
case $1 in
start)
  mkdir -p "$HOME/www" "$HOME/hero/code"; head -c 4096 /dev/urandom > "$HOME/www/small.bin"; head -c 1048576 /dev/urandom > "$HOME/www/big.bin"
  until_ok hero_proc system ping
  service hero_router "/opt/hero/bin/hero_router --server" 4,5,12,13
  service hero_foundry "/opt/hero/bin/hero_foundry --server" 4,5,12,13
  until_ok curl -sSf -m 3 --unix-socket "$ROUTER" http://x/health
  until_ok test -S "$SOCKETS/hero_foundry/rpc_bin.sock"
  mkdir -p "$SOCKETS/test_upstream"
  service upstream "/opt/hero/bin/load serve 8090 $SOCKETS/test_upstream/rpc.sock" 4,5,12,13
  T=$(now); service proxy "${QUIET:+env RUST_LOG=off }/opt/hero/bin/$2 --server" 2,3,10,11; until_ok curl -sSf -m 3 http://127.0.0.1:8080/_ping; ms=$((($(now) - T) / 1000000))
  name=$2; [ "$2" = hproxy ] && name=blood_proxy
  until_ok answers $name
  while read -r door; do
    got=$(rpc $name domain_add "{\"params\":$door}"); jq -e .result.sid <<<"$got" >/dev/null || { echo "$door: $got" >&2; exit 1; }
  done <<EOF
{"domain":"http.localhost","target_type":"http","target":"http://127.0.0.1:8090"}
{"domain":"unix.localhost","target_type":"socket","target":"$SOCKETS/test_upstream/rpc.sock"}
{"domain":"dir.localhost","target_type":"dir","target":"$HOME/www"}
{"domain":"go.localhost","target_type":"redirect","target":"http://http.localhost/there"}
EOF
  P=$(proxy); sleep 3; a=$(ticks "$P"); sleep 5
  jq -nc --argjson ms $ms --argjson i $(($(ticks "$P") - a)) --argjson r "$(mem "$P" VmRSS)" --argjson n "$(mem "$P" RssAnon)" --argjson t "$(awk '/^Threads/ {print $2}' "/proc/$P/status")" --argjson s "$(stat -Lc %s "/opt/hero/bin/$2")" \
    '{start_ms:$ms, idle_cpu_percent:($i / 5), idle_rss_mb:$r, idle_anon_mb:$n, threads:$t, program_mb:($s / 1048576)}' ;;
run)
  who=$2 what=$3 conns=$4 secs=$5 host=http.localhost path=/b100; more=()
  case $what in
  small) ;;
  socket) host=unix.localhost ;;
  new) more=(close) ;;
  answer_64k) path=/b65536 ;;
  answer_1m) path=/b1048576 ;;
  body_64k) more=(post=65536) ;;
  text_20k) path=/20000; more=(gzip) ;;
  file_4k) host=dir.localhost path=/small.bin ;;
  file_1m) host=dir.localhost path=/big.bin ;;
  redirect) host=go.localhost path=/ more=(want=303) ;;
  api) host=api.localhost path=/local/hero_proc/api/system/openrpc.json ;;
  *) echo "no case $what" >&2; exit 2 ;;
  esac
  P=$(proxy) U=$(upstream)
  a=$(ticks "$P") u=$(ticks "$U")
  out=$(taskset -c 6,7,14,15 load run "$host" "$path" "$conns" "$secs" 8080 "${more[@]}") || { echo "$out" >&2; exit 1; }
  b=$(ticks "$P") v=$(ticks "$U")
  [ "$(proxy)" = "$P" ] || { echo "the proxy was started again" >&2; exit 1; }
  # The processor time is of the warming up too: half a second more than the answers that are counted.
  jq -c --arg r "$who" --arg c "$what" --argjson n "$conns" --argjson u $((b - a)) --argjson v $((v - u)) --argjson s "$secs" --argjson m "$(mem "$P" VmRSS)" \
    '. + {proxy:$r, case:$c, conns:$n, cpu_us:(if .good > 0 then $u * 10000 / (.good * ($s + 0.5) / $s) else 0 end), cores:($u / 100 / ($s + 0.5)), behind_cores:($v / 100 / ($s + 0.5)), rss_mb:$m}' <<<"$out" ;;
hold)
  P=$(proxy); before=$(mem "$P" VmRSS)
  load hold http.localhost "$3" 6 8080 > "$HOME/held" & sleep 4
  jq -c --arg r "$2" --argjson b "$before" --argjson m "$(mem "$P" VmRSS)" --argjson t "$(awk '/^Threads/ {print $2}' "/proc/$P/status")" '. + {proxy:$r, before_mb:$b, held_mb:$m, held_threads:$t}' "$HOME/held"; wait ;;
esac
