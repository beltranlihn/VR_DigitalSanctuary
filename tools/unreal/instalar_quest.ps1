# instalar_quest.ps1 - instala el ultimo APK de la Obra (+ OBB) en el Quest conectado por USB, lo lanza ~60 s
# para ver que llega al Hall sin errores, y lo deja CERRADO con el visor en estado normal.
#   powershell -File tools/unreal/instalar_quest.ps1              (paquete com.almadigital.soulcharger)
#   powershell -File tools/unreal/instalar_quest.ps1 -Variante v2 (paquete com.almadigital.soulchargerv2, convive con el otro)
#   powershell -File tools/unreal/instalar_quest.ps1 -Variante demo (paquete com.almadigital.soulchargerdemo, carpeta Android_Demo;
#       en vez del Hall espera que cargue L_Demo_Menu; -Marcador '<regex>' cambia esa senal, p. ej. un PrintString del menu)
#   -Variante demobi (24-10, feria): la demo bilingue (ENGLISH/ESPANOL), paquete com.almadigital.soulchargerdemobi, carpeta Android_DemoBi.
#   -Variante almalab (2026-11-21): Alma Lab, paquete com.almadigital.almalab, carpeta Android_AlmaLab; espera que cargue Test_AlmaLab.
#   -Variante entornolomas (2026-11-21): Entorno Lomas, paquete com.almadigital.entornolomas, carpeta Android_EntornoLomas;
#       espera que cargue Test_EntornoLomas (y muestra las lineas "LOMAS PERF").
#   -Variante metaballmesh (2026-11-23): Metaball Mesh, paquete com.almadigital.metaballmesh, carpeta Android_MetaballMesh;
#       espera que cargue Test_MetaballMesh.
#   -Variante entornoelegante (2026-11-23): Entorno Elegante + metaball de malla, paquete com.almadigital.entornoelegante,
#       carpeta Android_EntornoElegante; espera que cargue Test_EntornoElegante.
#   -Variante zemdaris (2026-12-08): ZEMDARIS VR, paquete com.almadigital.zemdaris, carpeta Android_Zemdaris; espera que cargue L_Zem_Menu.
#   -Simular: solo muestra paquete, carpeta, APK, OBB y destino en el visor; no toca adb.
# Antes: python tools/unreal/empaquetar_obra.py [--variante v2|demo]. El visor tiene que estar conectado y con depuracion USB.
# Si el OBB no queda (secure_mkdirs): abre la app una vez para que el sistema cree la carpeta y repite el push.
#   -SinLanzar (22-10, feria): solo instala APK + OBB; no abre la app ni toca el sensor de proximidad ni el guardian (al final
#       el flujo normal hace automation_disable, que deshace el "pantalla siempre encendida" de prox_close).
#   -Variante v6 (2026-11-21): Soul Charger V6 (docs/obra-v6/PLAN-DESARROLLO-V6.md 5.2), paquete com.almadigital.soulchargerv6,
#       carpeta Android_ObraV6; espera la marca "V6 FASE 1" (el Hall). Antes de instalar mira si hay una app en primer plano
#       que no sea del sistema (alguien usando el visor): si la hay, no instala ni lanza (sale con codigo 2).
#   -Variante v7 (2026-11-23): Soul Charger V7 (docs/obra-v7/PLAN-V7.md 6), paquete com.almadigital.soulchargerv7, carpeta
#       Android_ObraV7; espera "OBRA: Hall - inicio" (el director V7 es un duplicado del de la Obra) y, como v6, no instala si
#       el visor esta en uso. Solo con la orden del director (duda D9).
param([ValidateSet("obra", "v2", "demo", "demobi", "v6", "v7", "almalab", "entornolomas", "metaballmesh", "entornoelegante", "v7galeria", "v7mind", "zemdaris")][string]$Variante = "obra", [string]$Marcador = "", [switch]$Simular, [switch]$SinLanzar)
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
# $marca = linea de logcat que confirma que arranco; $resumen = lineas que se muestran al final; $meta = como se llama ese punto
$marca = "HALL: modo 1 paso 1\b"; $resumen = "OBRA CONFIG|partitura cargada|OBRA: aviso|OBRA: Hall - inicio|HALL: modo 1 paso 1\b"; $meta = "HALL"
if ($Variante -eq "v2") { $pkg = "com.almadigital.soulchargerv2"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_ObraV2" }
elseif ($Variante -eq "v6") {
  $pkg = "com.almadigital.soulchargerv6"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_ObraV6"
  $marca = "V6 FASE 1\b"; $resumen = "V6 FASE|V6 CELL|V6 CONFIG|partitura"; $meta = "HALL (V6)"
}
elseif ($Variante -eq "v7") {
  # 2026-11-23: el director V7 (BP_ObraV7_SC) es un duplicado de BP_Obra_SC: escribe las mismas marcas OBRA.
  $pkg = "com.almadigital.soulchargerv7"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_ObraV7"
  $marca = "OBRA: Hall - inicio"; $resumen = "OBRA CONFIG|partitura cargada|OBRA: aviso|OBRA: Hall - inicio|ObraV7"; $meta = "HALL (V7)"
}
elseif ($Variante -eq "almalab") {
  # 2026-11-21: Alma Lab (solo Test_AlmaLab). Llega cuando el panel prende el laser (el log de la demo no aplica).
  $pkg = "com.almadigital.almalab"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_AlmaLab"
  $marca = "seconds to LoadMap\(.*Test_AlmaLab"; $resumen = "ALMALAB:|seconds to LoadMap\(.*Test_AlmaLab"; $meta = "ALMA LAB"
}
elseif ($Variante -eq "entornolomas") {
  # 2026-11-21: Entorno Lomas (solo Test_EntornoLomas). Copia de la rama almalab.
  $pkg = "com.almadigital.entornolomas"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_EntornoLomas"
  $marca = "seconds to LoadMap\(.*Test_EntornoLomas"; $resumen = "LOMAS PERF config|LOMAS PANEL|seconds to LoadMap\(.*Test_EntornoLomas"; $meta = "ENTORNO LOMAS"
}
elseif ($Variante -eq "metaballmesh") {
  # 2026-11-23: Metaball Mesh (solo Test_MetaballMesh). Copia de la rama entornolomas. Con -MBPerf escribe "MBPERF fase=...".
  $pkg = "com.almadigital.metaballmesh"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_MetaballMesh"
  $marca = "seconds to LoadMap\(.*Test_MetaballMesh"; $resumen = "MBPERF|BLOB:|BREATH|seconds to LoadMap\(.*Test_MetaballMesh"; $meta = "METABALL MESH"
}
elseif ($Variante -eq "entornoelegante") {
  # 2026-11-23: Entorno Elegante + metaball de malla (solo Test_EntornoElegante). Con -MBPerf escribe "MBPERF fase=...".
  $pkg = "com.almadigital.entornoelegante"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_EntornoElegante"
  $marca = "seconds to LoadMap\(.*Test_EntornoElegante"; $resumen = "MBPERF|BLOB:|BREATHRIG|AIRE:|seconds to LoadMap\(.*Test_EntornoElegante"; $meta = "ENTORNO ELEGANTE"
}
elseif ($Variante -eq "v7galeria") {
  # 2026-11-24: galeria V7 (solo Test_V7Objetos)
  $pkg = "com.almadigital.v7galeria"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_V7Galeria"
  $marca = "seconds to LoadMap\(.*Test_V7Objetos"; $resumen = "seconds to LoadMap\(.*Test_V7Objetos|SCAN|HUD3|HANG"; $meta = "GALERIA V7"
}
elseif ($Variante -eq "v7mind") {
  # 2026-11-24: Mind V7 (solo Test_V7Mind)
  $pkg = "com.almadigital.v7mind"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_V7Mind"
  $marca = "seconds to LoadMap\(.*Test_V7Mind"; $resumen = "seconds to LoadMap\(.*Test_V7Mind|MINDCLARO|AMEBA|MINDPERF"; $meta = "MIND V7"   # TK-52b: con -MBPerf (UECommandLine.txt) BP_MindPerf_SC escribe "MINDPERF fase=<n> <nombre> dt_ms= fps="
}
elseif ($Variante -eq "zemdaris") {
  # 2026-12-08: ZEMDARIS VR (docs/zemdaris-vr/PRODUCCION-UNREAL.md 2): menu nuevo + ENTERING, RECOGNIZING y SURROUNDING.
  # Las lineas "ZEM nivel=<x> fase=<n> t=<s>" las escriben BP_ZemMenu_SC y BP_ZemFlow_SC en cada cambio de fase.
  $pkg = "com.almadigital.zemdaris"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_Zemdaris"
  $marca = "seconds to LoadMap\(.*L_Zem_Menu"; $resumen = "ZEM nivel=|DEMO:|seconds to LoadMap\(.*L_Zem_"; $meta = "MENU (ZEMDARIS)"
}
elseif ($Variante -eq "demo" -or $Variante -eq "demobi") {
  $pkg = "com.almadigital.soulchargerdemo"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_Demo"
  if ($Variante -eq "demobi") { $pkg = "com.almadigital.soulchargerdemobi"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_DemoBi" }
  $marca = "seconds to LoadMap\(.*L_Demo_Menu"; $resumen = "DEMO:|seconds to LoadMap\(.*L_Demo_"; $meta = "MENU"
}
else { $pkg = "com.almadigital.soulcharger"; $dir = Join-Path $root "VR_Test\Saved\Packaged\Android_Obra" }
if ($Marcador) { $marca = $Marcador }
$out = Join-Path $root "VR_Test\Saved\Logs"
$apk = Get-ChildItem -Recurse $dir -Filter *.apk -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$obb = Get-ChildItem -Recurse $dir -Filter "main.*.obb" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($Simular) {
  "SIMULACION (no se toca el visor)"
  "variante $Variante  paquete $pkg"
  "carpeta  $dir"
  "APK      $(if ($apk) { $apk.FullName } else { '(todavia no hay: empaqueta primero)' })"
  "OBB      $(if ($obb) { $obb.FullName } else { '(todavia no hay: empaqueta primero)' }) -> /sdcard/Android/obb/$pkg/$(if ($obb) { $obb.Name } else { 'main.<n>.' + $pkg + '.obb' })"
  "llego al $meta si el logcat (UE) coincide con: $marca"
  "resumen final con: $resumen"
  exit 0
}
if (-not $apk -or -not $obb) { "No hay APK u OBB en $dir. Empaqueta primero: python tools/unreal/empaquetar_obra.py --variante $Variante"; exit 1 }
if ($Variante -eq "v6" -or $Variante -eq "v7") {
  # PLAN-DESARROLLO-V6 5.2 paso 3: si alguien esta usando el visor (app en primer plano que no es del sistema), no se toca
  $res = (& $adb shell "dumpsys activity activities | grep mResumedActivity") -join " "
  "en primer plano: $res"
  if ($res -match "u0 ([\w\.]+)/" -and $Matches[1] -notmatch "^(com\.oculus|com\.meta|com\.android)") {
    "El visor esta en uso ($($Matches[1])): no instalo ni lanzo."; exit 2
  }
}
"APK $($apk.LastWriteTime)  OBB $($obb.Length)"
& $adb shell am force-stop $pkg
& $adb install -r "$($apk.FullName)" | Select-Object -Last 1
& $adb push "$($obb.FullName)" "/sdcard/Android/obb/$pkg/$($obb.Name)" | Select-Object -Last 1
$rs = (& $adb shell "stat -c %s /sdcard/Android/obb/$pkg/$($obb.Name) 2>/dev/null").Trim()
if ($rs -ne "$($obb.Length)") {
  "OBB no quedo ($rs): abro la app una vez para que el sistema cree la carpeta y repito"
  & $adb shell monkey -p $pkg -c android.intent.category.LAUNCHER 1 | Out-Null
  Start-Sleep -Seconds 4
  & $adb shell am force-stop $pkg
  & $adb push "$($obb.FullName)" "/sdcard/Android/obb/$pkg/$($obb.Name)" | Select-Object -Last 1
  $rs = (& $adb shell "stat -c %s /sdcard/Android/obb/$pkg/$($obb.Name) 2>/dev/null").Trim()
}
"OBB en el visor: $rs bytes (local $($obb.Length))"
if ($SinLanzar) { "instalado sin abrir (-SinLanzar): la app queda cerrada y el sensor de proximidad como estaba"; exit 0 }
& $adb shell am broadcast -a com.oculus.vrpowermanager.prox_close | Out-Null
& $adb shell setprop debug.oculus.guardian_pause 1
& $adb logcat -c
& $adb shell monkey -p $pkg -c android.intent.category.LAUNCHER 1 | Out-Null
"LAUNCH $(Get-Date -Format HH:mm:ss)"
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
  Start-Sleep -Seconds 3
  if (& $adb logcat -d -v time -s UE:* | Select-String $marca) { $ok = $true; break }
}
Start-Sleep -Seconds 3
& $adb logcat -d -v time -s UE:* | Out-File -Encoding utf8 "$out\logcat_instalar.txt"
"LLEGO AL ${meta}: $ok"
Get-Content "$out\logcat_instalar.txt" | Select-String $resumen | ForEach-Object { $_.Line.Substring([Math]::Max(0, $_.Line.Length - 140)) }
$err = Get-Content "$out\logcat_instalar.txt" | Select-String "Accessed None|Runtime Error|Fatal error|Assertion failed|Infinite loop"
"ERRORES: $(@($err).Count)"
$err | Select-Object -First 5 | ForEach-Object { $_.Line.Substring(0, [Math]::Min(200, $_.Line.Length)) }
& $adb shell am force-stop $pkg
& $adb shell am broadcast -a com.oculus.vrpowermanager.automation_disable | Out-Null
& $adb shell setprop debug.oculus.guardian_pause 0
"FIN $(Get-Date -Format HH:mm:ss)  (logcat completo: $out\logcat_instalar.txt)"
