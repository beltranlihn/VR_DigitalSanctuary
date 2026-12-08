#!/bin/bash
# restaurar.sh : deja las gafas como para el publico despues de las pruebas (IP del espejo, sensor de proximidad, limites, volumen al maximo, sin el relevo)
cd "$(dirname "$0")"; export MSYS_NO_PATHCONV=1 SERIE=${SERIE:-2G97C5ZJ060218} M="$(cygpath -m "$TEMP")/gafas"; mkdir -p $M; R="$(cd ../../.. && pwd -W)"
P=com.almadigital.zemdaris; A="adb -s $SERIE"
$A shell "am force-stop $P; pkill relevo; rm -f /data/local/tmp/relevo; am broadcast -a com.oculus.vrpowermanager.prox_open; am broadcast -a com.oculus.vrpowermanager.automation_disable; setprop debug.oculus.guardian_pause 0" | grep -c completed
$A forward --remove-all
ANDROID_SERIAL=$SERIE powershell -NoProfile -ExecutionPolicy Bypass -File "$R/tools/demo/quest_ip_espejo.ps1" -IP 192.168.0.190 -Paquete $P
$A shell "input keyevent KEYCODE_WAKEUP; cmd media_session volume --stream 3 --set 15 >/dev/null; cmd media_session volume --stream 3 --get | tail -1; getprop debug.oculus.guardian_pause; ls /data/local/tmp/relevo 2>&1"
