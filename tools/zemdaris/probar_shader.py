"""probar_shader.py: prueba un nodo Custom de ZEMDARIS SIN abrir Unreal.
1) lo compila como HLSL ps_5_0 con d3dcompiler_47 (errores de sintaxis y de tipos); 2) lo pasa a GLSL y lo dibuja en Chrome (WebGL2).
    python probar_shader.py resultados|ventana|cuna  -> capturas en <carpeta>/prueba/"""
import base64, ctypes, io, json, os, re, sys
A = os.path.dirname(os.path.abspath(__file__))


def lee(*p): return open(os.path.join(A, *p), encoding='utf8').read()


def arma(carpeta, cuerpo): return lee(carpeta, 'atlas_rects.hlsl') + lee(carpeta, cuerpo)


def compila(code, ent):
    args = ', '.join('%s %s' % (t, n) for n, t in ent)
    src = 'Texture2D Atlas_; SamplerState AtlasS_;\nfloat3 F(Texture2D Atlas, SamplerState AtlasSampler, %s, inout float Alpha) {\n%s\n}\ncbuffer C { %s };\nfloat4 main(float2 UV : TEXCOORD0, float4 P : SV_Position) : SV_Target { float A = 0; float3 c = F(Atlas_, AtlasS_, %s, A); return float4(c, A); }' % (
        args, code, ' '.join('%s %s_;' % (t, n) for n, t in ent if n not in ('UV', 'Px')), ', '.join('UV' if n == 'UV' else ('P.xy' if n == 'Px' else n + '_') for n, t in ent))
    d = ctypes.WinDLL('d3dcompiler_47.dll'); b, e = ctypes.c_void_p(), ctypes.c_void_p(); s = src.encode()
    hr = d.D3DCompile(s, ctypes.c_size_t(len(s)), b'zem', None, None, b'main', b'ps_5_0', 1 << 15, 0, ctypes.byref(b), ctypes.byref(e))
    def blob(x):
        v = ctypes.cast(ctypes.cast(x, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
        ptr = ctypes.WINFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p)(v[3])(x); n = ctypes.WINFUNCTYPE(ctypes.c_size_t, ctypes.c_void_p)(v[4])(x); return ctypes.string_at(ptr, n)
    msg = blob(e).decode(errors='replace') if e.value else ''
    if hr: raise SystemExit('HLSL NO COMPILA\n' + msg[:3000])
    ins = ctypes.c_void_p(); d.D3DDisassemble(blob(b), ctypes.c_size_t(len(blob(b))), 0, None, ctypes.byref(ins)); t = blob(ins).decode(errors='replace')
    print('HLSL ok;', re.findall(r'Approximately (\d+) instruction', t), 'instrucciones;', len(re.findall(r'\n\s*\d*:?\s*sample', t)), 'lecturas (todas las ramas)'); print(msg[:600])


def glsl(code, ent):
    m = re.search(r'struct ZR \{(.*?)\n\};\s*ZR R;', code, re.S); fun = m.group(1); resto = code[:m.start()] + code[m.end():]
    fun = re.sub(r'^\s*float2 dx;.*?$', 'float2 dx; float2 dy; float px; float2 at;', fun, count=1, flags=re.M)
    def t(s):
        s = s.replace('Texture2D tx, SamplerState ss', 'sampler2D tx').replace('tx, ss,', 'tx,').replace('Atlas, AtlasSampler', 'Atlas').replace('tx.SampleGrad(ss, ', 'textureGrad(tx, ')
        s = re.sub(r'\bR\.', '', s); s = re.sub(r'ddx\(', 'dFdx(', s); return re.sub(r'ddy\(', 'dFdy(', s)
    u = '\n'.join('uniform %s %s;' % (ty, n) for n, ty in ent if n not in ('UV', 'Px'))
    return ('''#version 300 es
precision highp float; precision highp int;
#define float2 vec2
#define float3 vec3
#define float4 vec4
#define lerp mix
#define atan2 atan
#define frac fract
#define fmod mod
#define saturate(x) clamp(x, 0.0, 1.0)
uniform sampler2D Atlas; in vec2 UV; out vec4 sal; uniform vec3 Fondo;
%s
%s
vec3 F(vec2 Px, inout float Alpha) {
%s
}
void main() { float A = 0.0; vec3 c = F(gl_FragCoord.xy, A); c = mix(Fondo, c, A); sal = vec4(mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0031308)), vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)), 1.0); }''' % (u, t(fun), t(resto)))


PAG = '''<canvas id=c></canvas><script>
window.pinta = async (fs, png, w, h, vals) => { const c = document.getElementById('c'); c.width = w; c.height = h; const g = window.g ??= c.getContext('webgl2', { preserveDrawingBuffer: true });
 const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw g.getShaderInfoLog(o); return o; };
 if (window.fs !== fs) { const p = window.p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, `#version 300 es
 out vec2 UV; void main(){ vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); UV = vec2(q.x, 1.0 - q.y); gl_Position = vec4(q * 2.0 - 1.0, 0, 1); }`)); g.attachShader(p, sh(g.FRAGMENT_SHADER, fs)); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw g.getProgramInfoLog(p); window.fs = fs;
  const im = new Image(); im.src = png; await im.decode(); g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, 0); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); }
 g.useProgram(window.p); g.viewport(0, 0, w, h); for (const k in vals) { const l = g.getUniformLocation(window.p, k), v = vals[k]; if (l) Array.isArray(v) ? g['uniform' + v.length + 'fv'](l, v) : g.uniform1f(l, v); }
 g.drawArrays(g.TRIANGLE_STRIP, 0, 4); return c.toDataURL(); }
</script>'''


def dibuja(fs, png, casos, w, h, sal):
    from playwright.sync_api import sync_playwright
    os.makedirs(sal, exist_ok=True); url = 'data:image/png;base64,' + base64.b64encode(open(png, 'rb').read()).decode()
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True); pg = b.new_page(); pg.set_content(PAG)
        for nom, vals in casos:
            d = pg.evaluate('([f, u, w, h, v]) => window.pinta(f, u, w, h, v)', [fs, url, w, h, vals]); open(os.path.join(sal, nom + '.png'), 'wb').write(base64.b64decode(d.split(',')[1]))
        b.close()


