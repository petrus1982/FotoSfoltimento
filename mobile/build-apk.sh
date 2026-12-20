#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
SDK=${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}
: "${SDK:?Set ANDROID_SDK_ROOT to your Android SDK}"
TOOLS="$SDK/build-tools/36.0.0"
[[ -x "$TOOLS/aapt2" ]] || TOOLS="$SDK/build-tools/android-16"
JAR="$SDK/platforms/android-36/android.jar"
OUT=${1:-build/manual}
mkdir -p "$OUT"; OUT=$(realpath "$OUT"); mkdir -p "$OUT/classes" "$OUT/gen" "$OUT/dex"
"$TOOLS/aapt2" compile --dir app/src/main/res -o "$OUT/resources.zip"
sed 's/<manifest /<manifest package="it.pietromorena.fotosfoltimento.mobile" /' app/src/main/AndroidManifest.xml > "$OUT/AndroidManifest.xml"
"$TOOLS/aapt2" link -I "$JAR" --manifest "$OUT/AndroidManifest.xml" --java "$OUT/gen" --min-sdk-version 30 --target-sdk-version 36 --version-code 2 --version-name 1.0.0 -o "$OUT/unsigned.apk" "$OUT/resources.zip"
if [[ -n "${ECJ_JAR:-}" ]]; then java -jar "$ECJ_JAR" -11 -proc:none -cp "${ECJ_ANDROID_JAR:-$JAR}" -d "$OUT/classes" $(find app/src/main/java "$OUT/gen" -name '*.java'); else javac --release 11 -cp "$JAR" -d "$OUT/classes" $(find app/src/main/java "$OUT/gen" -name '*.java'); fi
"$TOOLS/d8" --lib "$JAR" --min-api 30 --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
(cd "$OUT/dex"; zip -q "$OUT/unsigned.apk" classes.dex)
"$TOOLS/zipalign" -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
# For public releases use a privately held signing key. Never commit the key or password.
: "${FSM_KEYSTORE:?Set FSM_KEYSTORE to your signing keystore}"
: "${FSM_KEY_ALIAS:?Set FSM_KEY_ALIAS to the key alias}"
: "${FSM_KEY_PASSWORD_FILE:?Set FSM_KEY_PASSWORD_FILE to a private password file}"
"$TOOLS/apksigner" sign --ks "$FSM_KEYSTORE" --ks-key-alias "$FSM_KEY_ALIAS" --ks-pass "file:$FSM_KEY_PASSWORD_FILE" --out "$OUT/FotoSfoltimento_Mobile_1.0.0.apk" "$OUT/aligned.apk"
"$TOOLS/apksigner" verify --verbose --print-certs "$OUT/FotoSfoltimento_Mobile_1.0.0.apk"
"$TOOLS/aapt2" dump badging "$OUT/FotoSfoltimento_Mobile_1.0.0.apk" | head -20
