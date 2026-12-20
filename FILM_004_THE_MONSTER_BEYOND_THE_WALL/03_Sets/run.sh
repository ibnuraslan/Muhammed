#!/bin/bash
# headless Blender in the cloud container: GPU module on lavapipe (Vulkan CPU driver). Usage: 03_Sets/run.sh <script.py> -- args
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
BL=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
exec "$BL" -b --gpu-backend vulkan -P "$@"
