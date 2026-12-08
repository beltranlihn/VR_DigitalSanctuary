#!/bin/bash
# Instala un paquete ZEMDARIS en las gafas principales SIN desinstalar (conserva datos) y deja la IP del espejo y el modo publico.
#   bash tools/demo/instalar_zemdaris.sh "<carpeta con el .apk y el .obb>" [serie]
export ANDROID_SERIAL=${2:-2G97C5ZJ060218} MSYS_NO_PATHCONV=1
P=com.almadigital.zemdaris; D="$1"; AQUI="$(cd "$(dirname "$0")" && pwd -W)"
adb wait-for-device
adb shell am force-stop $P
R=$(adb install -r -g "$(cygpath -w "$D")/VR_Test-arm64.apk" 2>&1); echo "$R" | tail -1
if echo "$R" | grep -q UPDATE_INCOMPATIBLE; then   # firmado en otro PC: se desinstala SOLO ZEMDARIS
  echo "firma distinta: desinstalo $P"; adb uninstall $P; R=$(adb install -g "$(cygpath -w "$D")/VR_Test-arm64.apk" 2>&1); echo "$R" | tail -1
fi
echo "$R" | grep -q Success || exit 1
adb shell mkdir -p /sdcard/Android/obb/$P
adb push "$(cygpath -w "$D")/main.1.$P.obb" /sdcard/Android/obb/$P/main.1.$P.obb || exit 1
echo "obb: $(stat -c %s "$D/main.1.$P.obb") local, $(adb shell stat -c %s /sdcard/Android/obb/$P/main.1.$P.obb | tr -d '\r') en las gafas"
powershell -NoProfile -ExecutionPolicy Bypass -File "$AQUI/quest_ip_espejo.ps1" -IP 192.168.0.190 -Paquete $P
echo "zen_mode=$(adb shell settings get global zen_mode)  $(adb shell cmd media_session volume --stream 3 --get 2>/dev/null | tail -1)"
adb shell dumpsys battery | grep level
adb shell dumpsys package $P | grep -E "lastUpdateTime"
