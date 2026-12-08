# preparar.py: arma lo que lee el editor en VR_Test/Saved/ClaudeScripts/Zemdaris/instr/: texturas, plan del material (formato de
# apply_v7_mat.py), DSL del Blueprint y los scripts para execute_tool_script. No toca Unreal. Correr despues de render_laminas.py.
import json, os, shutil
A = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(A + '/../../..'); D = RAIZ + '/VR_Test/Saved/ClaudeScripts/Zemdaris/instr'
os.makedirs(D + '/tex', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); RD = D.replace('\\', '/') + '/'
TEX = ['T_ZemInstrFig', 'T_ZemInstrDrawR', 'T_ZemInstrDrawL', 'T_ZemInstrTxtEN', 'T_ZemInstrTxtES']
for t in TEX: shutil.copy(f'{A}/tex/{t}.png', f'{D}/tex/{t}.png')
TF, MF, BF = '/Game/Zemdaris/Textures', '/Game/Zemdaris/Materials', '/Game/Zemdaris/Blueprints'
# ---- material ----
esc = [('T', -10.0), ('Sale', 0.0), ('Exp', 0.0), ('Idi', 0.0), ('Mano', 0.0), ('Senal', 0.0), ('Zona', 0.0)]
lam = [('Brillo', 0.92), ('Opacity', 0.5), ('Dither', 1.0)]
params = [dict(name='Color', kind='vector', default=[0.930111, 0.921582, 0.896269, 1.0], group='1 - Lamina'), dict(name='Tinta', kind='vector', default=[0.068478, 0.06301, 0.057805, 1.0], group='1 - Lamina')]
params += [dict(name=n, kind='scalar', default=v, group='1 - Lamina') for n, v in lam] + [dict(name=n, kind='scalar', default=v, group='2 - Reloj y estado') for n, v in esc]
params += [dict(name='Img', kind='texobj', default=TF + '/T_ZemInstrFig', sampler='SAMPLERTYPE_Color', group='3 - Texturas'), dict(name='Txt', kind='texobj', default=TF + '/T_ZemInstrTxtEN', sampler='SAMPLERTYPE_LinearColor', group='3 - Texturas')]
P = lambda n, pin='': dict(name=n, src=dict(kind='param', param=n, pin=pin))
ent = [dict(name='UV', src=dict(kind='node', desc='UV0', pin='')), dict(name='Px', src=dict(kind='node', desc='PXP', pin='PixelPosition')), P('Color', 'RGB'), P('Tinta', 'RGB')] + [P(n) for n, _ in lam + esc] + [P('Img'), P('Txt')]
M = dict(material=MF + '/M_ZemInstr_SC', flags=dict(shadingModel='MSM_Unlit', blendMode='BLEND_Translucent', twoSided=False, floatPrecisionMode='MFPM_Full_MaterialExpressionOnly', bUseTranslucencyVertexFog=False, bUsedWithSkeletalMesh=True, bUsedWithMorphTargets=True),
         params=params, textures=[], nodes=[dict(desc='UV0', cls='MaterialExpressionTextureCoordinate', props=dict(CoordinateIndex=0)), dict(desc='PXP', cls='MaterialExpressionScreenPosition', props={})],
         customs=[dict(desc='InstrPS', outputType='CMOT_Float3', additionalOutputs=[dict(outputName='Alpha', outputType='CMOT_Float1')], code=open(A + '/InstrPS.hlsl', encoding='utf-8').read(), inputs=ent)], links=[],
         outputs=[dict(prop='MP_EmissiveColor', **{'from': dict(kind='custom', desc='InstrPS', pin='return')}), dict(prop='MP_Opacity', **{'from': dict(kind='custom', desc='InstrPS', pin='Alpha')})])
