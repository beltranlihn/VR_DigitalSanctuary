# gen_vuelo.py - el vuelo de Harmony: del indice de la calibracion al numero REAL del HUD (BP_ZemHud3_SC > CunaD). Genera los pasos para el editor en VR_Test/Saved/ClaudeScripts/Zemdaris/vuelo/ (v1..v6).
# No cambia gen_paso.py: ver LEEME.md (que queda escrito alli cuando esto entre).
import json, os, re, sys
A = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(A); ROOT = os.path.abspath(os.path.join(Z, '..', '..')); sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(Z, 'paso')); import tiempos as X
rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
DUR, REPOSO = 1.5, 0.10        # s que dura el vuelo; s que queda quieto sobre la cuna (ya pegado al HUD) antes del cambio: ahi se mide el error
SUB_Z = 1.3                    # cm: altura relativa de la voz (subtitulo) cuando ya esta el HUD
CERCA = 0.41                   # la cuna usa 0,42: un pelo mas cerca
# ---- shader
h = re.sub(r'\b(ATS|R_D|CW)\b', r'H_\1', '\n'.join(l for l in rd(Z, 'hud', 'atlas_rects.hlsl').splitlines() if re.search(r'\b(ATS|R_D|CW)\b', l)))
q = '\n'.join(l for l in rd(Z, 'paso', 'atlas_rects.hlsl').splitlines() if re.search(r'\b(ATS|R_D|CW|R_HAR\d|R_DEM\d)\b', l))
PS = q + '\n' + h + '\n' + rd(A, 'ZemVueloPS_body.hlsl')
# ---- el parche de la esfera: desde tVI el indice lo dibuja el plano. A esa hora las lecturas y los rotulos sueltos ya se fueron (tUN + 1,1), asi que el bloque entero se apaga
CAMBIOS = [('if (Cal > 0.5 && T < tEN + 1.3 && d.x > 0.5', 'if (Cal > 0.5 && T < tVI && d.x > 0.5'),
    ('  // el indice baja y se encoge hacia el HUD\n  float f = R.sm((T - tVI) / (tEN - tVI)); float es = lerp(1.0, 0.14 / ESC, f); float2 P = (p - float2(DestinoX / ESC * f, (DestinoY / ESC - 0.03 * es) * f)) / es;   // llega justo al numero del HUD\n',
     '  float f = 0.0; float es = 1.0; float2 P = p;   // en tVI el indice pasa al plano que viaja al numero del HUD (ZemVueloPS)\n'),
    ('  float sale = 1.0 - saturate((T - tEN - 0.8) / 0.45);\n', '  float sale = 1.0;\n')]
def parche(s):
    for a, b in CAMBIOS: assert s.count(a) == 1, a; s = s.replace(a, b)
    return s
# ---- nombres
G = lambda n: '(Variables|Default|Get%s)' % n
W = lambda n, x: '(Variables|Default|Set%s %s)' % (n, x)
PR = lambda s: '(Development|PrintString "ZEMPASO: %s" :bPrintToScreen false)' % s
SC = lambda p, x: '(Rendering|Material|SetScalarParameterValueonMaterials %s "%s" %s)' % (G('Vuelo'), p, x)
TM = lambda k, m=0.0: '(select %s %.2f %.2f)' % (G('EnEsp'), X.t[k][1] + m, X.t[k][0] + m)
r = lambda p: p + '.' + p.rsplit('/', 1)[1]; rc = lambda p: r(p) + '_C'; ref = lambda a: {'refPath': r(a)}
ZG = '/Game/Zemdaris/'; MV, MP, BP, HUD = ZG + 'Materials/Paso/M_ZemVuelo', ZG + 'Materials/Paso/M_ZemPaso', ZG + 'Blueprints/BP_ZemPaso_SC', ZG + 'Blueprints/BP_ZemHud3_SC'
KIT = '/Game/SoulCharger/Demo/Blueprints/BP_DemoHudKit_SC'; CUN = '(Class|BPZemHud3SC|GetCunaD %s)' % G('Hud'); CAM = '(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))'
LOC = lambda c: '(Transformation|GetWorldLocation %s)' % c
def fn(n, *b): return '(fn %s ()\n  %s)\n' % (n, '\n  '.join(b))
f = {}
# ---- funciones nuevas
f['VueloEmpieza'] = fn('VueloEmpieza', W('Pegado', 'false'), W('Llego', 'false'), W('Fl', '0.0'),
    SC('Idioma', '(select %s 1.0 0.0)' % G('EnEsp')), SC('Indice', '(select (== %s 1) 60.0 61.0)' % G('E')),
    '(Rendering|SetVisibility %s true false)' % G('Vuelo'))
