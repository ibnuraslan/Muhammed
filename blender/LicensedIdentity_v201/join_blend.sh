#!/bin/bash
# join_blend.sh: rebuild the packed film from its <100 MB parts (GitHub file limit) and verify it
D=$(cd "$(dirname "$0")" && pwd)
cat "$D"/blend_parts/LicensedIdentity_v201.blend.part_* > "$D/LicensedIdentity_v201.blend"
echo "2f5566bb0ab62ec64b8fc4a0a6126a8a800a08dbe10dacece61c8dfac89003bd  $D/LicensedIdentity_v201.blend" | sha256sum -c -
