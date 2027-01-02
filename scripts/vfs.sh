#!/usr/bin/env bash
# Make lib/vfs again from the contract that every service with files has
set -e
cd "$(dirname "$0")/.."
../blood_oschema/target/bin/oschema gen ../hero_lib_osis/services/vfs/oschemas vfs lib/vfs vfs
rm -f lib/vfs/vfs_live.blood
