#!/bin/sh
set -eu
cd "$(dirname "$0")/../Config"
export DOTNET_ROLL_FORWARD=Major
dotnet ../Tools/Luban/Luban.dll -t client -c cs-simple-json -d json --conf luban.conf \
 -x outputCodeDir=../Assets/Runtime/Generated \
 -x outputDataDir=../Assets/Bundles/Config
