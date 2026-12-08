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
JSON = 'codes_panel.json'
FUNCS = ['PanInicio', 'PanBoton', 'PanBotonVe', 'PanPrepara', 'PanColoca', 'Abrir', 'Cerrar', 'PanBusca', 'PanVigila', 'PanSigue', 'PanTick']
EVG = True
# escribe FUNCS (y el EventGraph si EVG) del Blueprint de JSON, compila y guarda solo si no hubo errores. Corta a los 45 s: 'faltan' dice que queda.
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        d = arch(JSON); B = d['bp']; mal = {}; faltan = []; o = {}
        if not EX(B.split('.')[0]): return fin({'PARAR': 'no existe ' + B})
        for n in FUNCS + (['EventGraph'] if EVG else []):
            if time.time() - T0 > 45: faltan.append(n); continue
            limpia(B + ':' + n); k = len(ERR)
            if not T(BT + 'write_graph_dsl', {'graph': ref(B + ':' + n), 'code': d['evg'] if n == 'EventGraph' else d['codes'][n]})[0]: mal[n] = ERR[k:k + 1]
        ok, c = T(BT + 'compile_blueprint', {'blueprint': ref(B)}); o['mal'] = mal; o['faltan'] = faltan; o['compila'] = str(c)[:900] if ok else 'FALLO ' + str(ERR[-1:])
        o['guarda'] = T(AS + 'save_assets', {'asset_paths': [B.split('.')[0]]})[0] if ok and not mal and not faltan else 'NO guardado'
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
