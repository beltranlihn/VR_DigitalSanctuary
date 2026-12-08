# 3_haz.py (execute_tool_script): el laser del menu y de los resultados. BP_SeqRig_SC.ResultsBeam (original) toca ProtoSelect al encender y SBubbleHoverOut al apagar.
# ZHazMudo hace los mismos pasos sin los dos sonidos; se cambia cada llamada a ResultsBeam por ella. Con Test_QuestCtrl abierto. Se puede repetir: lo ya cambiado no se toca.
import json
X = 'editor_toolset.toolsets.'; BT = X + 'blueprint.BlueprintTools.'; AS = X + 'asset.AssetTools.'; SC = X + 'scene.SceneTools.'; Z = '/Game/Zemdaris/Blueprints/'
ERR = []
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return None
rp = lambda x: x['refPath'] if isinstance(x, dict) else str(x)
info = lambda n: T(BT + 'get_node_infos', {'nodes': [{'refPath': n}]})[0]
pin = lambda i, k, n: [p for p in i[k] if p['name'] == n][0]
con = lambda a, b: T(BT + 'connect_pins', {'output_pin': a, 'input_pin': b})
# en un set de variable de otra clase el valor va primero y el objeto despues
DSL = '''(fn ZHazMudo (R bOn)
  (Class|BPSeqRigSC|SetResultsMode bOn R)
  (Actor|Tick|SetActorTickEnabled R true)
  (if bOn
    (Class|BPSeqRigSC|RigUnhide R)
    (Class|BPSeqRigSC|RigWake R)
    (Class|BPSeqRigSC|SetRigActive R true)
    (else
      (Class|BPSeqRigSC|Retire R)
      (Class|BPSeqRigSC|ShowHands R))))
'''
def run():
    o = {}
    try:
        if str(T('EditorToolset.EditorAppToolset.IsPIERunning', {})).lower() != 'false': return {'ALTO': 'PIE corriendo'}
        if 'Test_QuestCtrl' not in str(T(SC + 'get_current_level', {})): return {'ALTO': 'abrir Test_QuestCtrl'}
        for a, fs in (('BP_ZemMenu_SC', ('MenuTick',)), ('BP_ZemFlow_SC', ('EndTick', 'FinShow'))):
            B = Z + a + '.' + a; g = {'refPath': B + ':ZHazMudo'}
            if 'ZHazMudo' not in str(T(BT + 'list_graphs', {'blueprint': {'refPath': B}})):
                T(BT + 'add_function_graph', {'blueprint': {'refPath': B}, 'graph_name': 'ZHazMudo'})
                T(BT + 'add_object_function_param', {'graph': g, 'param_name': 'R', 'object_class': {'refPath': '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C'}, 'input_param': True})
                T(BT + 'add_function_param', {'graph': g, 'param_name': 'bOn', 'param_type': 'bool', 'input_param': True})
            if len(T(BT + 'find_nodes', {'graph': g, 'title': ''}) or []) <= 1: T(BT + 'write_graph_dsl', {'graph': g, 'code': DSL})
            T(BT + 'compile_blueprint', {'blueprint': {'refPath': B}})
            if ERR: break
            for f in fs:
                G = {'refPath': B + ':' + f}
                for v in [rp(n) for n in (T(BT + 'find_nodes', {'graph': G, 'title': 'ResultsBeam'}) or [])]:
                    i = info(v); pre = pin(i, 'input_pins', 'execute')['connected_pins']; sig = pin(i, 'output_pins', 'then')['connected_pins']
                    rig = pin(i, 'input_pins', 'self')['connected_pins'][0]; on = pin(i, 'input_pins', 'bOn')['value']
                    n = rp(T(BT + 'create_node', {'graph': G, 'type_id': 'CallFunction|ZHazMudo', 'pos': i['position']}))
                    if ERR: break
                    T(BT + 'delete_node', {'node': {'refPath': v}}); j = info(n)
                    con(rig, pin(j, 'input_pins', 'R')['pin_id']); T(BT + 'set_pin_value', {'pin': pin(j, 'input_pins', 'bOn')['pin_id'], 'value': on})
                    for p in pre: con(p, pin(j, 'input_pins', 'execute')['pin_id'])
                    for s in sig: con(pin(j, 'output_pins', 'then')['pin_id'], s)
                    o[f + ' ' + n.split('.')[-1]] = on
            T(BT + 'compile_blueprint', {'blueprint': {'refPath': B}})
            if not ERR: o['guarda ' + a] = str(T(AS + 'save_assets', {'asset_paths': [Z + a]}))
    except BaseException as e: o['fatal'] = str(e)[:300]
    o['err'] = ' || '.join(ERR[:6]); return o
