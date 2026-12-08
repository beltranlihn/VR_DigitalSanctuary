# cmds.py NOMBRE NIVEL FASE "cmd|cmd" : manda ordenes de consola a la app cuando entra en esa fase
import sys,time,re,subprocess,os
n,nv,fa,c=sys.argv[1:5]; p=os.path.join(os.environ['M'],n+'.log'); f=None; t0=time.time()
while time.time()-t0<600:
    if f is None:
        try: f=open(p,encoding='utf8',errors='replace')
        except OSError: time.sleep(.2); continue
    for l in f.read().splitlines():
        m=re.search(r'ZEM nivel=(\w+) fase=(-?\d+)',l)
        if m and m[1]==nv and m[2]==fa:
            for x in c.split('|'): print(subprocess.run(['adb','-s',os.environ['SERIE'],'shell','am broadcast -a android.intent.action.RUN -e cmd "%s"'%x],capture_output=True,text=True).stdout[-60:])
            sys.exit()
    time.sleep(.1)
