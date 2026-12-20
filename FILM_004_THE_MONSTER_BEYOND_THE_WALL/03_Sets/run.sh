#!/bin/bash
# Run a set script headless (software Vulkan for the compositor/EEVEE):  ./run.sh build_forest_road.py [ids...]
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json; unset VK_DRIVER_FILES
S=$1; shift
exec /opt/bin/blender -b --gpu-backend vulkan -P "$(dirname "$0")/$S" -- "$@"
