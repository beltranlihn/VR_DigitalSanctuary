"""empaquetar_robot.py - arma el ROBOT: la demo en Windows (Win64, Development) que recibe por OSC lo que hace el visor.

  python tools/unreal/empaquetar_robot.py              # renderer movil (se ve como el Quest)
  python tools/unreal/empaquetar_robot.py --escritorio # renderer de escritorio (SM6), sin el formato movil
  python tools/unreal/empaquetar_robot.py --en-seco    # muestra comando y cambios al ini, no cocina
  python tools/unreal/empaquetar_robot.py --variante zemdaris   # el robot de ZEMDARIS VR (L_Zem_*), carpeta Win64_RobotZem

Es el MISMO contenido que el APK de la demo (L_Demo_Menu, L_Demo_Breath, L_Demo_Draw, L_Demo_Heart). En cada nivel, BP_MirrorLink_SC decide
su rol solo: con visor emite (el Quest), sin visor recibe (este .exe) y mueve la camara y los mandos del VR Pawn con lo que llega.

Mientras corre UAT reescribe DefaultEngine.ini (y lo restaura al final):
  - GameDefaultMap = L_Demo_Menu
  - con renderer movil: agrega PCD3D_ES31 a los formatos de shader de Windows (D3D12 y D3D11) para poder lanzar con -FeatureLevelES31.
Archivo en VR_Test/Saved/Packaged/Win64_Robot; deja Robot.bat al lado del .exe:
  -nohmd (aunque haya un visor por Link, el robot no lo usa) · -MirrorRole=2 (receptor) · -FeatureLevelES31 (si es movil) · ventana 1920x1080.
Antes: Save All en el editor y NO guardar assets mientras cocina.
"""
import argparse, difflib, glob, os, re, shutil, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
UPROJECT = os.path.join(ROOT, "VR_Test", "VR_Test.uproject")
ENGINE = os.environ.get("UE_ROOT", r"C:\Program Files\Epic Games\UE_5.8")
INI = os.path.join(ROOT, "VR_Test", "Config", "DefaultEngine.ini")
DEMO = "/Game/SoulCharger/Demo/Maps/"
MAPS = [DEMO + "L_Demo_Menu", DEMO + "L_Demo_Breath", DEMO + "L_Demo_Draw", DEMO + "L_Demo_Heart"]
MAPA_INICIO = DEMO + "L_Demo_Menu.L_Demo_Menu"
SECCION = "[/Script/WindowsTargetPlatform.WindowsTargetSettings]"
# --variante v6 (2026-11-21): el robot de Soul Charger V6 (L_SoulCharger_V6 + sus 6 celdas; BP_MirrorLink_V6_SC + el director
# seguidor de BP_ObraV6_SC). Se archiva ademas en Packagings/Soul Charger V6 Robot/Windows con Robot.bat y Robot_grabar.bat (4K).
V6 = "/Game/SoulCharger/ObraV6/"
MAPS_V6 = [V6 + "L_SoulCharger_V6"] + [V6 + "Maps/V6_" + n for n in ("Hall", "Entering", "Recognizing", "Loving", "Attracting", "Surrounding")]
MAPA_INICIO_V6 = V6 + "L_SoulCharger_V6.L_SoulCharger_V6"
PACK_V6 = os.path.join(ROOT, "Packagings", "Soul Charger V6 Robot", "Windows")
# --variante zemdaris (2026-12-08): el robot de ZEMDARIS VR (docs/zemdaris-vr/PRODUCCION-UNREAL.md §2): los cuatro L_Zem_* de
# /Game/Zemdaris/Maps, con BP_ZemMirror_SC (lee el director y el menu nuevos). Arranca con -handleensurepercent=0. Se empaqueta
# en OTRO PC, desde GitHub: python tools/unreal/empaquetar_robot.py --variante zemdaris  (antes, --en-seco).
Z = "/Game/Zemdaris/Maps/"
MAPS_ZEM = [Z + "L_Zem_Menu", Z + "L_Zem_Breath", Z + "L_Zem_Heart", Z + "L_Zem_Draw"]
MAPA_INICIO_ZEM = Z + "L_Zem_Menu.L_Zem_Menu"
# calidad en PC: MSAA 4x, 150 % de resolucion, texturas enteras (sin streaming de mips) y sin mensajes en pantalla
CALIDAD = '-ExecCmds="r.MSAACount 4,r.ScreenPercentage 150,r.Streaming.FullyLoadUsedTextures 1,r.Streaming.PoolSize 4000,DisableAllScreenMessages"'


