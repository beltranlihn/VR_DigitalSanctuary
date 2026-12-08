# 2_bps.py (execute_tool_script): los que se crean o suenan desde un grafo: boton FINISH, paleta, y en la calibracion las senales, el indice y el titulo. Con Test_QuestCtrl abierto.
import json, time
X = 'editor_toolset.toolsets.'; BT = X + 'blueprint.BlueprintTools.'; SC = X + 'scene.SceneTools.'; AS = X + 'asset.AssetTools.'; Z = '/Game/Zemdaris/Blueprints/'
ERR = []
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return None
rp = lambda x: x['refPath'] if isinstance(x, dict) else str(x)
def g(b, n): return {'refPath': Z + b + '.' + b + ':' + n}
def info(n): return (T(BT + 'get_node_infos', {'nodes': [{'refPath': n}]}) or [None])[0]
def nodos(G): return [rp(n) for n in (T(BT + 'find_nodes', {'graph': G, 'title': ''}) or [])]
def pin(i, lado, nom): return [p for p in i[lado] if p['name'] == nom][0]
QUITA = ('SND_Zem_Senal', 'SND_Zem_Indice', 'SND_Zem_Titulo', 'ProtoSelect', 'VR_shep_scale_down_02')
def run():
    o = {}
    try:
        if str(T('EditorToolset.EditorAppToolset.IsPIERunning', {})).lower() != 'false': return {'ALTO': 'PIE corriendo'}
        T(SC + 'load_level', {'level_path': '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'}); o['nivel'] = str(T(SC + 'get_current_level', {}))
        if 'Test_QuestCtrl' not in o['nivel']: return o
        for b, gs in (('BP_ZemPaso_SC', ('PasoCal', 'PasoPortal')), ('BP_ZemFlow_SC', ('FinSpawn',))):
            for n in gs:
                for q in nodos(g(b, n)):
                    i = info(q)
                    for p in i['input_pins']:
                        if any(s in str(p['value']) for s in QUITA):
                            T(BT + 'set_pin_value', {'pin': p['pin_id'], 'value': ''}); v = [x for x in info(q)['input_pins'] if x['name'] == p['name']][0]['value']
                            o[b + '.' + n + '.' + q.split('.')[-1]] = str(p['value']).split('.')[-1] + ' -> ' + repr(v)
        G = g('BP_ZemDibujo', 'ZDibArte'); ns = [(q, info(q)) for q in nodos(G)]
        if not any('SetAppearSound' in i['type_id'] for q, i in ns):
            e = [(q, i) for q, i in ns if 'SetPiezasEscala' in i['type_id']]
            if len(e) != 1: o['paleta'] = 'ALTO: ' + str([i['type_id'] for q, i in ns]); return o
            q, i = e[0]; sig = pin(i, 'output_pins', 'then')['connected_pins']; yo = pin(i, 'input_pins', 'self')['connected_pins'][0]; ant = pin(i, 'output_pins', 'then')['pin_id']
            T(BT + 'break_pins', {'output_pin': ant, 'input_pin': sig[0]})
            for k, t in enumerate(('SetAppearSound', 'SetVanishSound')):
                n = rp(T(BT + 'create_node', {'graph': G, 'type_id': 'Class|BPDrawPaletteSC|' + t, 'pos': {'x': i['position']['x'] + 40 * k, 'y': i['position']['y'] + 260 + 160 * k}})); j = info(n)
                T(BT + 'connect_pins', {'output_pin': ant, 'input_pin': pin(j, 'input_pins', 'execute')['pin_id']}); T(BT + 'connect_pins', {'output_pin': yo, 'input_pin': pin(j, 'input_pins', 'self')['pin_id']}); ant = pin(j, 'output_pins', 'then')['pin_id']
            T(BT + 'connect_pins', {'output_pin': ant, 'input_pin': sig[0]})
        o['paleta'] = str(T(BT + 'read_graph_dsl', {'graph': G}))
        bps = ('BP_ZemPaso_SC', 'BP_ZemFlow_SC', 'BP_ZemDibujo')
        if ERR: o['SIN GUARDAR'] = 'hubo errores'
        else:
            for b in bps: o['compila ' + b] = str(T(BT + 'compile_blueprint', {'blueprint': {'refPath': Z + b + '.' + b}}))[:200]
            if not ERR: o['guarda'] = str(T(AS + 'save_assets', {'asset_paths': [Z + b for b in bps]}))
    except BaseException as e: o['fatal'] = str(e)[:300]
    o['err'] = ' || '.join(ERR[:6]); return o
