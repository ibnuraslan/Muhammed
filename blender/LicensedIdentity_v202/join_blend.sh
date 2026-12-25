#!/bin/bash
# join_blend.sh: rebuild the packed film from its <100 MB parts (GitHub file limit) and verify it
D=$(cd "$(dirname "$0")" && pwd)
cat "$D"/blend_parts/LicensedIdentity_v202.blend.part_* > "$D/LicensedIdentity_v202.blend"
echo "419b8f3f370dcf5db2118d494e418b50daa2d4b19439745d52287192116cd0a4  $D/LicensedIdentity_v202.blend" | sha256sum -c -
