#!/usr/bin/env bash
# The method ids of our contract beside those of ../hero_proxy: a caller must not see a difference.
set -euo pipefail
cd "$(dirname "$0")/.."
oschema=../blood_oschema/target/bin/oschema
ours=$($oschema ids services/hero_proxy/oschemas hero_proxy | sort)
theirs=$($oschema ids ../hero_proxy/services/hero_proxy/oschemas hero_proxy | grep -v '^hero_proxy/ui/' | sort)
diff <(echo "$theirs") <(echo "$ours") && echo "all $(echo "$ours" | wc -l) method ids are those of hero_proxy"
