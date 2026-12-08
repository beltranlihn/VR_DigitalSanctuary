@echo off
cd /d "%~dp0"
set MYIP=unknown
for /f "usebackq delims=" %%i in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mi_ip.ps1"`) do set MYIP=%%i
set WX=0
set WY=0
set WW=1920
set WH=1080
for /f "usebackq tokens=1-4" %%a in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0pantalla.ps1"`) do (
  set WX=%%a
  set WY=%%b
  set WW=%%c
  set WH=%%d
)
if not exist "%~dp0VR_Test\Saved\Config\Windows" mkdir "%~dp0VR_Test\Saved\Config\Windows"
copy /y "%~dp0sin_cartel_Engine.ini" "%~dp0VR_Test\Saved\Config\Windows\Engine.ini" >nul
start "" "VR_Test.exe" -nohmd -unattended -MirrorRole=2 -log -FeatureLevelES31 -WinX=%WX% -WinY=%WY% -ResX=%WW% -ResY=%WH% -fullscreen -MirrorMyIP=%MYIP% -handleensurepercent=0 -ExecCmds="set BP_ZemMirrorLink_SC_C StatusView 2, set BP_ZemMirrorLink_SC_C WarnAfter 100000000, DisableAllScreenMessages"
