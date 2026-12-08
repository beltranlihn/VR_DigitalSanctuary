#!/bin/bash
cd "$(dirname "$0")"; export MSYS_NO_PATHCONV=1 SERIE=${SERIE:-2G97C5ZJ060218} M="$(cygpath -m "$TEMP")/gafas"; mkdir -p $M; R="$(cd ../../.. && pwd -W)"
# pasada.sh NOMBRE SESIONES [ARGS EXTRA]  -> $M/NOMBRE.{log,vr,pil}
P=com.almadigital.zemdaris; A="adb -s $SERIE"; N=$1
CL=/sdcard/Android/data/$P/files/UnrealGame/VR_Test/UECommandLine.txt
$A shell am force-stop $P
$A shell "echo '../../../VR_Test/VR_Test.uproject -nosound -MirrorRole=2 -ZemPiloto $3' > $CL; cat $CL; am broadcast -a com.oculus.vrpowermanager.prox_close; setprop debug.oculus.guardian_pause 1; input keyevent KEYCODE_WAKEUP; cmd media_session volume --stream 3 --get | tail -1; pkill relevo; (nohup /data/local/tmp/relevo >/dev/null 2>&1 &)"
$A forward tcp:7001 tcp:7001 >/dev/null
$A logcat -c; rm -f $M/$N.*
$A logcat -v epoch -s VrApi:I UE:V > $M/$N.vr & LC=$!
# el log de UE con la hora de la app, para el piloto
python -u - $M/$N.vr $M/$N.log <<'PY' & PC=$!
import os,sys,time,re,datetime,subprocess,threading
def libre():
    for k in range(3):
        subprocess.run(['adb','-s',os.environ['SERIE'],'shell','am broadcast -a android.intent.action.RUN -e cmd "set CameraComponent bLockToHmd False"'],stdout=subprocess.DEVNULL); time.sleep(0.7)
v,l=sys.argv[1:3]
while True:
    try: f=open(v,encoding='utf8',errors='replace'); break
    except OSError: time.sleep(.2)
o=open(l,'w',encoding='utf8'); b=''
while True:
    t=f.readline()
    if not t: time.sleep(.02); continue
    b+=t
    if not b.endswith('\n'): continue
    m=re.match(r'\s*(\d+)\.(\d+)\s+\d+\s+\d+ \w (UE|VrApi)\s*: (.*)',b); b=''
    if m and m[3]=='UE':
        d=datetime.datetime.fromtimestamp(int(m[1]),datetime.timezone.utc)
        x=re.sub(r'^\[[\d.\-:]+\]','',m[4])
        o.write('[%s:%s]%s\n'%(d.strftime('%Y.%m.%d-%H.%M.%S'),m[2][:3].ljust(3,'0'),x)); o.flush()
        if 'Bringing World' in x and 'L_Zem' in x: threading.Thread(target=libre,daemon=True).start()
PY
python -u ./relevo.py > $M/$N.rel 2>&1 & RP=$!
$A shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
( while kill -0 $RP 2>/dev/null; do sleep 15; $A shell "dumpsys battery | grep temperature; cat /proc/loadavg; dumpsys meminfo $P | grep -m1 'TOTAL PSS'" | tr '\r\n' '  ' >> $M/$N.sis; date +%s >> $M/$N.sis; done ) &
python -I -c "import runpy" ; timeout 1500 python -u "$R/tools/zemdaris/piloto.py" --log $M/$N.log --sesiones $2 --port 9100 > $M/$N.pil 2>&1; E=$?
kill $RP $PC $LC 2>/dev/null; $A shell "am force-stop $P; pkill relevo"
echo "fin piloto $E"; tail -30 $M/$N.pil
