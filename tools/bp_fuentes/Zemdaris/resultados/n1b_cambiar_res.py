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
PADRE = '/Game/SoulCharger/Demo/Blueprints/BP_DemoResults_SC'
HIJA = '/Game/Zemdaris/Blueprints/BP_ZemRes_SC'
ESTADO = ['RTs', 'MIDs', 'SerCalm', 'SerHeart', 'Scores', 'Shown', 'bShown']
VOLVER = False
# en el L_Zem_* de experiencia abierto: cambia el actor de resultados PADRE por HIJA (o al reves si VOLVER), con lo que la instancia pisa, su lugar, etiqueta y tags.
# Mismo procedimiento que la voz (ue_4_nivel.py). No guarda: despues del PIE, n2_guardar_nivel. La hija no dibuja: solo se pone con BP_ZemPanelRes_SC en el nivel.
CP = {'AppearLuz': ['AppearSound', 'VanishSound']}
def uno(x, k):
    d = lee(x, [k]); return list(d.values())[0] if isinstance(d, dict) and d else None
def cls(x): return rp(T(OT + 'get_class', {'instance': ref(x)})[1]).split('.')[-1]
def comps(x): return {rp(c).split('.')[-1]: rp(c) for c in (T(AC + 'get_components', {'actor': ref(x)})[1] or [])}
def igual(a, b): return json.dumps(a) == json.dumps(b)
def run():
    try:
        m = no_listo(False); niv = rp(T(SCN + 'get_current_level', {})[1])
        if m or not any(x in niv for x in ('L_Zem_Breath', 'L_Zem_Heart', 'L_Zem_Draw')): return fin({'PARAR': m or 'abrir un L_Zem_* de experiencia', 'nivel': niv})
        L = [rp(a) for a in (T(SCN + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or [])]; o = {'nivel': niv, 'actores_antes': len(L)}
        NP, NH = PADRE.rsplit('/', 1)[1] + '_C', HIJA.rsplit('/', 1)[1] + '_C'; de, a = (HIJA, PADRE) if VOLVER else (PADRE, HIJA)
        vs = [(x, c) for x, c in [(x, cls(x)) for x in L if 'Result' in x or 'ZemRes' in x] if c in (NP, NH)]
        if len(vs) != 1: return fin(dict(o, PARAR='se esperaba un actor de resultados', hay=[x for x, c in vs]))
        if not VOLVER and not any('BP_ZemPanelRes_SC' in x for x in L): return fin(dict(o, PARAR='primero n1_colocar_res: sin el panel nuevo no se veria ningun resultado'))
        v, c = vs[0]
        if c == R(a).split('.')[-1] + '_C': return fin(dict(o, ya_estaba=c))
        cdo = de + '.Default__' + de.rsplit('/', 1)[1] + '_C'; c0 = comps(v); dif = {}
        for n in (T(BT + 'list_variables', {'blueprint': ref(R(PADRE))})[1] or []):
            n = n['name'] if isinstance(n, dict) else str(n)
            if n in c0 or n in ESTADO: continue
            i = uno(v, n)
            if not igual(i, uno(cdo, n)): dif[n] = i
        lab = T(AC + 'get_label', {'actor': ref(v)})[1]; tags = T(AC + 'get_tags', {'actor': ref(v)})[1] or []; xf = T(AC + 'get_actor_transform', {'actor': ref(v)})[1]
        ok, nv = T(SCN + 'add_to_scene_from_class', {'actor_type': ref(R(a) + '_C'), 'name': a.rsplit('/', 1)[1], 'xform': xf})
        if not ok or not nv: return fin(dict(o, PARAR='no se creo; el viejo sigue en su sitio'))
        nv = rp(nv); c1 = comps(nv); cd = []
        for k in dif: pon(nv, {k: dif[k]})
        for k in CP:
            for q in CP[k]:
                if k in c0 and k in c1:
                    i = uno(c0[k], q)
                    if not igual(i, uno(c1[k], q)): pon(c1[k], {q: i}); cd.append(k + '.' + q)
        for t in tags: T(AC + 'add_tag', {'actor': ref(nv), 'tag': t})
        mal = [k for k in dif if not igual(uno(nv, k), dif[k])]
        if mal: T(SCN + 'remove_from_scene', {'actor': ref(nv)}); return fin(dict(o, PARAR='valores que no pasaron; se dejo el viejo', cuales=mal))
        T(SCN + 'remove_from_scene', {'actor': ref(v)}); T(AC + 'set_label', {'actor': ref(nv), 'label': lab})
        return fin(dict(o, clase=cls(nv), etiqueta=lab, pisados=dif, comps=cd, tags=tags, actores_despues=len(T(SCN + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or [])))
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
