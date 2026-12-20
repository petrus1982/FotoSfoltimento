#!/usr/bin/env bash
# Reconstruct the standard Gradle project from the publicly tracked raw files.
set -euo pipefail
cd "$(dirname "$0")"
base=app/src/main
mkdir -p "$base/java/it/pietromorena/fotosfoltimento/mobile" "$base/res/values" "$base/res/drawable" tests
cp MainActivity.java Matcher.java "$base/java/it/pietromorena/fotosfoltimento/mobile/"
cp AndroidManifest.xml "$base/"
cp styles.xml "$base/res/values/"
cp logo.png "$base/res/drawable/"
cp app-build.gradle app/build.gradle
cp MatcherTest.java tests/
printf 'Standard Gradle project prepared. Use gradle :app:assembleRelease or Android Studio.\n'
