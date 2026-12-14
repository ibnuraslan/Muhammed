#!/bin/bash
# Downloads MPFB 2 (MakeHuman Plugin for Blender, GPL-3.0) from the official Blender extensions site.
set -e
cd "$(dirname "$0")"
mkdir -p ../.cache
[ -f ../.cache/mpfb.zip ] || curl -sfL -o ../.cache/mpfb.zip \
  "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip"
echo "MPFB ready: $(cd ..; pwd)/.cache/mpfb.zip"