# f: 0..1 con entrada y salida suaves. Se calcula y se guarda antes de usarla (el bind no guarda: vuelve a calcular)
f['VueloAvance'] = fn('VueloAvance', W('Fl', '(Math|Float|MapRangeClamped %s %s %s 0.0 1.0)' % (G('T'), TM('VI'), TM('VI', DUR))),
    W('Fl', '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % ((G('Fl'),) * 3)))
# de donde sale (el lugar exacto en la esfera, 150 cm adelante y 2,7 cm abajo) y a donde va (la cuna derecha del HUD AHORA), vistos desde los ojos
f['VueloPuntas'] = fn('VueloPuntas', W('Va', '(- (Math|Transform|TransformLocation (Transformation|GetActorTransform) (Math|Vector|MakeVector 150.0 0.0 -2.7)) %s)' % CAM), W('Vb', '(- %s %s)' % (LOC(CUN), CAM)))
# la direccion gira de una a otra, la distancia y el tamano se achican en proporcion (geometrico): se lee como un solo movimiento. Con Fl = 1 es el transform de la cuna
f['VueloPone'] = fn('VueloPone', '(CallFunction|VueloAvance)', '(CallFunction|VueloPuntas)',
    W('Lejos', '(* (Math|Float|Power (Math|Vector|VectorLength %s) (- 1.0 %s)) (Math|Float|Power (Math|Vector|VectorLength %s) %s))' % (G('Va'), G('Fl'), G('Vb'), G('Fl'))),
    '(bind _dir (Math|Vector|Normalize (Math|Vector|Lerp(Vector) (Math|Vector|Normalize %s) (Math|Vector|Normalize %s) %s)))' % (G('Va'), G('Vb'), G('Fl')),
    '(bind _z (Math|Vector|Lerp(Vector) (* (Transformation|GetActorForwardVector) -1.0) (Transformation|GetUpVector %s) %s))' % (CUN, G('Fl')),
    '(bind _y (Math|Vector|Lerp(Vector) (Math|Vector|MakeVector 0.0 0.0 -1.0) (Transformation|GetRightVector %s) %s))' % (CUN, G('Fl')),
    '(bind _s (* (Math|Float|Power 0.94957 (- 1.0 %s)) (Math|Float|Power (.x (Transformation|GetWorldScale %s)) %s)))' % (G('Fl'), CUN, G('Fl')),
    '(Transformation|SetWorldLocationAndRotation %s (+ %s (* _dir %s)) (Math|Rotator|MakeRotfromZY _z _y) :bSweep false :bTeleport true)' % (G('Vuelo'), CAM, G('Lejos')),
    '(Transformation|SetWorldScale3D %s (Math|Vector|MakeVector _s _s _s))' % G('Vuelo'),
    SC('Fl', G('Fl')), SC('Cerca', '(/ (* %.2f (Math|Vector|VectorLength %s)) %s)' % (CERCA, G('Vb'), G('Lejos'))),
    '(if (and (>= %s 0.5) (not %s))\n    (CallFunction|VueloPega))' % (G('Fl'), G('Pegado')))
# en la segunda mitad va colgado de la cuna: las gafas corrigen la pose del HUD al dibujar, y el numero tiene que recibir la misma correccion
f['VueloPega'] = fn('VueloPega', W('Pegado', 'true'), '(Transformation|AttachComponentToComponent :self %s :Parent %s :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)' % (G('Vuelo'), CUN))
S = lambda x: '(Utilities|String|ToString(Float) %s)' % x
def suma(*t):
    s = t[0]
    for x in t[1:]: s = '(Utilities|String|Append %s %s)' % (s, x)
    return s
DIS = '(Math|Vector|Distance(Vector) %s %s)' % (LOC(G('Vuelo')), LOC(CUN))
# se mide ANTES de tocar nada: lleva REPOSO s quieto sobre la cuna y la cabeza se siguio moviendo. Despues, el cambio en un solo cuadro
f['VueloMide'] = fn('VueloMide', '(Development|PrintString %s :bPrintToScreen false)' % suma('"ZEMPASO: harmony llega. error cm "', S(DIS), '" grados "', S('(/ (* 57.2958 %s) (Math|Vector|VectorLength (- %s %s)))' % (DIS, LOC(CUN), CAM)),
    '" giro "', S('(* 57.2958 (Math|Vector|Distance(Vector) (Transformation|GetUpVector %s) (Transformation|GetUpVector %s)))' % (G('Vuelo'), CUN)), '" tamano "', S('(/ (.x (Transformation|GetWorldScale %s)) (.x (Transformation|GetWorldScale %s)))' % (G('Vuelo'), CUN)), '" hud ver "', S('(Class|BPZemHud3SC|GetVer %s)' % G('Hud'))))
f['VueloLlega'] = fn('VueloLlega', W('Llego', 'true'), '(CallFunction|VueloMide)', '(Rendering|SetVisibility %s true false)' % CUN, '(Rendering|SetVisibility %s false false)' % G('Vuelo'))
f['VueloTick'] = fn('VueloTick', '(if (not %s)\n    (Utilities|IsValid %s\n      (:"Is Valid"\n        (if (>= %s %s)\n          (CallFunction|VueloLlega)\n          (else\n            (CallFunction|VueloPone))))))' % (G('Llego'), G('Hud'), G('T'), TM('VI', DUR + REPOSO)))
NUEVAS = list(f)
# ---- funciones que cambian (el resto de BP_ZemPaso_SC no se toca)
f['PasoHud'] = fn('PasoHud', W('Kit', '(Actor|GetActorOfClass "%s")' % rc(KIT)), W('Hud', '(Actor|GetActorOfClass "%s")' % rc(HUD)), '(CallFunction|PasoSubSube)',
    '(Utilities|IsValid %s\n    (:"Is Valid"\n      (Class|BPDemoHudKitSC|HudInstall %s)\n      (CallFunction|PasoHudN)))' % (G('Kit'), G('Kit')))
f['PasoHudN'] = fn('PasoHudN', '(Utilities|IsValid %s\n    (:"Is Valid"\n      (Rendering|SetTranslucentSortPriority (Class|BPZemHud3SC|GetPieza %s) 60)\n      (if %s\n        (Rendering|SetVisibility %s false false)\n        (CallFunction|VueloEmpieza)\n        (else\n          %s))))' % (G('Hud'), G('Hud'), G('ConCalibracion'), CUN, W('Llego', 'true')))
# el subtitulo sube para no caer sobre el HUD (la voz nace en (0, 0, -3.5)). 1,3 es un calculo por fotos del integrador: verificar en juego
f['PasoSubSube'] = fn('PasoSubSube', '(Utilities|IsValid %s\n    (:"Is Valid"\n      (Transformation|SetActorRelativeLocation :self %s :NewRelativeLocation (Math|Vector|MakeVector 0.0 0.0 %.1f) :bSweep false :bTeleport true)))' % (G('Voz'), G('Voz'), SUB_Z))
NUEVAS += ['PasoHudN', 'PasoSubSube']
viv = rd(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'Zemdaris', 'paso', 'codes_paso.json') and json.loads(rd(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'Zemdaris', 'paso', 'codes_paso.json'))['codes']
a = '(>= %s %s)' % (G('T'), TM('EN')); assert viv['PasoPortal'].count(a) == 1; f['PasoPortal'] = viv['PasoPortal'].replace(a, '(>= %s %s)' % (G('T'), TM('VI')))
E = lambda p, x: '(Rendering|Material|SetScalarParameterValueonMaterials %s "%s" %s)' % (G('Esfera'), p, x)
f['PasoTick'] = '(fn PasoTick (Dt)\n  %s\n  %s\n  (CallFunction|PasoCabeza)\n  (if (< %s 7)\n    (CallFunction|PasoCal)\n    (else\n      (CallFunction|PasoVolumen)\n      (CallFunction|PasoPortal)\n      (CallFunction|VueloTick))))\n' % (W('T', '(+ %s Dt)' % G('T')), E('T', G('T')), G('N'))
a = '(Transformation|SetActorScale3D :NewScale3D (Math|Vector|MakeVector 1.0 1.0 1.0))'; assert viv['PasoPrepara'].count(a) == 1
f['PasoPrepara'] = viv['PasoPrepara'].replace(a, a + '\n    (Rendering|SetVisibility %s false false)' % G('Vuelo'))   # durante la preparacion se dibuja diminuto: su shader queda compilado
CAMBIAN = ['PasoHud', 'PasoPortal', 'PasoTick', 'PasoPrepara']
VARS = [('Fl', 'float', 0), ('Lejos', 'float', 0), ('Va', 'vec', 0), ('Vb', 'vec', 0), ('Pegado', 'bool', 0), ('Llego', 'bool', 0), ('Hud', 'obj:' + rc(HUD), 0)]
def cierra(s):
    n = 0; q = False
    for ch in s:
        if ch == '"': q = not q
        if not q: n += (ch == '(') - (ch == ')')
        if n < 0: return False
    return n == 0
def genera():
    CS = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'Zemdaris'); OUT = os.path.join(CS, 'vuelo'); os.makedirs(OUT, exist_ok=True); D = OUT.replace('\\', '/') + '/'; UE = os.path.join(Z, 'resultados', 'ue'); CAB = rd(UE, '_cab.py').replace('@D@', D)
    wr = lambda n, s: open(os.path.join(OUT, n), 'w', encoding='utf-8').write(s); wj = lambda n, o: wr(n, json.dumps(o, ensure_ascii=False, indent=1))
    for k, s in f.items(): assert cierra(s), k
    dec = {v[0] for v in VARS} | {'T', 'Prep', 'N', 'E', 'Cual', 'EnEsp', 'Kit', 'ConCalibracion', 'ConTitulo', 'Voz', 'Esfera', 'Vuelo', 'Mezcla'}; us = {x for s in f.values() for x in re.findall(r'\(Variables\|Default\|[GS]et(\w+)', s)}; assert us <= dec, us - dec
    for n, s in f.items(): open(os.path.join(A, 'dsl', n + '.dsl'), 'w', encoding='utf-8', newline='\n').write(s)
    open(os.path.join(A, 'ZemVueloPS_custom.hlsl'), 'w', encoding='utf-8', newline='\n').write(PS)
    open(os.path.join(A, 'ZemPasoPS_body_nuevo.hlsl'), 'w', encoding='utf-8', newline='\n').write(parche(rd(Z, 'paso', 'ZemPasoPS_body.hlsl')))
    # v1: el material
    sc = lambda n, d: {'name': n, 'kind': 'scalar', 'default': d, 'group': '1 - Vuelo'}; tx = lambda n, t: {'name': n, 'kind': 'texobj', 'default': t, 'group': '2 - Atlas', 'sampler': 'SAMPLERTYPE_LinearGrayscale'}
    nod = lambda d, p='': {'kind': 'node', 'desc': d, 'pin': p}; par = lambda n: {'name': n, 'src': {'kind': 'param', 'param': n, 'pin': ''}}; cu = lambda d, p='': {'kind': 'custom', 'desc': d, 'pin': p}
    wj('plan_vuelo.json', {'materials': [{'material': MV, 'params': [sc('Fl', 0.0), sc('Idioma', 0.0), sc('Indice', 61.0), sc('Cerca', 0.093), tx('Atlas', ZG + 'Textures/T_ZemPasoAtlas'), tx('AtlasH', ZG + 'Textures/T_ZemHudAtlas')], 'textures': [], 'links': [],
        'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Translucent', 'twoSided': True, 'floatPrecisionMode': 'MFPM_Full_MaterialExpressionOnly', 'bUseTranslucencyVertexFog': False},
        'nodes': [{'desc': 'UV0', 'cls': 'MaterialExpressionTextureCoordinate', 'props': {'CoordinateIndex': 0}}, {'desc': 'WPN', 'cls': 'MaterialExpressionWorldPosition', 'props': {'worldPositionShaderOffset': 'WPT_CameraRelativeNoOffsets'}}],
        'customs': [{'desc': 'ZemVueloPS', 'outputType': 'CMOT_Float3', 'additionalOutputs': [{'outputName': 'Alpha', 'outputType': 'CMOT_Float1'}], 'code': PS, 'inputs': [{'name': 'UV', 'src': nod('UV0')}] + [par(n) for n in ('Fl', 'Idioma', 'Indice', 'Atlas', 'AtlasH')]},
                    {'desc': 'ZemVueloVS', 'outputType': 'CMOT_Float3', 'code': rd(A, 'ZemVueloVS.hlsl'), 'inputs': [{'name': 'P', 'src': nod('WPN')}, par('Cerca')]}],
        'outputs': [{'from': cu('ZemVueloPS'), 'prop': 'MP_EmissiveColor'}, {'from': cu('ZemVueloPS', 'Alpha'), 'prop': 'MP_Opacity'}, {'from': cu('ZemVueloVS'), 'prop': 'MP_WorldPositionOffset'}]}], 'instances': [], 'assign': {}, 'mpcs': []})
    ap = rd(CS, 'paso', 'p2_material.py'); assert ap.count("PKG = 'paso'\n") == 1; ap = ap.replace("PKG = 'paso'\n", "PKG = 'vuelo'\n"); i = ap.index('PLANDIR = '); ap = ap[:i] + "PLANDIR = '%splan_'" % D + ap[ap.index('\n', i):]; compile(ap, 'v1', 'exec'); wr('v1_material.py', ap)
    def sc2(n, t, cambios=(), **k):
        s = rd(UE, t)
        for a, b in cambios: assert s.count(a) == 1, (t, a); s = s.replace(a, b)
        s = CAB + ''.join('%s = %r\n' % x for x in k.items()) + s; compile(s, n, 'exec'); wr(n, s)
    sc2('v2_compila.py', 'compila.py', CUAL=MV)
    # v3: variables, funciones vacias y el plano
    wj('spec_vuelo.json', {'bps': [{'path': BP, 'vars': VARS, 'funcs': [(n, []) for n in NUEVAS], 'cdo': {'Fl': 0.0}, 'comps': [{'name': 'Vuelo', 'class': '/Script/Engine.StaticMeshComponent',
        'props': {'staticMesh': ref('/Engine/BasicShapes/Plane'), 'overrideMaterials': [ref(MV)], 'translucencySortPriority': 64}, 'xf': [[150, 0, -2.7], [0, 0, 0], [0.94957] * 3]}]}]})
    sc2('v3_estructura.py', 'estructura.py', [("        elif t.endswith('[]')", "        elif t == 'vec': n += T(BT + 'add_struct_variable', {'blueprint': Bo, 'name': v, 'struct_type': ref('/Script/CoreUObject.Vector')})[0]\n        elif t.endswith('[]')")], SPEC='spec_vuelo.json')
    IDS = sorted({i for s in f.values() for i in re.findall(r'\(((?:Class|Math|Transformation|Rendering|Utilities|Camera|Actor)\|[^\s]+)', s)}); IDS = [i.rstrip(')') if i.count('(') < i.count(')') else i for i in IDS]
    sc2('v4_ids.py', 'ids.py', [("i not in s", "i.lower() not in [z.lower() for z in s]")], IDS=IDS, GRAFO=r(BP) + ':VueloPone')
    wj('codes_vuelo.json', {'bp': r(BP), 'codes': f, 'evg': ''}); ORD = ['VueloEmpieza', 'VueloAvance', 'VueloPuntas', 'VueloPega', 'VueloPone', 'VueloMide', 'VueloLlega', 'VueloTick', 'PasoHudN', 'PasoSubSube'] + CAMBIAN; assert set(ORD) == set(f); sc2('v5_grafos.py', 'grafos.py', JSON='codes_vuelo.json', FUNCS=ORD, EVG=False)
    # v6: el parche de la esfera, sobre el codigo VIVO del nodo (no lo reemplaza entero)
    s = CAB + 'CAMBIOS = %r\nM = %r\n' % (CAMBIOS, MP) + '''# cambia tres lineas del nodo ZemPasoPS en M_ZemPaso, recompila y guarda. Va DESPUES de v5: sin el plano, el indice desapareceria.
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        T(AS + 'load_asset', {'asset_path': M}); cu = [rp(e) for e in (T(MT + 'get_expressions', {'material_or_function': ref(R(M))})[1] or []) if 'MaterialExpressionCustom_' in rp(e)]
        for c in cu:
            d = lee(c, ['Description', 'Code']); k = {x.lower(): d[x] for x in d}
            if k['description'] != 'ZemPasoPS': continue
            s = k['code'].replace('\\r\\n', '\\n'); n = [s.count(a) for a, b in CAMBIOS]
            if n != [1] * len(CAMBIOS): return fin({'PARAR': 'el codigo vivo no es el esperado', 'veces': n})
            for a, b in CAMBIOS: s = s.replace(a, b)
            ok = pon(c, {'Code': s}); d = lee(c, ['Code']); v = list(d.values())[0].replace('\\r\\n', '\\n')
            return fin({'escrito': ok, 'igual': v == s, 'recompila': T(MT + 'recompile', {'material_or_function': ref(R(M))})[0], 'guarda': T(AS + 'save_assets', {'asset_paths': [M]})[0] if v == s else 'NO'})
        return fin({'PARAR': 'no esta el nodo ZemPasoPS', 'customs': cu})
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
'''
    compile(s, 'v6', 'exec'); wr('v6_esfera.py', s)
    print('ok', len(f), 'funciones,', len(IDS), 'ids ->', OUT); print(IDS)
if __name__ == '__main__': genera()
