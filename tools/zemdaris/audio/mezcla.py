# mezcla.py - ZEMDARIS VR: cuenta la mezcla por nivel sin abrir el editor (y sin reproducir nada). Lee mezcla.json; escribe MEZCLA_tabla.md y mezcla_calc.json.
# Simula lo que hace UE 5.8 en Android: headroom de plataforma -> mono 2D a 0,5 por lado -> suma -> ganancia + limitador (limitador.js) -> tope en +-1.
# Es un calculo: la prueba es el WAV que graba BP_ZemGrabar_SC. Opciones: --barrido (prueba ganancias)
import json, os, re, subprocess, sys, tempfile
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '../../..')); SR = 48000
C = json.load(open(os.path.join(H, 'mezcla.json'), encoding='utf8'))
G = R + '/VR_Test/Content/'; MX = G + 'SoulCharger/Demo/Audio/Mix/SND_Demo_'; DA = G + 'SoulCharger/Demo/Audio/'; IC = G + 'InnerCanvas/Audio/SFX/SND_IC_'
PB = R + '/VR_Test/Plugins/SC_Breath/Content/Audio/SND_Pacer'; ZF = H + '/wav/SFX/SND_Zem_'; TMP = tempfile.mkdtemp(prefix='zemmix_')
db = lambda v: 20 * np.log10(max(v, 1e-9)); lin = lambda d: 10 ** (d / 20)
_c = {}
def carga(p):
    if p not in _c:
        ch = int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout.strip())
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, ch)
        _c[p] = (ch, (np.repeat(a, 2, 1) * 0.5) if ch == 1 else a)      # mono 2D: 0,5 por lado
    return _c[p]
def mide(x):                                                           # LUFS integrado y pico real de un arreglo estereo (tal como llega al mezclador)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'apad=pad_dur=0.4,ebur128=peak=true', '-f', 'null', '-'], input=np.ascontiguousarray(x, '<f4').tobytes(), capture_output=True).stderr.decode('utf8', 'replace')
    s = r[r.rfind('Summary:'):]; f = lambda k: float(re.search(k + r':\s*(-?[\d.]+|-?inf|nan)', s).group(1))
    return round(f(' I'), 1), round(f('Peak'), 1)
NIV = json.load(open(H + '/niveles.json', encoding='utf8'))
def volvo(n): return round(lin(C['voz_objetivo_lufs'] - (NIV['nuevas'][n]['lufs'] + 3.0 - 6.0)), 2)     # nuevas: mono; estereo L=R mide +3, reparto -6
def vo(i, l):
    n = 'VO_' + i + ('_ES' if l == 'ES' else ''); nuevo = i.startswith('Z')
    return (H + '/wav/' if nuevo else DA) + ('VO_ES/' if l == 'ES' else 'VO/') + n + '.wav', (volvo(n) if nuevo else 1.0), n
