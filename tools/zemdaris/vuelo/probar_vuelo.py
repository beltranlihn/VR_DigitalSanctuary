"""probar_vuelo.py - sin Unreal: compila ZemVueloPS y el ZemPasoPS parcheado, y compara los dos extremos del vuelo con lo que dibujan la esfera (Fl 0) y la cuna del HUD (Fl 1)."""
import base64, os, sys, numpy as np
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(A); sys.dont_write_bytecode = True; sys.path.insert(0, A); sys.path.insert(0, Z); sys.path.insert(0, os.path.join(Z, 'paso'))
import probar_shader as P, tiempos as X, gen_vuelo as G
F = 'float'; rd = lambda *p: open(os.path.join(Z, *p), encoding='utf-8').read(); SAL = os.path.join(A, 'prueba'); os.makedirs(SAL, exist_ok=True)
u = lambda f: 'data:image/png;base64,' + base64.b64encode(open(os.path.join(Z, f), 'rb').read()).decode()
PASO, HUD = u('paso/T_ZemPasoAtlas.png'), u('hud/T_ZemHudAtlas.png')
# dos texturas
PAG = P.PAG.replace('async (fs, png, w, h, vals)', 'async (fs, pngs, w, h, vals)')
i = PAG.index('  const im = new Image()'); j = PAG.index(' g.useProgram(window.p)')
PAG = PAG[:i] + '''}
 if (!window.tx) window.tx = {}; for (const u of pngs) if (!window.tx[u]) { const im = new Image(); im.src = u; await im.decode(); const t = window.tx[u] = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, 0); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); }
 g.useProgram(window.p); ['Atlas', 'AtlasH'].forEach((n, k) => { if (pngs[k]) { g.activeTexture(g.TEXTURE0 + k); g.bindTexture(g.TEXTURE_2D, window.tx[pngs[k]]); const l = g.getUniformLocation(window.p, n); if (l) g.uniform1i(l, k); } });
''' + PAG[j:]
def glsl(code, ent): return P.glsl(code.replace('AtlasH, AtlasHSampler', 'AtlasH'), ent).replace('uniform sampler2D Atlas;', 'uniform sampler2D Atlas; uniform sampler2D AtlasH;')
from playwright.sync_api import sync_playwright
pw = sync_playwright().start(); nav = pw.chromium.launch(channel='chrome', headless=True); pg = nav.new_page(); pg.on('pageerror', lambda e: print(e)); pg.set_content(PAG)
def pinta(n, fs, tx, w, vals):
    d = base64.b64decode(pg.evaluate('([f, u, w, h, v]) => window.pinta(f, u, w, h, v)', [fs, tx, w, w, vals]).split(',')[1]); f = os.path.join(SAL, n + '.png'); open(f, 'wb').write(d)
    q = np.asarray(Image.open(f).convert('RGB')).astype(float) / 255; return np.where(q <= 0.04045, q / 12.92, ((q + 0.055) / 1.055) ** 2.4)
def guarda(n, l): q = np.where(l <= 0.0031308, l * 12.92, 1.055 * np.clip(l, 0, 1) ** (1 / 2.4) - 0.055); Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype('uint8')).save(os.path.join(SAL, n + '.png'))
EV = [('UV', 'float2'), ('Fl', F), ('Idioma', F), ('Indice', F)]; cv = G.PS
import re
# compila como HLSL (AtlasH entra como un segundo par textura + muestreador)
P_c = P.compila
def compila2(code, ent):
    import ctypes
    viejo = ctypes.WinDLL
    c = code.replace('AtlasH, AtlasHSampler', 'Atlas, AtlasSampler'); P_c(c, ent)