def ini_para(ini0, movil, inicio=MAPA_INICIO):
    ini = re.sub(r"^GameDefaultMap=.*$", "GameDefaultMap=" + inicio, ini0, flags=re.M)
    if not re.search("^GameDefaultMap=" + re.escape(inicio) + "$", ini, flags=re.M):
        sys.exit("DefaultEngine.ini no tiene GameDefaultMap para reescribir: no cocino.")
    if movil:
        if SECCION not in ini:
            sys.exit("DefaultEngine.ini no tiene la seccion de Windows: no cocino.")
        extra = "+D3D12TargetedShaderFormats=PCD3D_ES31\n+D3D11TargetedShaderFormats=PCD3D_ES31\n"
        ini = ini.replace(SECCION + "\n", SECCION + "\n" + extra, 1)
    return ini

def comando_uat(arch, maps=MAPS):
    return [os.path.join(ENGINE, "Engine", "Build", "BatchFiles", "RunUAT.bat"), "BuildCookRun",
            "-project=" + UPROJECT, "-unrealexe=" + os.path.join(ENGINE, "Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe"),
            "-platform=Win64", "-clientconfig=Development", "-cook", "-map=" + "+".join(maps),
            "-skipbuildeditor", "-nocompileeditor",
            "-AdditionalCookerOptions=-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]:bAutoStartServer=False",
            "-build", "-stage", "-pak", "-iostore", "-compressed", "-archive", "-archivedirectory=" + arch,
            "-prereqs", "-utf8output", "-nop4"]

