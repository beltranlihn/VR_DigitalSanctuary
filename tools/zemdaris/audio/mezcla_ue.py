# mezcla_ue.py - arma lo que lee el editor (VR_Test/Saved/ClaudeScripts/Zemdaris/audio/) a partir de mezcla.json. Correr despues de cambiar un valor.
import json, os, shutil
import mezcla as m
H = m.H; ED = m.R + '/VR_Test/Saved/ClaudeScripts/Zemdaris/audio/'; G = lambda n: '(Variables|Default|Get%s)' % n; S = lambda n, x: '(Variables|Default|Set%s %s)' % (n, x)
def cat(*p):
    r = p[0]
    for x in p[1:]: r = '(Utilities|String|Append %s %s)' % (r, x)
    return r
P = lambda *p: '(Development|PrintString %s :bPrintToScreen false)' % cat(*p)
I = lambda x: '(Utilities|String|ToString(Integer) %s)' % x; F = lambda x: '(Utilities|String|ToString(Float) %s)' % x
RT = '(Utilities|Time|GetRealTimeSeconds)'; ARCH = cat(G('Nombre'), '"_"', I(G('N')))
VC = '/Game/SoulCharger/Demo/Blueprints/BP_DemoVoice_SC.BP_DemoVoice_SC_C'; V = lambda n: '(Class|BPDemoVoiceSC|Get%s %s)' % (n, G('Voz'))
AC = '/Game/SoulCharger/Demo/Blueprints/BP_DemoAmb_SC.BP_DemoAmb_SC_C'; PC = '/SC_Breath/Blueprints/BP_Pacer_SC.BP_Pacer_SC_C'
# OJO: el nodo de volumen que escribe este texto es la PROPIEDAD; en el editor se reemplaza por la funcion (ver MEZCLA.md, bajada de musica)
# baja los AudioComponent de un actor (musica o anillos) a su volumen propio x Gan. Multiplicador del componente: no pisa sus fundidos de entrada y salida
def BAJA(fn, ref, base): return """(fn %s ()
  (Utilities|IsValid %s
    (:"Is Valid"
      (for _c (Actor|GetComponentsByClass %s "/Script/Engine.AudioComponent")
        (Class|AudioComponent|SetVolumeMultiplier :self _c :VolumeMultiplier (* %s %s))
        %s))))
""" % (fn, G(ref), G(ref), base, G('Gan'), S('NComp', '(+ %s 1)' % G('NComp')))
MX = lambda n: '(Math|Float|Max(Float) %s 0.01)' % G(n)
MEZ = dict(n='BP_ZemMezcla_SC', vars=[['LimQuest', '/Script/Engine.SoundEffectSubmixPreset'], ['LimPC', '/Script/Engine.SoundEffectSubmixPreset'], ['DuckDb', 'float'], ['DuckBaja', 'float'], ['DuckSube', 'float'],
  ['K', 'float'], ['Gan', 'float'], ['NComp', 'int'], ['Voz', VC], ['Amb', AC], ['Pac', PC]], edit=['DuckDb', 'DuckBaja', 'DuckSube'], orden=['BajaMusica', 'BajaAnillos', 'Duck'],
 cdo={'LimQuest': '/Game/Zemdaris/Audio/FX_ZemLimite_Quest.FX_ZemLimite_Quest', 'LimPC': '/Game/Zemdaris/Audio/FX_ZemLimite_PC.FX_ZemLimite_PC', **m.C['duck']},
 ids=['Audio|Effects|ClearMasterSubmixEffects', 'Audio|Effects|AddMasterSubmixEffect', 'Game|GetPlatformName', 'Utilities|String|Contains', 'Class|AudioComponent|SetVolumeMultiplier', 'Actor|GetComponentsByClass', 'Actor|GetActorOfClass',
  'Class|BPDemoVoiceSC|GetSpeaking', 'Class|BPDemoAmbSC|GetVolume', 'Class|BPPacerSC|GetSfxVolume', 'Math|Float|Power', 'Math|Float|Clamp(Float)', 'Math|Float|Max(Float)', 'Utilities|Time|GetWorldDeltaSeconds'],
 dsl={'BajaMusica': BAJA('BajaMusica', 'Amb', '(Class|BPDemoAmbSC|GetVolume %s)' % G('Amb')), 'BajaAnillos': BAJA('BajaAnillos', 'Pac', '(Class|BPPacerSC|GetSfxVolume %s)' % G('Pac')),
  # K va de 0 (normal) a 1 (bajado) mientras la voz habla. En reposo no escribe nada; el ultimo paso deja K = 0 y por lo tanto el volumen exacto de antes
  'Duck': """(fn Duck ()
  (Utilities|IsValid %s
    (:"Is Valid"
      (if (or %s (> %s 0.0))
        (if (<= %s 0.0)
          %s)
        %s
        %s
        %s
        (CallFunction|BajaMusica)
        (CallFunction|BajaAnillos)
        (if (<= %s 0.0)
          %s)))))
""" % (G('Voz'), V('Speaking'), G('K'), G('K'), P('"ZEM duck=baja t="', F('(Utilities|Time|GetRealTimeSeconds)')),
   S('K', '(Math|Float|Clamp(Float) (+ %s (select %s (/ (Utilities|Time|GetWorldDeltaSeconds) %s) (/ (Utilities|Time|GetWorldDeltaSeconds) (- 0.0 %s)))) 0.0 1.0)' % (G('K'), V('Speaking'), MX('DuckBaja'), MX('DuckSube'))),
   S('Gan', '(Math|Float|Power 10.0 (/ (* %s %s) -20.0))' % (G('DuckDb'), G('K'))), S('NComp', '0'), G('K'), P('"ZEM duck=vuelve sonidos="', I(G('NComp')), '" gan="', F(G('Gan')), '" t="', F('(Utilities|Time|GetRealTimeSeconds)'))),
  'EventGraph': """(event EventBeginPlay ()
  (Audio|Effects|ClearMasterSubmixEffects)
  (if (Utilities|String|Contains (Game|GetPlatformName) "Android")
    (Audio|Effects|AddMasterSubmixEffect %s)
    (else
      (Audio|Effects|AddMasterSubmixEffect %s)))
  (Variables|Default|SetVoz (Actor|GetActorOfClass "%s"))
  (Variables|Default|SetAmb (Actor|GetActorOfClass "%s"))
  (Variables|Default|SetPac (Actor|GetActorOfClass "%s"))
  %s)

(event EventTick (DeltaSeconds)
  (CallFunction|Duck))
""" % (G('LimQuest'), G('LimPC'), VC, AC, PC, P('"ZEM mezcla=limitador "', '(Game|GetPlatformName)'))})
GRA = dict(n='BP_ZemGrabar_SC', vars=[['bGrabar', 'bool'], ['Corte', 'float'], ['N', 'int'], ['Activo', 'bool'], ['Nombre', 'string'], ['Voz', VC], ['UltT', 'float']], edit=['bGrabar', 'Corte'], orden=['Empezar', 'Terminar', 'Cortar', 'Mirar'], cdo={'bGrabar': False, 'Corte': 60.0},
 ids=['Audio|Recording|StartRecordingOutput', 'Audio|Recording|FinishRecordingOutput', 'Game|GetCurrentLevelName', 'Utilities|String|ToLower', 'Utilities|String|RightChop', 'Utilities|Time|GetRealTimeSeconds', 'Utilities|Time|SetTimerbyFunctionName', 'Utilities|ParseParam', 'Utilities|GetCommandLine', 'Utilities|String|ToString(Float)', 'Class|BPDemoVoiceSC|GetSpeaking', 'Class|BPDemoVoiceSC|GetT', 'Class|BPDemoVoiceSC|GetDur', 'Class|BPDemoVoiceSC|GetClip2'],
 dsl={'Empezar': '(fn Empezar ()\n  %s\n  (Audio|Recording|StartRecordingOutput (+ (* %s 2.0) 4.0))\n  %s)\n' % (S('N', '(+ %s 1)' % G('N')), G('Corte'), P('"ZEM graba="', ARCH, '" t="', F(RT))),
  'Terminar': '(fn Terminar ()\n  (Audio|Recording|FinishRecordingOutput :ExportType "WavFile" :Name %s :Path "Zem")\n  %s)\n' % (ARCH, P('"ZEM grabado="', ARCH, '" t="', F(RT))),
  'Cortar': '(fn Cortar ()\n  (CallFunction|Terminar)\n  (CallFunction|Empezar))\n',
  # frase nueva = la voz habla y su reloj T volvio atras (Say lo pone en 0). t = ahora - T: el instante en que empezo, aunque se mire cada 0,05 s
  'Mirar': '''(fn Mirar ()
  (Utilities|IsValid %s
    (:"Is Valid"
      (if %s
        (if (< %s %s)
          %s)
        %s
        (else
          %s)))))
''' % (G('Voz'), V('Speaking'), V('T'), G('UltT'), P('"ZEM voz="', '(Utilities|GetObjectName %s)' % V('Clip2'), '" dur="', F(V('Dur')), '" t="', F('(- %s %s)' % (RT, V('T')))), S('UltT', V('T')), S('UltT', '9999.0')),
  'EventGraph': '''(event EventBeginPlay ()
  (if (or %s (Utilities|ParseParam (Utilities|GetCommandLine) "ZemGrabar"))
    (bind _nv (Game|GetCurrentLevelName true))
    %s
    %s
    (CallFunction|Empezar)
    (Utilities|Time|SetTimerbyFunctionName self "Cortar" %s true)
    (Variables|Default|SetVoz (Actor|GetActorOfClass "%s"))
    (Variables|Default|SetUltT 9999.0)
    (Utilities|Time|SetTimerbyFunctionName self "Mirar" 0.05 true)))

(event EventEndPlay (EndPlayReason)
  (if %s
    (CallFunction|Terminar)))
''' % (G('Grabar'), S('Nombre', '(Utilities|String|ToLower (Utilities|String|RightChop _nv 2))'), S('Activo', 'true'), G('Corte'), VC, G('Activo'))})
for d in (MEZ, GRA):
    for k, v in d['dsl'].items(): assert v.count('(') == v.count(')'), k
Z = '/Game/Zemdaris/Audio/VO%s/%s.%s'; J = dict(voces={Z % ('_ES' if n.endswith('_ES') else '', n, n): m.volvo(n) for n in m.NIV['nuevas']}, musica_vol=m.C['musica_vol'], pacer_sfx_vol=m.C['pacer_sfx_vol'], bps=[MEZ, GRA])
json.dump(J, open(ED + 'mezcla_ue.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for f in ('ue_3_mezcla.py', 'ue_4_nivel.py', 'ue_5_duck.py'): shutil.copyfile(H + '/' + f, ED + f)
print(len(J['voces']), 'voces;', [d['n'] for d in J['bps']])
