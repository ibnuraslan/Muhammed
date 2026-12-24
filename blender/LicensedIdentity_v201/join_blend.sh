#!/bin/bash
# join_blend.sh: rebuild the packed film from its <100 MB parts (GitHub file limit) and verify it
D=$(cd "$(dirname "$0")" && pwd)
cat "$D"/blend_parts/LicensedIdentity_v201.blend.part_* > "$D/LicensedIdentity_v201.blend"
echo "221d54a98fe8740f7c699b328cebd9b0f7cb484dcc37a00734edd7be7a3dc92f  $D/LicensedIdentity_v201.blend" | sha256sum -c -