print('-- ZemVueloPS'); compila2(cv, EV); fv = glsl(cv, EV)
EP = [('UV', 'float2'), ('Px', 'float2')] + [(n, F) for n in ('T', 'Exp', 'Idioma', 'Cal', 'Tit', 'Indice', 'DestinoY', 'DestinoX')]
cab = 'float3 LP = normalize(float3(1.5, (UV.x - 0.5) * 0.94957, -((UV.y - 0.5) * 0.94957 + 0.027))) * 50.0; float3 Cen = float3(70.0, 0.0, 0.0); float3 Cab = float3(0.0, 0.0, 0.0); float3 Vw = LP * 3.0;\n' + rd('paso', 'atlas_rects.hlsl') + X.hlsl()
viejo = rd('paso', 'ZemPasoPS_body.hlsl'); nuevo = G.parche(viejo)
print('-- ZemPasoPS de hoy'); P_c(cab + viejo, EP); print('-- ZemPasoPS parcheado'); P_c(cab + nuevo, EP); fp, fn = glsl(cab + viejo, EP), glsl(cab + nuevo, EP)
W = 780; mal = 0
for l in (0, 1):
    for e, idx in ((0, 61), (1, 60)):
        tv = X.t['VI'][l]; va = lambda t: dict(T=t, Exp=e, Idioma=l, Cal=1, Tit=1, Indice=idx, DestinoY=0.77, DestinoX=0.20, Fondo=[0.02, 0.02, 0.03]); k = '%s_%d' % ('es' if l else 'en', idx)
        hoy = pinta('esfera_' + k, fp, [PASO], W, va(tv)); ant = pinta('esfera_nueva_antes_' + k, fn, [PASO], W, va(tv - 0.01)); sin = pinta('esfera_nueva_sin_' + k, fn, [PASO], W, va(tv + 0.001))
        o = dict(Fl=0.0, Idioma=l, Indice=idx); ne = pinta('v0n', fv, [PASO, HUD], W, dict(o, Fondo=[0, 0, 0])); bl = pinta('v0b', fv, [PASO, HUD], W, dict(o, Fondo=[1, 1, 1]))
        comp = ne + sin * (bl - ne); guarda('vuelo_f0_' + k, comp); dif = np.abs(comp - hoy).max(2); tin = np.abs(hoy - sin).max(2) > 0.05
        print('Fl 0 %s: diferencia media en la tinta %.4f, maxima %.3f; px de tinta %d, px con dif > 0,10: %d; parche antes del vuelo contra hoy: max %.4f' % (k, dif[tin].mean(), dif.max(), tin.sum(), (dif > 0.10).sum(), np.abs(ant - hoy).max()))
        ys, xs = np.where(tin & (np.arange(W)[:, None] > W * 0.12)); yv, xv = np.where((np.abs(comp - sin).max(2) > 0.05) & (np.arange(W)[:, None] > W * 0.12)); print('   caja de la tinta esfera x %d-%d y %d-%d; vuelo x %d-%d y %d-%d (de %d px)' % (xs.min(), xs.max(), ys.min(), ys.max(), xv.min(), xv.max(), yv.min(), yv.max(), W))
EC = P.ENT['cuna']; cc = P.arma('hud', 'ZemHudCunaPS_body.hlsl'); fc = glsl(cc, EC)
for idx in (60, 61):
    for w in (400, 48):
        for nf, fo in (('claro', [0.8, 0.84, 0.9]), ('oscuro', [0.03, 0.03, 0.05])):
            h = pinta('cuna_%d_%d_%s' % (idx, w, nf), fc, [HUD], w, dict(T=2, Lado=1, Exp=0, Ver=1, Indice=idx, Nivel=0, Golpe=0, Fondo=fo)); q = pinta('vuelo_f1_%d_%d_%s' % (idx, w, nf), fv, [PASO, HUD], w, dict(Fl=1.0, Idioma=0, Indice=idx, Fondo=fo))
            print('Fl 1 indice %d a %d px, fondo %s: diferencia maxima %.5f' % (idx, w, nf, np.abs(h - q).max()))
H = Image.new('RGB', (6 * 300, 300))
for k, f in enumerate((0, .2, .4, .6, .8, 1)): pinta('m', fv, [PASO, HUD], 600, dict(Fl=f, Idioma=0, Indice=61, Fondo=[0.35, 0.7, 0.93])); H.paste(Image.open(os.path.join(SAL, 'm.png')).convert('RGB').resize((300, 300), Image.LANCZOS), (k * 300, 0))
H.save(os.path.join(SAL, '_morfo.png')); nav.close(); pw.stop()
Z2 = Image.new('RGB', (2 * 780, 780)); Z2.paste(Image.open(os.path.join(SAL, 'esfera_en_61.png')).convert('RGB'), (0, 0)); Z2.paste(Image.open(os.path.join(SAL, 'vuelo_f0_en_61.png')), (780, 0)); Z2.save(os.path.join(SAL, '_f0_esfera_y_vuelo.png'))
for n in ('m', 'v0n', 'v0b'): os.remove(os.path.join(SAL, n + '.png'))
