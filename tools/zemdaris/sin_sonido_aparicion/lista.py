# lista.py LOG : cada sonido que arranca, con nivel, fase y segundos
import re,sys
c='?';t0=None;n=0;ult=None
def seg(l):
    m=re.match(r'\[\d+\.\d+\.\d+-(\d+)\.(\d+)\.(\d+):(\d+)\]',l); return m and int(m[1])*3600+int(m[2])*60+int(m[3])+int(m[4])/1000
T=0
for l in open(sys.argv[1],encoding='utf8',errors='replace'):
    m=re.search(r'ZEM nivel=L_Zem_(\w+) fase=(-?\d+)',l)
    if m: c=m[1]+' '+m[2]; T=seg(l)
    m=re.search(r'Initializing mixer source voice: (\S+)',l)
    if m and not (len(sys.argv)<3 and m[1].startswith('VO_')): print('%-10s +%6.1f  %s'%(c,(seg(l) or 0)-T,m[1]))
