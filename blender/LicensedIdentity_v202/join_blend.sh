#!/bin/bash
# join_blend.sh: rebuild the packed film from its <100 MB parts (GitHub file limit) and verify it
D=$(cd "$(dirname "$0")" && pwd)
cat "$D"/blend_parts/LicensedIdentity_v202.blend.part_* > "$D/LicensedIdentity_v202.blend"
echo "a33feebdf67978723c2cf1ad1cd18bb643bf2aa5c9a5fbde1842d744f28fc0ae  $D/LicensedIdentity_v202.blend" | sha256sum -c -
