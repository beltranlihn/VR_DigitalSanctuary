# correlar.py: busca cada clip candidato dentro de la grabacion de la mezcla de ENTERING (audio_A0, 209 s + menu) por correlacion cruzada blanqueada. No reproduce nada.
# uso: python correlar.py CARPETA_DE_GRABACIONES
import sys, glob, os, io, wave, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'VR_Test') + '/'
G = sys.argv[1]; SR = 48000
def leer(src):
    d = open(src, 'rb').read(); i = d.find(b'RIFF')
    while d[i+8:i+12] != b'WAVE': i = d.index(b'RIFF', i+4)
    d = d[i:]
    import struct
    p = 12; fm = None
    while p + 8 <= len(d):
        k, n = d[p:p+4], struct.unpack('<I', d[p+4:p+8])[0]; b = d[p+8:p+8+n]
        if k == b'fmt ': fm = struct.unpack('<HHIIHH', b[:16])
        if k == b'data': break
        p += 8 + n + (n & 1)
    t, ch, sr, _, _, bits = fm; b = b[:len(b)//(ch*bits//8)*(ch*bits//8)]
    if t == 3 or (t == 65534 and bits == 32): a = np.frombuffer(b, '<f4').astype(float)
    elif bits == 16: a = np.frombuffer(b, '<i2')/32768.
    elif bits == 24: x = np.frombuffer(b, np.uint8).reshape(-1, 3).astype(np.int32); a = (((x[:,0]<<8)|(x[:,1]<<16)|(x[:,2]<<24))>>8)/8388608.
    else: a = np.frombuffer(b, '<i4')/2147483648.
    a = a.reshape(-1, ch).mean(1)
    if sr != SR: a = np.interp(np.arange(0, len(a)/sr, 1/SR), np.arange(len(a))/sr, a)
    return a
def grab(n): return leer(os.path.join(G, n))
partes = [grab('zem_breath_%d.wav' % i) for i in (1, 2, 3, 4)]; inicio = [0.0, 60.098, 120.096, 180.093]
MX = R + 'Content/SoulCharger/Demo/Audio/Mix/SND_Demo_'; OB = R + 'Content/SoulCharger/ObraV7/Audio/Objetos/'; SB = R + 'Plugins/SC_Base/Content/Audio/'; ZM = R + '../tools/zemdaris/audio/wav/SFX/'
C = {'InOut': MX+'InOut.wav', 'HudOut': MX+'HudOut.wav', 'HudIn': MX+'HudIn.wav', 'Select': MX+'Select.wav', 'HoverOn': MX+'HoverOn.wav'}
for f in glob.glob(OB+'*.wav'): C[os.path.basename(f)[:-4]] = f
for n in ('ChargeFinal','ProtoSelect','VR_shep_scale_down_02','VR_shep_scale_up_01','VR_shep_scale_up_02','SBubbleHoverOn','SBubbleHoverOut'): C[n] = SB+n+'.uasset'
C['Tomado'] = R+'Content/SoulCharger/Shared/UserTool/Tomado.uasset'
for f in glob.glob(ZM+'*.wav'): C[os.path.basename(f)[:-4]] = f
for f in glob.glob(R+'Content/InnerCanvas/Audio/SFX/*.wav'):
    if 'PadFondo' not in f: C[os.path.basename(f)[:-4]] = f
def grave(a):
    F = abs(np.fft.rfft(a))**2; q = np.fft.rfftfreq(len(a), 1/SR); return 100*F[(q>20)&(q<120)].sum()/F[q>20].sum(), q[20+np.argmax(F[20:])] if len(F)>20 else 0
def busca(x, s):
    s = s[:SR*4]; n = 1 << int(np.ceil(np.log2(len(x)+len(s)))); X = np.fft.rfft(x, n); S = np.fft.rfft(s, n)
    c = np.fft.irfft(X*np.conj(S)/np.maximum(abs(X), 1e-3*abs(X).max())**.7/np.maximum(abs(S), 1e-3*abs(S).max())**.7, n)[:len(x)]
    c = abs(c); z = c/np.sqrt((c**2).mean()); out = []
    for _ in range(4):
        i = int(z.argmax()); seg = x[i:i+len(s)]; k = s[:len(seg)]; g = (seg*k).sum()/((k**2).sum()+1e-12); r = (seg*k).sum()/np.sqrt((seg**2).sum()*(k**2).sum()+1e-12)
        out.append((z[i], i/SR, g, r)); z[max(0, i-SR//4):i+SR//4] = 0
    return out
print('clip | dur | %20-120 Hz | pico Hz | detecciones (seg de la experiencia, z, ganancia, corr)')
for n, f in sorted(C.items()):
    try: s = leer(f)
    except Exception as e: print(n, 'ERR', e); continue
    if abs(s).max() < 1e-4: continue
    g, pk = grave(s); det = []
    for x, t0 in zip(partes, inicio):
        for z, t, ga, r in busca(x, s):
            if z > 14: det.append('%.2f s (z %.0f g %.2f r %.2f)' % (t0+t, z, ga, r))
    print('%-24s %4.1fs %3.0f%% %5.0f | %s' % (n, len(s)/SR, g, pk, '; '.join(det) or '-'))
