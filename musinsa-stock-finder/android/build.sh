#!/usr/bin/env bash
# APK 빌드: bash android/build.sh  → dist/StockFinder.apk
set -euo pipefail
cd "$(dirname "$0")"
SDK=/usr/lib/android-sdk/platforms/android-23/android.jar
rm -rf build && mkdir -p build/gen build/obj build/assets/icons ../dist
cp ../index.html ../core.js build/assets/ && cp ../icons/icon-192.png build/assets/icons/
aapt package -f -m -J build/gen -M AndroidManifest.xml -S res -I "$SDK"
javac -nowarn --release 8 -encoding UTF-8 -classpath "$SDK" -d build/obj $(find src build/gen -name '*.java') 2>&1 | grep -v 'warning: \[options\]' || true
dalvik-exchange --dex --output=build/classes.dex build/obj
aapt package -f -M AndroidManifest.xml -S res -A build/assets -I "$SDK" -F build/unsigned.apk
(cd build && aapt add -f unsigned.apk classes.dex >/dev/null)
zipalign -f -p 4 build/unsigned.apk build/aligned.apk
if [ ! -f stockfinder.keystore ]; then
  keytool -genkeypair -keystore stockfinder.keystore -storepass stockfinder -keypass stockfinder \
    -alias stockfinder -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Stock Finder" >/dev/null 2>&1
fi
apksigner sign --ks stockfinder.keystore --ks-pass pass:stockfinder --ks-key-alias stockfinder \
  --out ../dist/StockFinder.apk build/aligned.apk
apksigner verify ../dist/StockFinder.apk && echo "OK: $(cd ..; pwd)/dist/StockFinder.apk"
