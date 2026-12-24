#!/bin/bash
# join_blend.sh: rebuild the packed film from its <100 MB parts (GitHub file limit) and verify it
D=$(cd "$(dirname "$0")" && pwd)
cat "$D"/blend_parts/LicensedIdentity_v201.blend.part_* > "$D/LicensedIdentity_v201.blend"
echo "45d3d3a2cf92d89f5ed17390407c8ef81cc957ebcae5f02c1b57dff9131ae4df  $D/LicensedIdentity_v201.blend" | sha256sum -c -
