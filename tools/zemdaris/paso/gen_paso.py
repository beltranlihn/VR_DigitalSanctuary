# gen_paso.py - genera lo que lee el editor para BP_ZemPaso_SC (calibracion + portal + blanco + titulo, en L_Zem_Menu, entre la eleccion y el OpenLevel).
# Salida: VR_Test/Saved/ClaudeScripts/Zemdaris/paso/ (p1..p8). No toca BP_ZemMenu_SC. Contrato con el menu (03:25) SIN clase de por medio:
# este actor lleva el tag zem_paso, mira BP_ZemMenu_SC y arranca solo la primera vez que ve Phase == 8; al terminar se agrega el tag zem_paso_fin y el menu abre el nivel.
import json, os, re, shutil, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); ROOT = os.path.abspath(os.path.join(H, '..', '..'))
sys.dont_write_bytecode = True; sys.path.insert(0, A); import tiempos as X
CS = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts'); OUT = os.path.join(CS, 'Zemdaris', 'paso'); os.makedirs(OUT, exist_ok=True); D = OUT.replace('\\', '/') + '/'
rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
def wj(n, o): json.dump(o, open(os.path.join(OUT, n), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Z = '/Game/Zemdaris/'; r = lambda p: p + '.' + p.rsplit('/', 1)[1]; rc = lambda p: r(p) + '_C'; ref = lambda a: {'refPath': r(a)}
M, TX, B = Z + 'Materials/Paso/M_ZemPaso', Z + 'Textures/T_ZemPasoAtlasB', Z + 'Blueprints/BP_ZemPaso_SC'
MENUBP = Z + 'Blueprints/BP_ZemMenu_SC'
KIT, VOZ = ['/Game/SoulCharger/Demo/Blueprints/' + n for n in ('BP_DemoHudKit_SC', 'BP_DemoVoice_SC')]
# ---- material
def S(n, d): return {'name': n, 'kind': 'scalar', 'default': d, 'group': '1 - Paso'}
P = [S('T', 0.0), S('Exp', 0.0), S('Idioma', 0.0), S('Cal', 1.0), S('Tit', 1.0), S('Indice', 61.0), S('DestinoY', 0.77), S('DestinoX', 0.20), {'name': 'Cen', 'kind': 'vector', 'default': [300.0, 0.0, 0.0, 0.0], 'group': '1 - Paso'}, {'name': 'Atlas', 'kind': 'texobj', 'default': TX, 'group': '2 - Atlas', 'sampler': 'SAMPLERTYPE_LinearGrayscale'}]
nod = lambda d, pin='': {'kind': 'node', 'desc': d, 'pin': pin}; cus = lambda pin='': {'kind': 'custom', 'desc': 'ZemPasoPS', 'pin': pin}
code = __import__('codigo').juntos  # desde el 12-09 el material vivo son DOS (luz y tinta, ver codigo.py y poner_2026_12_09.py): no volver a correr p2_material
wj('plan_paso.json', {'materials': [{'material': M, 'params': P, 'textures': [], 'links': [{'to': 'RESTA', 'pin': 'A', 'from': nod('WP')}, {'to': 'RESTA', 'pin': 'B', 'from': nod('CP')}],
    'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Translucent', 'twoSided': True, 'floatPrecisionMode': 'MFPM_Full_MaterialExpressionOnly', 'bUseTranslucencyVertexFog': False},
    'nodes': [{'desc': 'LP', 'cls': 'MaterialExpressionLocalPosition', 'props': {}}, {'desc': 'PXP', 'cls': 'MaterialExpressionScreenPosition', 'props': {}},
        {'desc': 'WP', 'cls': 'MaterialExpressionWorldPosition', 'props': {}}, {'desc': 'CP', 'cls': 'MaterialExpressionCameraPositionWS', 'props': {}}, {'desc': 'RESTA', 'cls': 'MaterialExpressionSubtract', 'props': {}}],
    'customs': [{'desc': 'ZemPasoPS', 'outputType': 'CMOT_Float3', 'additionalOutputs': [{'outputName': 'Alpha', 'outputType': 'CMOT_Float1'}], 'code': code,
                 'inputs': [{'name': 'LP', 'src': nod('LP')}, {'name': 'Px', 'src': nod('PXP', 'PixelPosition')}, {'name': 'Vw', 'src': nod('RESTA')}] + [{'name': p['name'], 'src': {'kind': 'param', 'param': p['name'], 'pin': 'RGB' if p['kind'] == 'vector' else ''}} for p in P]}],
    'outputs': [{'from': cus(), 'prop': 'MP_EmissiveColor'}, {'from': cus('Alpha'), 'prop': 'MP_Opacity'}]}], 'instances': [], 'assign': {}, 'mpcs': []})
# ---- grafos
G = lambda n: '(Variables|Default|Get%s)' % n
W = lambda n, x: '(Variables|Default|Set%s %s)' % (n, x)
PR = lambda s: '(Development|PrintString "ZEMPASO: %s" :bPrintToScreen false)' % s
SC = lambda p, x: '(Rendering|Material|SetScalarParameterValueonMaterials %s "%s" %s)' % (G('Esfera'), p, x)
HID = lambda b: '(Rendering|SetActorHiddenInGame :bNewHidden %s)' % b
SND = lambda n, v: '(Audio|PlaySound2D "%s" %s)' % (r(Z + 'Audio/SFX/' + n), v)
IF = lambda x: '(Math|Conversions|ToFloat(Integer) %s)' % x
def FN(n, ps, *b): return '(fn %s (%s)\n  %s)\n' % (n, ps, '\n  '.join(b))
def SI(c, *b): return '(if %s\n    %s)' % (c, '\n    '.join(b))
def VAL(o, si=(), no=()): return '(Utilities|IsValid %s%s%s)' % (o, '\n    (:"Is Not Valid"\n      %s)' % '\n      '.join(no) if no else '', '\n    (:"Is Valid"\n      %s)' % '\n      '.join(si) if si else '')
TM = lambda k: '(select %s %.2f %.2f)' % (G('EnEsp'), X.t[k][1], X.t[k][0])
f = {}
# PREPARAR: al empezar el menu la esfera se dibuja 0,45 s diminuta y transparente (T = 0): crea su material y compila el shader ahi, no al arrancar la calibracion
MINI = lambda s: '(Transformation|SetActorScale3D :NewScale3D (Math|Vector|MakeVector %s %s %s))' % (s, s, s)
CAMF = '(+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (* (Math|Vector|GetForwardVector (Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))) 100.0))'
f['PasoInicio'] = FN('PasoInicio', '', '(CallFunction|PasoMat)', MINI('0.002'), HID('false'))
f['PasoPrepara'] = FN('PasoPrepara', 'Dt', W('Prep', '(- %s Dt)' % G('Prep')), '(Transformation|SetActorLocation :NewLocation %s :bSweep false :bTeleport true)' % CAMF, SI('(<= %s 0.0)' % G('Prep'), HID('true'), MINI('1.0'), PR('preparado')))
f['PasoBuscaV'] = FN('PasoBuscaV', '', W('Voz', '(Actor|GetActorOfClass "%s")' % rc(VOZ)), VAL(G('Voz'), si=[W('EnEsp', '(Class|BPDemoVoiceSC|GetLangES %s)' % G('Voz')), '(Rendering|SetTranslucentSortPriority (Class|BPDemoVoiceSC|GetSub %s) 200)' % G('Voz')]))
# los subtitulos se pintan despues de la esfera. La voz es la del nivel: ya sabe el idioma y cambia sola al par en espanol.
f['PasoVoz'] = FN('PasoVoz', '', VAL(G('Voz'), si=['(Class|BPDemoVoiceSC|Say :self %s :Clip (select (== %s 3) %s (select (== %s 4) %s %s)))' % (G('Voz'), G('Cual'), G('Vo3'), G('Cual'), G('Vo4'), G('Vo5'))]))
f['PasoHud'] = FN('PasoHud', '', W('Kit', '(Actor|GetActorOfClass "%s")' % rc(KIT)), VAL(G('Kit'), si=['(Class|BPDemoHudKitSC|HudInstall %s)' % G('Kit'),
    '(for _h (Actor|GetAllActorsOfClass "%s")\n    (Rendering|SetTranslucentSortPriority (Class|BPZemHud3SC|GetPieza _h) 60))' % rc(Z + 'Blueprints/BP_ZemHud3_SC')]))   # la ventana del HUD (con su DEMO) se pinta despues de la esfera
# centro = los ojos al empezar, de frente al asiento; colgado del pawn: avanza con el viaje y la cabeza se mueve libre adentro
f['PasoColoca'] = FN('PasoColoca', '', '(bind _yaw (.yaw (Transformation|GetActorRotation (Actor|GetActorOfClass "/Script/Engine.PlayerStart"))))',
    '(Transformation|SetActorLocationAndRotation :NewLocation (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 _yaw) :bSweep false :bTeleport true)',
    '(Transformation|AttachActorToActor :ParentActor (Game|GetPlayerPawn 0) :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)')
f['PasoMat'] = FN('PasoMat', '', '(Rendering|SetTranslucentSortPriority %s %s)' % (G('Esfera'), G('Orden')), SC('Exp', IF(G('E'))), SC('Idioma', '(select %s 1.0 0.0)' % G('EnEsp')), SC('Cal', '(select %s 1.0 0.0)' % G('ConCalibracion')),
    SC('Tit', '(select %s 1.0 0.0)' % G('ConTitulo')), SC('Indice', '(select (== %s 1) 60.0 61.0)' % G('E')), SC('DestinoY', G('DestinoY')), SC('DestinoX', G('DestinoX')), SC('T', G('T')))
f['Empezar'] = FN('Empezar', 'Exp ES', W('E', 'Exp'), W('EnEsp', 'ES'), W('Terminado', 'false'), W('N', '(select %s 0 7)' % G('ConCalibracion')), W('T', '(select %s 0.0 %s)' % (G('ConCalibracion'), TM('PO'))),
    '(CallFunction|PasoBuscaV)', '(CallFunction|PasoColoca)', '(CallFunction|PasoMat)', W('Activo', 'true'), HID('false'), PR('empieza'))
# el menu manda por su fase: 8 = ya dijo la bienvenida y espera. Choice 1 Breath, 3 Heart, otro Draw
ME = lambda n: '(Class|BPZemMenuSC|Get%s %s)' % (n, G('Menu'))
f['PasoBuscaM'] = FN('PasoBuscaM', '', VAL(G('Menu'), no=[W('Menu', '(Actor|GetActorOfClass "%s")' % rc(MENUBP))]))
f['PasoMira'] = FN('PasoMira', '', '(CallFunction|PasoBuscaM)', VAL(G('Menu'), si=[SI('(== %s 8)' % ME('Phase'), W('Visto', 'true'), '(CallFunction|PasoBuscaV)',
    '(CallFunction|Empezar :Exp (select (== %s 1) 0 (select (== %s 3) 2 1)) :ES %s)' % (ME('Choice'), ME('Choice'), G('EnEsp')))]))
# el aviso de fin es un tag en este mismo actor. Dos maneras de escribirlo: FIN_A (p5) y, si el registro no tiene Class|Actor|GetTags, FIN_B (p5b)
FIN_A = FN('PasoFin', '', W('Terminado', 'true'), W('Activo', 'false'), '(for _a (Actor|GetAllActorsWithTag "zem_paso")\n    (Utilities|Array|AddUnique (Class|Actor|GetTags _a) "zem_paso_fin"))', PR('terminado'))
FIN_B = FN('PasoFin', '', W('Terminado', 'true'), W('Activo', 'false'), '(Utilities|Array|AddUnique (Variables|Actor|GetTags) "zem_paso_fin")', PR('terminado'))
f['PasoFin'] = FIN_B   # Class|Actor|GetTags no existe en 5.8
def EV(i, t, *b): return SI('(and (== %s %d) (>= %s %s))' % (G('N'), i, G('T'), t), W('N', str(i + 1)), *b)
DI = lambda n: (W('Cual', str(n)), '(CallFunction|PasoVoz)')
f['PasoCal'] = FN('PasoCal', '', EV(0, TM('Z03'), *DI(3)), *([EV(i, TM('L%d' % i), SND('SND_Zem_Senal', '0.8')) for i in (1, 2, 3, 4)] + [EV(5, TM('Z04'), *DI(4), SND('SND_Zem_Indice', '0.8')), EV(6, TM('Z05'), *DI(5))]))
f['PasoPortal'] = FN('PasoPortal', '', EV(7, TM('EN'), '(CallFunction|PasoHud)', PR('HUD')), EV(8, TM('PO'), SND('SND_Zem_Portal', '1.0'), PR('portal')),
    EV(9, TM('TI'), SI(G('ConTitulo'), SND('SND_Zem_Titulo', '1.0')), PR('titulo')), EV(10, '(select %s %s (+ %s 0.3))' % (G('ConTitulo'), TM('FI'), TM('TI')), '(CallFunction|PasoFin)'))
FINT = '(select %s %s (+ %s 0.3))' % (G('ConTitulo'), TM('FI'), TM('TI'))
# el volumen maestro baja en los ultimos 1,8 s (con la cola del titulo): al terminar ya esta en 0 y el menu abre el nivel enseguida, sin salto ni blanco mudo. El nivel lo repone (FBoot).
f['PasoVolumen'] = FN('PasoVolumen', '', SI('(>= %s (- %s 1.8))' % (G('T'), FINT), '(Audio|SetSubmixOutputVolume(lineargain) %s (Math|Float|MapRangeClamped %s (- %s 1.8) (- %s 0.1) 1.0 0.0))' % (G('Mezcla'), G('T'), FINT, FINT)))
f['PasoTick'] = FN('PasoTick', 'Dt', W('T', '(+ %s Dt)' % G('T')), SC('T', G('T')), '(if (< %s 7)\n    (CallFunction|PasoCal)\n    (else\n    (CallFunction|PasoVolumen)\n    (CallFunction|PasoPortal)))' % G('N'))
EVG = '(event EventBeginPlay\n  (CallFunction|PasoInicio))\n\n(event EventTick (DeltaSeconds)\n  (if %s\n    (CallFunction|PasoTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.1))\n    (elif (> %s 0.0)\n      (CallFunction|PasoPrepara :Dt DeltaSeconds)\n      (elif (not %s)\n        (CallFunction|PasoMira)))))\n' % (G('Activo'), G('Prep'), G('Visto'))
wj('codes_paso.json', {'bp': r(B), 'order': list(f), 'codes': f, 'evg': EVG})
# ---- estructura
VO = 'obj:/Script/Engine.SoundBase'
vs = [('T', 'float', 0), ('Prep', 'float', 0), ('N', 'int', 0), ('E', 'int', 0), ('Cual', 'int', 0), ('EnEsp', 'bool', 0), ('Activo', 'bool', 0), ('Terminado', 'bool', 0), ('Visto', 'bool', 0), ('Menu', 'obj:' + rc(MENUBP), 0), ('Voz', 'obj:' + rc(VOZ), 0), ('Kit', 'obj:' + rc(KIT), 0),
      ('Vo3', VO, 0), ('Vo4', VO, 0), ('Vo5', VO, 0), ('Mezcla', 'obj:/Script/Engine.SoundSubmix', 0), ('ConCalibracion', 'bool', 1), ('ConTitulo', 'bool', 1), ('Orden', 'int', 1), ('DestinoY', 'float', 1), ('DestinoX', 'float', 1)]
fun = [(n, [('Exp', 'int'), ('ES', 'bool')] if n == 'Empezar' else ([('Dt', 'float')] if n in ('PasoTick', 'PasoPrepara') else [])) for n in f]
wj('spec_paso.json', {'bps': [{'path': B, 'vars': vs, 'funcs': fun, 'comps': [{'name': 'Esfera', 'class': '/Script/Engine.StaticMeshComponent',
    'props': {'staticMesh': ref('/Engine/BasicShapes/Sphere'), 'overrideMaterials': [ref(M)], 'translucencySortPriority': 40}, 'xf': [[0, 0, 0], [0, 0, 0], [3, 3, 3]]}],
    'cdo': dict({'Prep': 0.45, 'Tags': ['zem_paso'], 'ConCalibracion': True, 'ConTitulo': True, 'Orden': 40, 'DestinoY': 0.77, 'DestinoX': 0.20, 'Mezcla': ref('/Engine/EngineSounds/Submixes/MasterSubmixDefault')}, **{'Vo%d' % i: ref(Z + 'Audio/VO/VO_Z0%d' % i) for i in (3, 4, 5)})}]})
# ---- scripts
shutil.copy2(os.path.join(A, 'T_ZemPasoAtlas.png'), OUT); wj('texturas.json', {'tx': [[TX, D + 'T_ZemPasoAtlas.png']]})
ap = rd(ROOT, 'tools', 'bp_fuentes', 'ObraV7', 'src', 'mat', 'apply_v7_mat.py'); ap = ap.replace("MODE = 'check'\n", "MODE = 'masters'\n"); i = ap.index('PLANDIR = '); ap = ap[:i] + "PLANDIR = '%splan_'" % D + ap[ap.index('\n', i):]
UE = os.path.join(H, 'resultados', 'ue'); CAB = rd(UE, '_cab.py').replace('@D@', D)
def sc(n, t, cambios=(), **k):
    s = rd(A if t.startswith('ue_') else UE, t)
    for a, b in cambios: assert s.count(a) == 1, (t, a); s = s.replace(a, b)
    s = CAB + ''.join('%s = %r\n' % x for x in k.items()) + s; compile(s, n, 'exec'); open(os.path.join(OUT, n), 'w', encoding='utf-8').write(s)
MENU = [("any(x in niv for x in ('L_Zem_Breath', 'L_Zem_Heart', 'L_Zem_Draw'))", "'L_Zem_Menu' in niv"), ("'abrir un L_Zem_* de experiencia'", "'abrir L_Zem_Menu'"), ("['Nuevo', 'Dist']", "['ConCalibracion', 'ConTitulo', 'Orden', 'DestinoY', 'Tags']"),
        ("o['res'] = len(hay('BP_DemoResults_SC')) + len(hay('BP_ZemRes_SC'))", "o['voz'] = len(hay('BP_DemoVoice_SC')) + len(hay('BP_ZemVoz_SC'))")]
sc('p1_texturas.py', 'texturas.py', CUALES=['T_ZemPasoAtlasB']); open(os.path.join(OUT, 'p2_material.py'), 'w', encoding='utf-8').write(ap.replace("PKG = 'sensor'", "PKG = 'paso'")); sc('p3_compila.py', 'compila.py', CUAL=M)
sc('p4_estructura.py', 'estructura.py', [("if t.startswith('obj:') and not EX", "if t.startswith('obj:/Game') and not EX")], SPEC='spec_paso.json')
IDS = sorted({i for s in list(f.values()) + [FIN_B] for i in re.findall(r'\((Class\|[^\s()]+)', s)} | {'Variables|Actor|GetTags', 'Utilities|Array|AddUnique', 'Actor|GetAllActorsWithTag'})
sc('p4b_ids.py', 'ids.py', IDS=IDS, GRAFO=r(B) + ':PasoFin')
wj('codes_fin_b.json', {'bp': r(B), 'codes': {'PasoFin': FIN_B}, 'evg': ''}); sc('p5b_fin_alterno.py', 'grafos.py', JSON='codes_fin_b.json', FUNCS=['PasoFin'], EVG=False)
sc('p5_grafos.py', 'grafos.py', JSON='codes_paso.json', FUNCS=list(f), EVG=True)
sc('p6_colocar.py', 'colocar.py', MENU, BPP=B, ETQ='Zem_Paso', QUITAR=False); sc('p7_guardar_nivel.py', 'guardar.py'); sc('p9_quitar.py', 'colocar.py', MENU, BPP=B, ETQ='Zem_Paso', QUITAR=True)
sc('p8_titulo.py', 'ue_titulo.py', VUELTA=False); sc('p8_titulo_volver.py', 'ue_titulo.py', VUELTA=True)
# ---- control
def cierra(s):
    n = 0; q = False
    for ch in s:
        if ch == '"': q = not q
        if not q: n += (ch == '(') - (ch == ')')
        if n < 0: return False
    return n == 0
us = set()
for k, s in list(f.items()) + [('evg', EVG)]:
    for b in (s.split('\n\n') if k == 'evg' else [s]): assert cierra(b), k
    us |= set(re.findall(r'\(Variables\|Default\|[GS]et(\w+)', s))
    for c in re.findall(r'\(CallFunction\|(\w+)', s): assert c in f, (k, c)
dec = {v[0] for v in vs} | {'Esfera'}; assert us <= dec, us - dec; print('ok', len(f), 'funciones; sin uso:', sorted(dec - us), '->', OUT)
for l in (0, 1): print(('EN', 'ES')[l], 'dura', X.t['FI'][l], 's; solo portal y titulo', round(X.t['FI'][l] - X.t['PO'][l], 2), 's')