MIS = [(f'MI_ZemInstr_{i}_{l}_SC', f'T_ZemInstr{i}', l, o) for i, o in (('Fig', 0.5), ('DrawR', 0.62), ('DrawL', 0.62)) for l in ('EN', 'ES')]
inst = [dict(path=f'{MF}/{n}', parent=MF + '/M_ZemInstr_SC', scalars=dict(Opacity=o), vectors={}, textures=dict(Img=f'{TF}/{t}', Txt=f'{TF}/T_ZemInstrTxt{l}')) for n, t, l, o in MIS]
json.dump(dict(materials=[M], instances=inst, assign={}, mpcs=[]), open(D + '/plan_instr.json', 'w', encoding='utf-8'), indent=1)
src = open(RAIZ + '/VR_Test/Saved/ClaudeScripts/ObraV7/src/mat/apply_v7_mat.py', encoding='utf-8').read()
src = src.replace("PKG = 'sensor'", "PKG = 'instr'").replace("C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/plan_", RD + 'plan_')
assert RD in src and "PKG = 'instr'" in src; open(D + '/2_material.py', 'w', encoding='utf-8').write(src)
# ---- Blueprint ----
g, s = (lambda n: f'(Variables|Default|Get{n})'), (lambda n, v: f'(Variables|Default|Set{n} {v})')
HID, TICK, SPM, PLAY = 'Rendering|SetActorHiddenInGame', 'Actor|Tick|SetActorTickEnabled', 'Rendering|Material|SetScalarParameterValueonMaterials', 'Components|Animation|PlayAnimation'
F = lambda n: f'(Math|Conversions|ToFloat(Integer) {g(n)})'
spm = lambda n, v: f'  ({SPM} {g("Panel")} "{n}" {v})\n'
FL = lambda n: f'(Class|BPZemFlowSC|Get{n} {g("Flow")})'
FUN = [
 ('ZInit', [], '(fn ZInit ()\n  ' + '\n  '.join([s('Abierto', 'false'), s('Cerrando', 'false'), s('Desarma', 'false'), s('TA', '0.0'), s('TS', '0.0'), s('Zona', '0.0'), s('ZonaObj', '0.0'), s('Senal', '0.0'), f'({HID} self true)', f'({TICK} self false)']) + ')'),
 # a 150 cm de la cabeza, hacia donde mira el PlayerStart; la cara del panel es su +Y local
 ('ZUbicar', [], '(fn ZUbicar ()\n  (bind _yaw (.yaw (Transformation|GetActorRotation (Game|GetPlayerPawn 0))))\n  (if ' + g('Ubicar') + '\n    (Transformation|SetActorLocationAndRotation self (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (Math|Vector|MakeVector (* (Math|Trig|Cos(Degrees) _yaw) ' + g('Dist') + ') (* (Math|Trig|Sin(Degrees) _yaw) ' + g('Dist') + ') ' + g('Alto') + ')) (Math|Rotator|MakeRotator 0.0 0.0 (+ _yaw 90.0)) false true)))'),
 ('Abrir', [('Exp', 'int'), ('Idioma', 'int'), ('Mano', 'int')], '(fn Abrir (Exp Idioma Mano)\n  (CallFunction|ZInit)\n  ' + '\n  '.join([s('ExpI', 'Exp'), s('IdiI', 'Idioma'), s('ManoI', 'Mano'), s('Abierto', 'true'), '(CallFunction|ZUbicar)',
    f'(Rendering|Material|SetMaterial {g("Panel")} 1 (Utilities|Array|Get(acopy) {g("Pieles")} (+ Idioma (select (>= Exp 2) (+ 2 (* Mano 2)) 0))))', f'({HID} self false)', f'({TICK} self true)', f'({PLAY} {g("Panel")} {g("AnimArmar")} false)', '(Development|PrintString "ZEMINSTR: abre" :bPrintToScreen false)']) + ')'),
 ('Cerrar', [], '(fn Cerrar ()\n  (if ' + g('Abierto') + '\n    ' + s('Cerrando', 'true') + '\n    ' + s('Abierto', 'false') + '\n    (Development|PrintString "ZEMINSTR: cierra" :bPrintToScreen false)))'),
 ('Appear', [('Exp', 'int')], '(fn Appear (Exp)\n  (bind _o (Class|GameModeBase|GetOptionsString (Game|GetGameMode)))\n  (CallFunction|Abrir :Exp Exp :Idioma (select (Utilities|String|Contains (GameOptions|ParseOption _o "Lang") "es") 1 0) :Mano (select (Utilities|String|Contains (GameOptions|ParseOption _o "Hand") "l") 1 0)))'),
 ('Vanish', [], '(fn Vanish ()\n  (CallFunction|Cerrar))'),
 ('SetSignal', [('V', 'float')], '(fn SetSignal (V)\n  ' + s('Senal', 'V') + ')'),
 ('SetZone', [('In', 'bool')], '(fn SetZone (In)\n  ' + s('ZonaObj', '(select In 1.0 0.0)') + ')'),
 # Draw: la voz manda. El director avisa que frase suena (1, 2, 3) y el panel salta a esa frase; 15,3 = la primera frase dentro del bucle
 ('Frase', [('N', 'int')], '(fn Frase (N)\n  (if (and ' + g('Abierto') + ' (and (== ' + g('ExpI') + ' 2) (> ' + g('TA') + ' 2.0)))\n    ' + s('TA', '(select (<= N 1) 15.3 (select (== N 2) 4.1 8.2))') + '))'),
 # 0,0 el contenido se desvanece (0,6 s) · 0,7 el panel se desarma (1,2 s) · 1,95 oculto y avisa
 ('ZFin', [], '(fn ZFin ()\n  (if (and ' + g('Cerrando') + ' (and (not ' + g('Desarma') + ') (>= ' + g('TS') + ' 0.7)))\n    ' + s('Desarma', 'true') + f'\n    ({PLAY} {g("Panel")} {g("AnimDesarmar")} false)\n    (elif (>= ' + g('TS') + ' 1.95)\n      (CallFunction|ZInit)\n      (Development|PrintString "ZEMINSTR: cerrado" :bPrintToScreen false)\n      (Default|CallCerrado))))'),
 ('ZTick', [('Dt', 'float')], '(fn ZTick (Dt)\n  (CallFunction|ZSenal)\n  ' + s('TA', f'(+ {g("TA")} Dt)') + '\n  ' + s('TS', f'(+ {g("TS")} (select {g("Cerrando")} Dt 0.0))') + '\n  ' + s('Zona', f'(Math|Interpolation|FInterptoConstant {g("Zona")} {g("ZonaObj")} Dt 1.25)') + '\n'
    + spm('T', f'(+ {g("TA")} 0.4)') + spm('Sale', f'(/ {g("TS")} 0.6)') + spm('Exp', F('ExpI')) + spm('Idi', F('IdiI')) + spm('Mano', F('ManoI')) + spm('Senal', g('Senal')) + spm('Zona', g('Zona')) + '  (CallFunction|ZFin))'),
 # El director (BP_ZemFlow_SC) no puede llamar funciones de una clase nueva sin reabrir el editor (gotcha 17): la despierta por NOMBRE (SetTimerbyFunctionName "ZInsAbre", "ZInsFrase", "ZInsDoCerrar")
 # y el panel LEE del director lo demas: variables viejas, que el catalogo si ve. El director numera 0 Breath, 1 Draw, 2 Heart; el panel 0 Breath, 1 Heart, 2 Draw
 ('ZAbre', [], '(fn ZAbre ()\n  ' + s('Flow', '(Actor|GetActorOfClass "' + BF + '/BP_ZemFlow_SC.BP_ZemFlow_SC_C")') + '\n  (bind _e ' + FL('Exp') + ')\n  (CallFunction|Abrir :Exp (select (== _e 1) 2 (select (== _e 2) 1 0)) :Idioma (select (Class|BPDemoVoiceSC|GetLangES ' + FL('Voice') + ') 1 0) :Mano (select ' + FL('Right') + ' 0 1)))'),
 ('ZFrase', [], '(fn ZFrase ()\n  (CallFunction|Frase :N ' + FL('Page') + '))'),
 ('ZSenal', [], '(fn ZSenal ()\n  (Utilities|IsValid ' + g('Flow') + '\n    (:"Is Valid"\n      (if (== ' + g('ExpI') + ' 0)\n        (CallFunction|SetSignal :V (* (+ (Class|BPBreathRigSC|GetBreathSigned ' + FL('BRig') + ') 1.0) 0.5))\n        (CallFunction|SetZone :In (Class|BPBreathRigSC|GetZone ' + FL('BRig') + '))\n        (elif (== ' + g('ExpI') + ' 1)\n          (CallFunction|SetSignal :V (Class|BPHeartManagerSC|GetBeatEnv ' + FL('HM') + '))\n          (CallFunction|SetZone :In (Class|BPHeartManagerSC|GetHeartZone ' + FL('HM') + ')))))))'),
 # BeginPlay; Auto 0..2 (perilla de prueba, -1 en el recorrido) abre solo
 ('ZArranca', [], '(fn ZArranca ()\n  (CallFunction|ZInit)\n  (if (>= ' + g('Auto') + ' 0)\n    (CallFunction|Abrir :Exp ' + g('Auto') + ' :Idioma ' + g('AutoIdioma') + ' :Mano ' + g('AutoMano') + ')))'),
]
MP = '/Game/SoulCharger/ObraV7/Modelos/PanelInstr/'; R = lambda p: p + '.' + p.rsplit('/', 1)[1]
# nombres unicos en todo el proyecto: con uno repetido, CallFunction|X se cablea callado a la funcion homonima de otro Blueprint
import re
NU = {n: 'ZIns' + (n[1:] if n[0] == 'Z' else 'Do' + n) for n, _, _ in FUN}; assert len(set(NU.values())) == len(NU)
FUN = [(NU[n], p, re.sub(r'(^\(fn |CallFunction\|)(\w+)', lambda m: m[1] + NU[m[2]], c)) for n, p, c in FUN]
bp = dict(nombre='BP_ZemInstr_SC', carpeta=BF, funcs=[[n, c, [list(x) for x in p]] for n, p, c in FUN],
  vars=[['bAbierto', 'bool'], ['bCerrando', 'bool'], ['bDesarma', 'bool'], ['bUbicar', 'bool'], ['ExpI', 'int'], ['IdiI', 'int'], ['ManoI', 'int'], ['TA', 'float'], ['TS', 'float'], ['Zona', 'float'], ['ZonaObj', 'float'], ['Senal', 'float'], ['Dist', 'float'], ['Alto', 'float'], ['Auto', 'int'], ['AutoIdioma', 'int'], ['AutoMano', 'int']],
  objs=[['AnimArmar', '/Script/Engine.AnimSequence', ''], ['AnimDesarmar', '/Script/Engine.AnimSequence', ''], ['Pieles', '/Script/Engine.MaterialInterface', 'Array'], ['Flow', BF + '/BP_ZemFlow_SC.BP_ZemFlow_SC_C', '']],
  editables=['bUbicar', 'Dist', 'Alto', 'Auto', 'AutoIdioma', 'AutoMano'], evento='Cerrado',
  cdo=[{'bUbicar': True}, {'Dist': 150.0}, {'Alto': -2.0}, {'Auto': -1}, {'AnimArmar': {'refPath': R(MP + 'A_PanelInstr_Armado_SC')}}, {'AnimDesarmar': {'refPath': R(MP + 'A_PanelInstr_Desarmado_SC')}}, {'Pieles': [{'refPath': R(f'{MF}/{m[0]}')} for m in MIS]}],
  panel=[{'skinnedAsset': {'refPath': R(MP + 'SK_PanelInstr_SC')}}, {'overrideMaterials': [{'refPath': R('/Game/SoulCharger/ObraV7/Materials/PanelInstr/M_PanelInstr_SC')}, {'refPath': R(f'{MF}/{MIS[0][0]}')}]}, {'CastShadow': False}, {'CollisionProfileName': 'NoCollision'}, {'BoundsScale': 1.5}, {'TranslucencySortPriority': 5}])
json.dump(bp, open(D + '/bp_instr.json', 'w', encoding='utf-8'), indent=1)
json.dump([dict(n=t, png=RD + f'tex/{t}.png', carpeta=TF, props=[{'SRGB': 'Txt' not in t}, {'CompressionSettings': 'TC_Default' if 'Txt' in t else 'TC_BC7'}, {'NeverStream': True}]) for t in TEX], open(D + '/tex_instr.json', 'w'), indent=1)
for f in ('1_texturas.py', '3_bp.py', '4_enganche.py'): shutil.copy(f'{A}/{f}', f'{D}/{f}')
import generar_enganche                                                # enganche.json: ShowPanel, HidePanel y lo que escuchan
txt = ''
for f, c, p in [(x[0], x[1], x[2]) for x in bp['funcs']]:
    if c.count('(') != c.count(')'): raise SystemExit('parentesis: ' + f + '\n' + c)
    txt += c + '\n\n'
open(A + '/BP_ZemInstr.dsl', 'w', encoding='utf-8').write(txt); print('listo:', D, os.listdir(D))
