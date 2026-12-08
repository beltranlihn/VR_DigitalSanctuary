import json, time
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Zemdaris/resultados/'
X = 'editor_toolset.toolsets.'
BT = X + 'blueprint.BlueprintTools.'; AS = X + 'asset.AssetTools.'; OT = X + 'object.ObjectTools.'; AC = X + 'actor.ActorTools.'; SCN = X + 'scene.SceneTools.'
MT = X + 'material.MaterialTools.'; MIT = X + 'material_instance.MaterialInstanceTools.'; TXT = X + 'texture.TextureTools.'
ERR = []; T0 = time.time()
def T(n, p):
    try: return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def R(p): return p + '.' + p.rsplit('/', 1)[1]
def ref(x): return {'refPath': x}
def EX(p): ok, v = T(AS + 'exists', {'path': p}); return bool(ok and v)
def pon(x, d): return T(OT + 'set_properties', {'instance': ref(x), 'values': json.dumps(d)})[0]
def lee(x, ks):
    ok, v = T(OT + 'get_properties', {'instance': ref(x), 'properties': ks})
    try: return json.loads(v) if isinstance(v, str) else v
    except BaseException: return v
def arch(f):
    ok, s = T(AS + 'read_file', {'file_path': D + f}); s = s if isinstance(s, str) or not s else s.get('content'); return json.loads(s)
def fin(o):
    q = {}
    for k in o: q[str(k)] = o[k] if (o[k] is None or isinstance(o[k], (str, int, float, bool))) else json.dumps(o[k], default=str)[:2500]
    q['seg'] = round(time.time() - T0, 1); q['err'] = ' || '.join(ERR[:8]); return q
def no_listo(neutro=True):
    ok, p = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if not ok or p is not False: return 'hay PIE corriendo'
    ok, c = T(SCN + 'get_current_level', {})
    if neutro and 'Test_QuestCtrl' not in rp(c): return 'abrir antes Test_QuestCtrl (ahora: %s)' % rp(c)
    return ''
def limpia(g):
    ok, ns = T(BT + 'find_nodes', {'graph': ref(g), 'title': ''})
    for n in (ns or []):
        if 'FunctionEntry' not in rp(n): T(BT + 'delete_node', {'node': ref(rp(n))})
IDS = ['Class|BPBreathRigSC|GetBreathSigned', 'Class|BPCTBToolNC|GetStrokeHistory', 'Class|BPDemoHudKitSC|GetArt', 'Class|BPDemoHudKitSC|GetHeart', 'Class|BPDemoHudKitSC|GetHud', 'Class|BPDemoHudKitSC|GetMode', 'Class|BPDemoHudKitSC|GetRig', 'Class|BPDemoHudKitSC|GetSetup', 'Class|BPDemoHudKitSC|GetShowNow', 'Class|BPDemoHudKitSC|GetShown', 'Class|BPDemoHudKitSC|GetTimeLeft', 'Class|BPDemoHudKitSC|GetVanished', 'Class|BPDemoHudKitSC|SetMode', 'Class|BPHeartManagerSC|GetBeatCount', 'Class|BPHeartManagerSC|GetBeatEnv', 'Class|BPSoulHUD3DSC|GetArt', 'Class|BPSoulHUD3DSC|GetSister', 'Class|BPTBDirectorNC|GetTBTool', 'Class|BPZemFlowSC|GetPhase', 'Class|BPZemFlowSC|GetStageT', 'Class|ChildActorComponent|GetChildActor', 'Components|Animation|PlayAnimation']
GRAFO = '/Game/Zemdaris/Blueprints/BP_ZemHud3_SC.BP_ZemHud3_SC:HudTick'
# busca en el registro de nodos los ids de IDS que no tienen antecedente. Solo lee. 'faltan' tiene que salir vacio antes de escribir grafos. Despues de la estructura, con Test_QuestCtrl.
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        o = {}; faltan = []
        for i in IDS:
            if time.time() - T0 > 45: faltan.append(i + ' (sin tiempo)'); continue
            ok, L = T(BT + 'find_node_types', {'graph': ref(GRAFO), 'type_id_filter': i, 'context_pins': []}); s = [(x['type_id'] if isinstance(x, dict) and 'type_id' in x else str(x)) for x in (L or [])]
            if i not in s: faltan.append(i); o[i] = s[:6]
        o['faltan'] = faltan; o['mirados'] = len(IDS); return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
