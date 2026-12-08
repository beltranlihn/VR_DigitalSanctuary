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
OVR = ['ResEnsure', 'DrawEEG', 'DrawPulse', 'DrawBreath', 'DrawCalm', 'ResLabels']
# crea HIJA como clase hija de PADRE y sobrescribe OVR (funciones heredadas sin retorno = eventos) con una llamada a Nada, que solo deja una linea en el log.
# Asi el cuadro de la demo conserva ResData, Shown y sus sonidos, pero no dibuja en Canvas. Test_QuestCtrl abierto, sin PIE. Idempotente.
def info(n):
    ok, i = T(BT + 'get_node_infos', {'nodes': [ref(n)]}); i = i[0] if isinstance(i, list) and i else i
    return i if isinstance(i, dict) else {}
def pin(n, salida, nom):
    for p in (info(n).get('output_pins' if salida else 'input_pins') or []):
        if str(p.get('name', '')).lower() == nom: return p.get('pin_id')
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        o = {}; B = R(HIJA); Bo = ref(B); g = B + ':EventGraph'; mal = []
        if not EX(HIJA): o['crea'] = T(BT + 'create', {'folder_path': HIJA.rsplit('/', 1)[0], 'asset_name': HIJA.rsplit('/', 1)[1], 'asset_type': ref(R(PADRE) + '_C')})[0]
        o['padre'] = rp(T(BT + 'get_parent', {'blueprint': Bo})[1])
        if PADRE.rsplit('/', 1)[1] not in o['padre']: return fin(dict(o, PARAR='el padre no es ' + PADRE))
        if (':Nada"') not in json.dumps(T(BT + 'list_graphs', {'blueprint': Bo})[1]):
            T(BT + 'add_function_graph', {'blueprint': Bo, 'graph_name': 'Nada'})
            if not T(BT + 'write_graph_dsl', {'graph': ref(B + ':Nada'), 'code': '(fn Nada ()\n  (Development|PrintString "ZEMRES: dibujo viejo saltado" :bPrintToScreen false))\n'})[0]: return fin(dict(o, PARAR='no se escribio Nada'))
            T(BT + 'compile_blueprint', {'blueprint': Bo})
        y = 600; hechos = []
        for f in OVR:
            y += 220
            if T(BT + 'find_nodes', {'graph': ref(g), 'title': f})[1]: hechos.append(f + ' ya estaba'); continue
            ok, ev = T(BT + 'add_event', {'blueprint': Bo, 'event_name': f, 'position': {'x': 0, 'y': y}})
            if not ok or not ev: mal.append(f + ' sin evento'); continue
            ok, c = T(BT + 'create_node', {'graph': ref(g), 'type_id': 'CallFunction|Nada', 'pos': {'x': 380, 'y': y}})
            a = pin(rp(ev), True, 'then'); b = pin(rp(c), False, 'execute') if ok and c else None
            if not a or not b or not T(BT + 'connect_pins', {'output_pin': a, 'input_pin': b})[0]: mal.append(f + ' sin unir')
            else: hechos.append(f)
        ok, c = T(BT + 'compile_blueprint', {'blueprint': Bo}); o['hechos'] = hechos; o['mal'] = {'x': mal} if mal else {}; o['compila'] = str(c)[:600] if ok else 'FALLO'
        o['guarda'] = T(AS + 'save_assets', {'asset_paths': [HIJA]})[0] if ok and not mal else 'NO guardado'
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