M = C['musica_vol']; PV = C['pacer_sfx_vol']['L_Zem_Breath']
X = lambda n, p, v=1.0, w='2D': dict(n=n, p=p, v=v, w=w)
HUD = X('HudOut', MX + 'HudOut.wav'); INO = X('InOut', MX + 'InOut.wav'); PAL = X('PaletteIn', IC + 'PaletteIn.wav'); SEL = X('SelectButtonIdioma', IC + 'SelectButtonIdioma.wav')
SH = R + '/web/zemdaris-lab/son/_origen/VR_shep_scale_'
L = {
 'L_Zem_Menu': dict(mus=[('AmbIntro', 0), ('AmbStart', 1)], vo=['Z01', 'Z02b', 'Z02h', 'Z02d', 'Z03', 'Z04', 'Z05'], sfx=[X('SpawnButtonIdioma', IC + 'SpawnButtonIdioma.wav'), X('HoverOn', MX + 'HoverOn.wav'), SEL] + [X('Zem_' + k, ZF + k + '.wav') for k in ('FiguraLuz', 'Senal', 'Indice')] + [X('SpawnHUD', IC + 'SpawnHUD.wav'), X('Zem_Portal', ZF + 'Portal.wav')]),
 'L_Zem_Breath': dict(mus=[('AmbBreath', 0)], vo=['ZB1', 'ZC1', 'DB1', 'DB2', 'DBC', 'BI1', 'BH', 'BE1', 'BI2', 'BE2', 'BF1', 'BF2', 'BF3', 'BF4', 'BF5', 'BF6', 'DB3', 'Z09'], sfx=[X('Zem_Titulo', ZF + 'Titulo.wav'), PAL, INO, X('Zem_Contacto', ZF + 'Contacto.wav'), X('shep_up_01', SH + 'up_01.wav', 0.6, '2D'), X('ProtoSelect', R + '/Recursos/Music/Export/FX/ProtoSelect.wav', 0.6, '3D')] + [X(n, p, PV) for n, p in (('PadInhale', DA + 'SND_PacerPadInhale_Demo.wav'), ('PadHold', PB + 'PadHold.wav'), ('PadExhale', DA + 'SND_PacerPadExhale_Demo.wav'), ('PluckInhale', PB + 'PluckInhale.wav'), ('PluckHold', PB + 'PluckHold.wav'), ('PluckExhale', PB + 'PluckExhale.wav'))] + [X('shep_down_02', SH + 'down_02.wav', 0.6, '3D'), HUD]),
 'L_Zem_Heart': dict(mus=[('AmbHeart', 0)], vo=['ZH1', 'DH1', 'DH2', 'DH4', 'DH5', 'DH3', 'Z09'], lat=1.85, sfx=[X('Zem_Titulo', ZF + 'Titulo.wav'), PAL, INO, X('Zem_Contacto', ZF + 'Contacto.wav'), X('HeartBeat', R + '/web/zemdaris-lab/son/latido_original.wav'), HUD]),
 'L_Zem_Draw': dict(mus=[('AmbSurrounding', 0)], vo=['ZD1', 'ZD2', 'ZD3', 'DD1', 'DD2', 'Z09'], sfx=[X('Zem_Titulo', ZF + 'Titulo.wav'), PAL, X('SelectTecla', IC + 'SelectTecla.wav', 0.5), X('HoverTecla', IC + 'HoverTecla.wav', 0.2), X('Zem_Borra', ZF + 'Borra.wav')] + [X('Pincel%d' % k, MX + 'Pincel%d.wav' % k) for k in (1, 2, 3, 4)] + [X('DrawIn', IC + 'DrawIn.wav'), X('DrawOut', IC + 'DrawOut.wav'), HUD]),
}
def pon(b, x, t, v):
    i = int(t * SR); n = min(len(x), len(b) - i)
    if n > 0: b[i:i + n] += x[:n] * v
def escena(nv, l, mus, sin_ajuste=False):
    E = L[nv]; hr = lin(C['headroom_db']['Android']); t = 4.0; pos = []
    for i in E['vo']:
        p, v, n = vo(i, l); x = carga(p)[1]; pos.append((x, t, 1.0 if sin_ajuste else v)); t += len(x) / SR + 2.0
    N = int((t + 3) * SR); V = np.zeros((N, 2), 'f4'); Z = V.copy(); F = V.copy()
    for x, tt, v in pos: pon(V, x, tt, v * hr)
    m = carga(MX + mus + '.wav')[1]; mv = 1.0 if sin_ajuste else M[nv]
    for k in range(0, N, len(m)): pon(Z, m, k / SR, mv * hr)
    k = 0; tt = 1.0                                                     # los efectos se reparten en vueltas hasta llenar la escena: peor que la realidad a proposito
    while tt < t:
        s = E['sfx'][k % len(E['sfx'])]; x = carga(s['p'])[1]; v = s['v'] / (PV if sin_ajuste and s['v'] == PV and nv == 'L_Zem_Breath' else 1)
        pon(F, x, tt, v * hr * (1.0 if s['w'] == '2D' else 0.708)); tt += max(len(x) / SR, 1.0) + 0.5; k += 1
    if E.get('lat'):
        x = carga(E['sfx'][4]['p'])[1]
        for q in np.arange(6, t, E['lat']): pon(F, x, q, hr)
    return V, Z, F, pos
def limita(mix, S):
    i, o = TMP + '/i.f32', TMP + '/o.f32'; np.ascontiguousarray(mix, '<f4').tofile(i)
    d = int(subprocess.run(['node', H + '/limitador.js', i, o, json.dumps(S)], capture_output=True, text=True, check=True).stdout)
    return d, np.fromfile(o, '<f4')