LAM = [0.855, 0.848, 0.825]
F1 = 'float'
ENT = {'resultados': [('UV', 'float2'), ('T', F1), ('Px', 'float2'), ('Exp', F1), ('Idioma', F1), ('Cifra', F1), ('IdxIni', F1), ('IdxFin', F1), ('TC', F1), ('Color', 'float3'), ('Opacity', F1)],
       'ventana': [('UV', 'float2'), ('Px', 'float2'), ('T', F1), ('Exp', F1), ('Seg', F1), ('Ver', F1), ('Indice', F1), ('H0', 'float4'), ('H1', 'float4'), ('H2', 'float4'), ('H3', 'float4'), ('HF', F1), ('Lat', 'float4'), ('Opaco', F1), ('Claro', F1), ('ConReloj', F1)],
       'cuna': [('UV', 'float2'), ('Px', 'float2'), ('T', F1), ('Lado', F1), ('Exp', F1), ('Ver', F1), ('Indice', F1), ('Nivel', F1), ('Golpe', F1)]}


def casos_resultados():
    for e, ini, fin, cif in ((0, 61, 73, 5.2), (1, 60, 73, 17), (2, 61, 74, 207)):
        for i in (0, 1):
            yield 'res_%s_%s' % (('entering', 'surrounding', 'recognizing')[e], ('en', 'es')[i]), dict(T=14.0, Exp=e, Idioma=i, Cifra=cif, IdxIni=ini, IdxFin=fin, TC=1e5, Color=LAM, Opacity=0.62, Fondo=[0.55, 0.56, 0.75])
    for t in (1.6, 4.6, 6.6): yield 'res_t%s' % t, dict(T=t, Exp=2, Idioma=0, Cifra=207, IdxIni=61, IdxFin=74, TC=1e5, Color=LAM, Opacity=0.62, Fondo=[0.8, 0.5, 0.5])
    yield 'res_cierre', dict(T=22.0, Exp=0, Idioma=1, Cifra=5.2, IdxIni=61, IdxFin=73, TC=20.0, Color=LAM, Opacity=0.62, Fondo=[0.55, 0.56, 0.75])


def casos_ventana():
    import math
    for e, s in ((0, 120), (1, 65), (2, 9), (-1, -1)):
        v = [0.5 - 0.5 * math.cos(6.283 * (x * 0.6) / 7.0) for x in range(16)]
        yield 'ven_%d' % e, dict(T=3.3, Exp=e, Seg=s, Ver=1, Indice=66, H0=v[:4], H1=v[4:8], H2=v[8:12], H3=v[12:], HF=0.4, Lat=[0.5, 2.3, 4.0, 5.9], Opaco=0.70, Claro=0, ConReloj=1 if s >= 0 else 0, Fondo=[0.3, 0.3, 0.45])


def casos_cuna():
    for l in (0, 1):
        for e in (0, 1, 2) if l == 0 else (0, 2): yield 'cuna_%d_%d' % (l, e), dict(T=2.3, Lado=l, Exp=e, Ver=1, Indice=69, Nivel=[0.7, 9, 0.2][e], Golpe=0.6, Fondo=[0.80, 0.84, 0.90])


if __name__ == '__main__':
    q = sys.argv[1]; carp, cuerpo, png, w, h = {'resultados': ('resultados', 'ZemResultadosPS_body.hlsl', 'T_ZemResultadosAtlas.png', 1572, 828),
        'ventana': ('hud', 'ZemHudVentanaPS_body.hlsl', 'T_ZemHudAtlas.png', 820, 362), 'cuna': ('hud', 'ZemHudCunaPS_body.hlsl', 'T_ZemHudAtlas.png', 400, 400)}[q]
    code = arma(carp, cuerpo); compila(code, ENT[q])
    dibuja(glsl(code, ENT[q]), os.path.join(A, carp, png), list(globals()['casos_' + q]()), w, h, os.path.join(A, carp, 'prueba'))
