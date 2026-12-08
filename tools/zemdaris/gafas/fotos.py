# fotos.py NOMBRE : mientras corre la pasada, fotografia la calibracion (menu fase 8) y desde la fase 15 de cada experiencia (resultados). -> med/f_NOMBRE_XXX.png
import sys,time,re,subprocess,os
n=sys.argv[1]; M=os.environ.get('M') or os.path.join(os.environ['TEMP'],'gafas'); A=['adb','-s',os.environ.get('SERIE','2G97C5ZJ060218')]; k=0; quiero=None; c=None; t0=time.time(); f=None
while time.time()-t0<1500:
    p=os.path.join(M,n+'.log')
    if f is None:
        try: f=open(p,encoding='utf8',errors='replace')
        except OSError: time.sleep(.3); continue
    for l in f.read().splitlines():
        m=re.search(r'ZEM nivel=(\w+) fase=(-?\d+)',l)
        if m: c=(m[1],int(m[2])); tc=time.time()
    quiero=c and ((c[0]=='L_Zem_Menu' and c[1] in (8,10)) or (c[0]!='L_Zem_Menu' and (c[1]>=15 or (c[0]=='L_Zem_Draw' and c[1]>=6))))
    if not quiero: time.sleep(.15); continue
    if subprocess.run(A+['shell','pidof com.almadigital.zemdaris'],capture_output=True).stdout.strip()==b'': time.sleep(.5); continue
    k+=1; b=subprocess.run(A+['exec-out','screencap','-p'],capture_output=True).stdout
    if subprocess.run(A+['shell','pidof com.almadigital.zemdaris'],capture_output=True).stdout.strip()==b'': continue
    open(os.path.join(M,'f_%s_%03d_%s_%d_%04d.png'%(n,k,c[0][6:],c[1],int((time.time()-tc)*100))),'wb').write(b)
