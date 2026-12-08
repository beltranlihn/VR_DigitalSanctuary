# ver.py T[,T...] [idioma] [w] : momentos de la calibracion a la resolucion del Quest (25 px/grado), recortados al centro -> prueba/ver.png
import sys, os
A = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(A, 'probar2.py'), encoding='utf-8').read().split('C = [caso(')[0]; exec(src)
ts = [float(x) for x in sys.argv[1].split(',')]; l = int(sys.argv[2]) if len(sys.argv) > 2 else 0
from PIL import Image
P.dibuja(P.glsl(code, ENT), os.path.join(A, 'T_ZemPasoAtlas.png'), [caso('z%d' % i, t, l, l) for i, t in enumerate(ts)], 3000, 2250, os.path.join(A, 'prueba'))
c = 1500; W = Image.new('RGB', (c * min(2, len(ts)), 1150 * ((len(ts) + 1) // 2)))
for i in range(len(ts)): W.paste(Image.open(os.path.join(A, 'prueba', 'z%d.png' % i)).convert('RGB').crop((750, 450, 2250, 1600)), (i % 2 * c, i // 2 * 1150)); os.remove(os.path.join(A, 'prueba', 'z%d.png' % i))
W.save(os.path.join(A, 'prueba', 'ver.png'))
