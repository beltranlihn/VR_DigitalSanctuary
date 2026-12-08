#!/bin/bash
cd "$(dirname "$0")"; export MSYS_NO_PATHCONV=1 SERIE=${SERIE:-2G97C5ZJ060218} M="$(cygpath -m "$TEMP")/gafas"; mkdir -p $M; R="$(cd ../../.. && pwd -W)"
# cal.sh NOMBRE ["cmds en la fase 7 del menu"] : solo menu y calibracion, limpio (sin fotos)
rm -f $M/$1.*
[ -n "$2" ] && python ./cmds.py $1 L_Zem_Menu 7 "$2" &
bash ./pasada.sh $1 breath:en:r:salir@2 >/dev/null 2>&1
python - $M/$1.vr <<'P'
import re,sys
k=None;o=[]
for l in open(sys.argv[1],encoding='utf8',errors='replace'):
    m=re.search(r'ZEM nivel=(\w+) fase=(-?\d+)',l)
    if m: k=(m[1],m[2])
    if k and k[0]=='L_Zem_Menu' and k[1] in('7','8','10') and 'FPS=' in l: o.append((k[1],int(re.search(r'FPS=(\d+)',l)[1]),re.search(r'GPU=\d/\d,\d+/(\d+)',l)[1],float(re.search(r'App=([\d.]+)ms',l)[1]),int(re.search(r'Stale=(\d+)',l)[1])))
e=[x for x in o if x[0]!='7']; print(sys.argv[1][-12:],'fase8: fps min',min(x[1] for x in e),'App media %.1f max %.1f'%(sum(x[3] for x in e)/len(e),max(x[3] for x in e)),'stale',sum(x[4] for x in e)); print(' '.join('%s%d/%.1f@%s'%('*' if x[0]=='7' else '',x[1],x[3],x[2]) for x in o))
P
