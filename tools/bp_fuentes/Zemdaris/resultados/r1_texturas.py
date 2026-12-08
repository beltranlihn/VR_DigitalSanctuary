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
CUALES = ['T_ZemResultadosAtlas', 'T_ZemTerminar_Text']
# importa las texturas de CUALES (grises, lineales). Con T_ZemTerminar_Text crea ademas la etiqueta TERMINAR del boton. Cualquier nivel, sin PIE.
def run():
    try:
        m = no_listo(False)
        if m: return fin({'PARAR': m})
        J = arch('texturas.json'); o = {}; g = []
        for p, f in J['tx']:
            n = p.split('/')[-1]
            if n not in CUALES: continue
            if not EX(p): o['importa ' + n] = T(TXT + 'import_file', {'folder_path': p.rsplit('/', 1)[0], 'asset_name': n, 'source_file': f})[0]
            g.append(p); pon(R(p), {'neverStream': True})      # entera en memoria desde que carga el nivel
            if 'Terminar' not in n: pon(R(p), {'compressionSettings': 'TC_Grayscale'}); pon(R(p), {'sRGB': False})
            else: etiqueta(J, p, o); g.append(J['mi_es'])
            o[n] = lee(R(p), ['compressionSettings', 'sRGB'])
        o['guarda'] = T(AS + 'save_assets', {'asset_paths': g})[0]
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}

# la etiqueta en espanol = copia de la de FINISH con la textura nueva (mismo formato que T_Finish_Text)
def etiqueta(J, t, o):
    ft = lee('/Game/SoulCharger/Demo/Textures/T_Finish_Text.T_Finish_Text', ['compressionSettings', 'sRGB'])
    for k in (ft or {}): pon(R(t), {k: ft[k]})
    if not EX(J['mi_es']): T(AS + 'duplicate', {'path': J['mi_en'], 'new_path': J['mi_es']})
    v = lee(R(J['mi_es']), ['textureParameterValues']) or {}; n = None
    for e in (v.get('textureParameterValues') or v.get('TextureParameterValues') or []):
        if 'Finish' in json.dumps(e) or 'Terminar' in json.dumps(e): q = e.get('parameterInfo', e.get('ParameterInfo', {})); n = q.get('name', q.get('Name'))
    o['etiqueta'] = [n, T(MIT + 'set_texture_parameter', {'instance': ref(R(J['mi_es'])), 'name': n, 'value': ref(R(t))})[0]] if n else 'NO encontre el parametro: ' + json.dumps(v)[:400]