def corre(nv, l, mus, S):
    V, Z, F, pos = escena(nv, l, mus); mix = V + Z + F; d, g = limita(mix, S); g = g[:, None]
    ap = lambda a: np.concatenate([np.zeros((d, 2), 'f4'), a[:len(a) - d]]) * g
    y = ap(mix); red = 20 * np.log10(g[:, 0]) - S['InputGainDb']; a = np.zeros(len(V), bool)
    for x, t, v in pos: a[int(t * SR):int(t * SR) + len(x)] = True
    v1, z1 = mide(ap(V)[a])[0], mide(ap(Z)[a])[0]; tot, tp = mide(y)
    sin = mide(mix)[0]; V0, Z0, _, _ = escena(nv, l, mus, True); dif0 = mide(V0[a])[0] - mide(Z0[a])[0]
    return dict(nivel=nv, idioma=l, musica=mus, suma_pico=round(float(db(np.abs(mix).max())), 1), suma_lufs=sin, sal_lufs=tot, sal_pico=round(float(db(np.abs(y).max())), 2), sal_tp=tp, satura=int((np.abs(y) >= 1).sum()), voz=v1, mus_bajo_voz=z1, dif=round(v1 - z1, 1), dif_sin_ajuste=round(dif0, 1), red_max=round(float(-red.min()), 1), pct_red3=round(float((red < -3).mean() * 100), 1))
if __name__ == '__main__':
    S = C['limitador']; casos = [(nv, l, m) for nv in L for l in ('EN', 'ES') for m, _ in L[nv]['mus']]
    if '--barrido' in sys.argv:
        for nv, l, m in [('L_Zem_Menu', 'EN', 'AmbStart'), ('L_Zem_Breath', 'ES', 'AmbBreath'), ('L_Zem_Heart', 'EN', 'AmbHeart'), ('L_Zem_Draw', 'EN', 'AmbSurrounding')]:
            for ig in (10, 11, 12):
                for la, at, rl, th in ((1.5, 0, 250, -1.5),):
                    r = corre(nv, l, m, dict(S, InputGainDb=ig, LookAheadMsec=la, AttackTimeMsec=at, ReleaseTimeMsec=rl, ThresholdDb=th)); print(nv[6:], ig, la, rl, th, '|', *[r[k] for k in ('suma_pico', 'suma_lufs', 'sal_lufs', 'sal_pico', 'sal_tp', 'satura', 'voz', 'dif', 'dif_sin_ajuste', 'red_max', 'pct_red3')], flush=True)
        sys.exit()
    out = [corre(*c, S) for c in casos]; T = ['## Archivos por nivel (estéreo, como entran al mezclador: los mono ya con −6 dB)', '']
    for nv in L:
        T += ['### ' + nv, '', '| Sonido | Tipo | LUFS | Pico real | Volumen | LUFS final* | Dónde |', '|---|---|---|---|---|---|---|']
        fil = [(m, 'música', MX + m + '.wav', M[nv], '2D') for m, _ in L[nv]['mus']] + [(s['n'], 'efecto', s['p'], s['v'], s['w']) for s in L[nv]['sfx']] + [(vo(i, l)[2], 'voz', vo(i, l)[0], vo(i, l)[1], '2D') for l in ('EN', 'ES') for i in L[nv]['vo']]
        for n, t, p, v, w in fil: ch, x = carga(p); a, b = mide(x); T.append('| %s | %s%s | %s | %s | %s | %.1f | %s |' % (n, t, ' mono' if ch == 1 else '', 'corto' if a <= -69 else a, b, v, a + db(v), w))
        T.append('')
    T += ['\\* LUFS con el volumen aplicado, antes del headroom de Android (−6 dB, igual para todo) y de la ganancia general.', '']
    K = [('nivel', 'Nivel'), ('idioma', 'Idioma'), ('musica', 'Música'), ('dif_sin_ajuste', 'Voz − música HOY'), ('dif', 'Voz − música propuesta'), ('suma_pico', 'Pico suma (sin ganancia)'), ('suma_lufs', 'LUFS sin ganancia'), ('sal_lufs', 'LUFS final'), ('sal_tp', 'Pico real final'), ('satura', 'Muestras saturadas'), ('red_max', 'Reducción máx.'), ('pct_red3', '% tiempo > 3 dB')]
    T = ['## Mezcla calculada', '', '| ' + ' | '.join(k for _, k in K) + ' |', '|' + '---|' * len(K)] + ['| ' + ' | '.join(str(r[k]) for k, _ in K) + ' |' for r in out] + [''] + T
    open(H + '/MEZCLA_tabla.md', 'w', encoding='utf8').write('\n'.join(T)); json.dump(dict(valores=C, vol_voz={n: volvo(n) for n in NIV['nuevas']}, casos=out), open(H + '/mezcla_calc.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    for r in out: print(*r.values())
