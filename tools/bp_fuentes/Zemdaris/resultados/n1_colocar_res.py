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
BPP = '/Game/Zemdaris/Blueprints/BP_ZemPanelRes_SC'
ETQ = 'Zem_Resultados'
QUITAR = False
# con L_Zem_Breath, _Heart o _Draw abierto: coloca UNA instancia de BPP (o la borra si QUITAR). NO guarda: despues del PIE, n2_guardar_nivel.
def run():
    try:
        m = no_listo(False)
        if m: return fin({'PARAR': m})
        niv = rp(T(SCN + 'get_current_level', {})[1]); N = BPP.rsplit('/', 1)[1]; o = {'nivel': niv}
        if not any(x in niv for x in ('L_Zem_Breath', 'L_Zem_Heart', 'L_Zem_Draw')): return fin({'PARAR': 'abrir un L_Zem_* de experiencia', 'nivel': niv})
        if not EX(BPP): return fin({'PARAR': 'no existe ' + BPP})
        def hay(q): return [rp(a) for a in (T(SCN + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or []) if q + '_C' in rp(a).split('.')[-1]]
        L = hay(N); o['antes'] = len(L); o['kit'] = len(hay('BP_DemoHudKit_SC')); o['res'] = len(hay('BP_DemoResults_SC')) + len(hay('BP_ZemRes_SC'))
        if QUITAR:
            for a in L: T(SCN + 'remove_from_scene', {'actor': ref(a)})
        elif not L:
            ok, s = T(SCN + 'add_to_scene_from_asset', {'asset_path': BPP, 'name': N + '_C_0', 'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
            if not ok: return fin({'PARAR': 'no se coloco'})
            T(AC + 'set_label', {'actor': ref(rp(s[0] if isinstance(s, list) else s)), 'label': ETQ})
        L = hay(N); o['ahora'] = len(L)
        if L: o['perillas'] = lee(L[0], ['Nuevo', 'Dist'])
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
