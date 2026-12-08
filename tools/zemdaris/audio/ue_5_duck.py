import json
# ue_5_duck.py (execute_tool_script, sin PIE) - SOLO BP_ZemMezcla_SC: musica y anillos bajan mientras habla Alma. No toca voces, niveles ni el grabador. Repetible.
B = 'Saved/ClaudeScripts/Zemdaris/audio/'
X = 'editor_toolset.toolsets.'; AS = X + 'asset.AssetTools.'; OT = X + 'object.ObjectTools.'; BT = X + 'blueprint.BlueprintTools.'
DIR = '/Game/Zemdaris/Blueprints'; LOG = []
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def lee(r, k):
    v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': [k]}); d = json.loads(v) if isinstance(v, str) else (v or {})
    return list(d.values())[0] if d else None
def pon(r, k, v): T(OT + 'set_properties', {'instance': {'refPath': r}, 'values': json.dumps({k: v})})
def escribe(bp, g, code):
    G = {'refPath': bp + ':' + g}
    for n in (T(BT + 'find_nodes', {'graph': G, 'title': ''}) or []):
        if 'FunctionEntry' not in rp(n): T(BT + 'delete_node', {'node': {'refPath': rp(n)}})
    k = len(LOG); T(BT + 'write_graph_dsl', {'graph': G, 'code': code}); return 'ok' if len(LOG) == k else LOG[k]
def faltan_ids(g, ids):
    m = []
    for i in ids:
        s = json.dumps(T(BT + 'find_node_types', {'graph': {'refPath': g}, 'type_id_filter': i, 'context_pins': []}))
        if ('"' + i + '"') not in s: m.append([i, s[:300]])
    return m
def compila(bp):
    k = len(LOG); r = T(BT + 'compile_blueprint', {'blueprint': {'refPath': bp}}); return str(r)[:300] if len(LOG) == k else LOG[k:]
def run():
    out = {}
    if str(T('EditorToolset.EditorAppToolset.IsPIERunning', {})).lower() != 'false': return {'ALTO': 'PIE corriendo'}
    J = json.loads(open(B + 'mezcla_ue.json', 'r', encoding='utf-8').read()); guarda = []
    for d in [x for x in J['bps'] if x['n'] == 'BP_ZemMezcla_SC']:
        n = d['n']; bp = DIR + '/' + n + '.' + n; R = {'refPath': bp}
        if not T(AS + 'exists', {'path': DIR + '/' + n}): T(BT + 'create', {'folder_path': DIR, 'asset_name': n, 'asset_type': {'refPath': '/Script/Engine.Actor'}})
        hay = json.dumps(T(BT + 'list_variables', {'blueprint': R}))
        for v, t in d['vars']:
            if ('"' + v + '"') in hay: continue
            if t.startswith('/'): T(BT + 'add_object_variable', {'blueprint': R, 'name': v, 'object_class': {'refPath': t}})
            else: T(BT + 'add_variable', {'blueprint': R, 'name': v, 'type_name': t})
        for v in d['edit']: T(BT + 'set_variable_instance_editable', {'blueprint': R, 'variable_name': v, 'instance_editable': True})
        gr = json.dumps(T(BT + 'list_graphs', {'blueprint': R}))
        for f in d['orden']:
            if (':' + f + '"') not in gr: T(BT + 'add_function_graph', {'blueprint': R, 'graph_name': f})
        compila(bp); f = faltan_ids(bp + ':EventGraph', d['ids'])
        if f: out[n] = {'ALTO': 'ids de nodo distintos, no se escribio', 'ids': f}; continue
        w = [[g, escribe(bp, g, d['dsl'][g])] for g in d['orden'] + ['EventGraph']]; c = compila(bp); C = DIR + '/' + n + '.Default__' + n + '_C'
        for k, v in d['cdo'].items(): pon(C, k, v)
        out[n] = {'dsl': w, 'compila': c, 'cdo': json.dumps({k: lee(C, k) for k in d['cdo']})}
        if all(x[1] == 'ok' for x in w) and not isinstance(c, list): guarda.append(DIR + '/' + n)
    out['guardado'] = T(AS + 'save_assets', {'asset_paths': guarda}) if guarda else None; out['log'] = LOG[:8]
    return out