def destrabar(*rutas):
    # carpetas de build marcadas solo lectura hacen fallar el staging (paso el 2026-10-16)
    for r in rutas:
        for d, dirs, _ in os.walk(r):
            for x in [d] + [os.path.join(d, n) for n in dirs]:
                try:
                    os.chmod(x, 0o777)
                except OSError:
                    pass

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--escritorio", action="store_true", help="renderer de escritorio en vez del movil")
    ap.add_argument("--en-seco", action="store_true")
    ap.add_argument("--variante", default="demo", choices=["demo", "v6", "zemdaris"], help="demo = BDW (por defecto) · v6 = Soul Charger V6 · zemdaris = ZEMDARIS VR")
    a = ap.parse_args()
    movil = not a.escritorio
    v6 = a.variante == "v6"
    zem = a.variante == "zemdaris"
    arch = os.path.join(ROOT, "VR_Test", "Saved", "Packaged", "Win64_RobotV6" if v6 else "Win64_RobotZem" if zem else "Win64_Robot")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ini_respaldo
    ini0 = ini_respaldo.ini_limpio(INI)
    ini = ini_para(ini0, movil, MAPA_INICIO_V6 if v6 else MAPA_INICIO_ZEM if zem else MAPA_INICIO)
    cmd = comando_uat(arch, MAPS_V6 if v6 else MAPS_ZEM if zem else MAPS)
    args = ["-nohmd", "-unattended", "-MirrorRole=2", "-windowed", "-ResX=1920", "-ResY=1080", "-log"] + (["-FeatureLevelES31"] if movil else [])
    if zem:
        args.append("-handleensurepercent=0")     # un ensure no detiene el robot en plena feria
    # el robot repite la demo: tampoco se cocina con las perillas de prueba encendidas (tools/demo/verificar_perillas.py)
    if not v6:
        sys.path.insert(0, os.path.join(ROOT, "tools", "demo"))
        import verificar_perillas
        verificar_perillas.main(zem=zem)
    if a.en_seco:
        print("variante %s  archivo: %s" % (a.variante, arch))
        print("MAPS (-map=):\n  " + "\n  ".join(MAPS_V6 if v6 else MAPS_ZEM if zem else MAPS))
        print("renderer: " + ("movil (ES3.1)" if movil else "escritorio"))
        print("\n".join(difflib.unified_diff(ini0.splitlines(), ini.splitlines(), "DefaultEngine.ini", "(UAT)", lineterm="", n=0)))
        print("comando UAT:\n  " + " ".join(cmd))
        print("Robot.bat: VR_Test.exe " + " ".join(args) + " -MirrorMyIP=<IP de este PC>")
        return
    destrabar(os.path.join(ROOT, "VR_Test", "Saved", "StagedBuilds"), os.path.join(ROOT, "VR_Test", "Saved", "Packaged"))
    shutil.rmtree(arch, ignore_errors=True)
    log = os.path.join(ROOT, "VR_Test", "Saved", "Logs", "empaquetar_robot_%s.log" % time.strftime("%Y%m%d-%H%M%S"))
    t0 = time.time()
    print("cocinando el robot (Win64, %s)... log: %s" % ("movil" if movil else "escritorio", log), flush=True)
    try:
        if ini != ini0:
            ini_respaldo.escribir_temporal(INI, ini)
        with open(log, "w", encoding="utf-8", errors="ignore") as f:
            rc = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=ROOT)
    finally:
        ini_respaldo.restaurar(INI, ini0)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import mcp_config; mcp_config.asegurar_autostart()
    print("UAT termino con codigo %d en %d min" % (rc, (time.time() - t0) / 60))
    exes = [e for e in glob.glob(os.path.join(arch, "**", "*.exe"), recursive=True) if "CrashReport" not in e and "Prereq" not in e]
    if not exes:
        print("NO hay .exe. Ultimas lineas del log:")
        print("\n".join(open(log, encoding="utf-8", errors="ignore").read().splitlines()[-25:]))
        sys.exit(1)
    exe = min(exes, key=len)
    bat = os.path.join(os.path.dirname(exe), "Robot.bat")
    # 2026-10-20 noche: el robot muestra en pantalla el estado de la conexion con el Quest y la IP de este PC (la que hay que
    # darle al Quest con quest_ip_espejo.ps1). La calcula mi_ip.ps1: la del hotspot de Windows si este PC lo comparte
    # (192.168.137.x, 20-10 noche: la wifi de invitados del lab aisla a los equipos), si no el adaptador con puerta de enlace.
    # Sin puerta de enlace (router aislado) sale "unknown": escribirla a mano en el .bat (set MYIP=192.168.x.x).
    ps1 = os.path.join(os.path.dirname(exe), "mi_ip.ps1")
    with open(ps1, "w", newline="") as f:
        # 1) la wifi local "Alma Digital" (192.168.0.x, 21-10: el laptop 192.168.0.190, el Quest 192.168.0.139);
        # 2) si este PC comparte un hotspot de Windows (192.168.137.1), esa es la IP que ve el Quest conectado a el
        f.write("$r = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -like '192.168.0.*' -and $_.AddressState -eq 'Preferred' } | Select-Object -First 1\r\nif ($r) { $r.IPAddress; exit }\r\n$h = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -like '192.168.137.*' } | Select-Object -First 1\r\nif ($h) { $h.IPAddress; exit }\r\n$c = Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway -ne $null -and $_.NetAdapter.Status -eq 'Up' } | Select-Object -First 1\r\nif ($c) { $c.IPv4Address[0].IPAddress } else { 'unknown' }\r\n")
    # 2026-10-22 (feria, pedido de Beltran): Robot.bat abre en PANTALLA COMPLETA sin bordes en la SEGUNDA pantalla
    # (-fullscreen = ventana a pantalla completa de UE5, en el monitor donde la ubican -WinX/-WinY; pantalla.ps1 da el
    # rectangulo de la pantalla no principal, o la principal si hay una sola). Robot_ventana.bat = el de antes, con borde.
    with open(os.path.join(os.path.dirname(exe), "pantalla.ps1"), "w", newline="") as f:
        f.write("Add-Type -AssemblyName System.Windows.Forms\r\n"
                "$s = [System.Windows.Forms.Screen]::AllScreens | Where-Object { -not $_.Primary } | Select-Object -First 1\r\n"
                "if (-not $s) { $s = [System.Windows.Forms.Screen]::PrimaryScreen }\r\n"
                "$b = $s.Bounds\r\n\"{0} {1} {2} {3}\" -f $b.X, $b.Y, $b.Width, $b.Height\r\n")
    ip = 'for /f "usebackq delims=" %%i in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mi_ip.ps1"`) do set MYIP=%%i\r\n'
    full = [x for x in args if x not in ("-windowed", "-ResX=1920", "-ResY=1080")]
    with open(bat, "w", newline="") as f:
        f.write('@echo off\r\ncd /d "%~dp0"\r\nset MYIP=unknown\r\n' + ip +
                'set WX=0\r\nset WY=0\r\nset WW=1920\r\nset WH=1080\r\n'
                'for /f "usebackq tokens=1-4" %%a in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0pantalla.ps1"`) do (\r\n'
                '  set WX=%%a\r\n  set WY=%%b\r\n  set WW=%%c\r\n  set WH=%%d\r\n)\r\n'
                'start "" "' + os.path.basename(exe) + '" ' + " ".join(full) +
                ' -WinX=%WX% -WinY=%WY% -ResX=%WW% -ResY=%WH% -fullscreen -MirrorMyIP=%MYIP%\r\n')
    with open(os.path.join(os.path.dirname(exe), "Robot_ventana.bat"), "w", newline="") as f:
        f.write('@echo off\r\ncd /d "%~dp0"\r\nset MYIP=unknown\r\n' + ip +
                'start "" "' + os.path.basename(exe) + '" ' + " ".join(args) + ' -MirrorMyIP=%MYIP%\r\n')
    # 2026-12-08: Robot_mudo.bat = el de ventana con -nosound, para probar sin que nada suene en los parlantes
    with open(os.path.join(os.path.dirname(exe), "Robot_mudo.bat"), "w", newline="") as f:
        f.write('@echo off\r\ncd /d "%~dp0"\r\nset MYIP=unknown\r\n' + ip +
                'start "" "' + os.path.basename(exe) + '" ' + " ".join(args) + ' -nosound -MirrorMyIP=%MYIP%\r\n')
    print("robot: %s\nlanzador: %s (pantalla completa en la segunda pantalla; Robot_ventana.bat = con borde; Robot_mudo.bat = con borde y sin sonido)" % (exe, bat))

if __name__ == "__main__":
    main()
