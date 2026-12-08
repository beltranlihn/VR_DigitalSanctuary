# 4_enganche.py: conecta BP_ZemInstr_SC al director por ShowPanel / HidePanel. Se manda a execute_tool_script con FASE cambiada. Sin PIE.
# Va DESPUES de 3_bp.py y de que Breath, Heart y Draw hayan aplicado sus funciones. Los codigos salen de enganche.json.
# Con Test_QuestCtrl abierto:
#  'leer'     no escribe: dice si las tres funciones a cambiar estan como se espera y deja una copia en out/antes_*.txt. Si 'listo' no es true, no seguir.
#  'aplicar'  variable PanelN, dos funciones nuevas y las tres cambiadas (ShowPanel, HidePanel, SayPage); compila y relee. NO guarda. Repetible.
#  'guardar'  guarda el director.   'volver'  repone las tres funciones como estaban (la tarjeta de hoy) y compila. NO guarda.
# Con L_Zem_Breath, L_Zem_Heart o L_Zem_Draw abierto (uno por vez):
#  'colocar'  pone BP_ZemInstr a 150 cm del PlayerStart, a la altura de los ojos. NO guarda. Al abrir, el panel se acomoda solo a la cabeza.
#  'quitar'   lo saca: el nivel vuelve a la tarjeta sin tocar el director. NO guarda.
#  'guardar_nivel'  guarda el nivel abierto. Solo el duenio del nivel, o con su permiso, y despues del PIE.
import json, math
FASE = 'leer'
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Zemdaris/instr/'
X = 'editor_toolset.toolsets.'; BT = X + 'blueprint.BlueprintTools.'; AS = X + 'asset.AssetTools.'; SC = X + 'scene.SceneTools.'; AC = X + 'actor.ActorTools.'; OT = X + 'object.ObjectTools.'
BP = '/Game/Zemdaris/Blueprints/BP_ZemFlow_SC'; FL = BP + '.BP_ZemFlow_SC'; B = {'refPath': FL}; DEMO = '/Game/SoulCharger/Demo/Blueprints/BP_DemoFlow_SC.BP_DemoFlow_SC'
PN = '/Game/Zemdaris/Blueprints/BP_ZemInstr_SC'; NIV = ['/Game/Zemdaris/Maps/L_Zem_' + n for n in ('Breath', 'Heart', 'Draw')]
MARCA = {'ShowPanel': 'PanelAbre', 'HidePanel': 'IsValid', 'SayPage': 'PanelFrase'}
LOG = []
def T(n, p):
    try: return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def plano(d): return dict((str(k), v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1800]) for k, v in d.items())
def dsl(bp, f):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + f}}); return str(d) if ok else ''
def norm(s):
    for a in ('Menu', 'Flow', 'Voice', 'HudKit', 'Results', 'Exit'): s = s.replace('BPDemo' + a + 'SC', 'BPZem' + a + 'SC')
    return s
def compila(): n0 = len(LOG); ok, c = T(BT + 'compile_blueprint', {'blueprint': B}); return [ok and len(LOG) == n0, str(c)[:800]]
def escribe(f, code):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': FL + ':' + f}, 'title': ''})
    for n in (ns or []):
        if 'FunctionEntry' not in rp(n): T(BT + 'delete_node', {'node': {'refPath': rp(n)}})
    return T(BT + 'write_graph_dsl', {'graph': {'refPath': FL + ':' + f}, 'code': code})[0]
def prop(r, k):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': [k]})
    d = json.loads(v) if isinstance(v, str) else v
    return d[list(d.keys())[0]] if d else None
def actores(): return [rp(a) for a in (T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or []) if 'PersistentLevel.' in rp(a)]
def de_clase(A, c): return [a for a in A if a.split('PersistentLevel.')[-1].startswith(c + '_C')]
def run(): return plano(_run())
def _run():
  o = {'fase': FASE}
  try:
    ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if pie is not False and str(pie).lower() != 'false': return {'PARAR': 'PIE corriendo'}
    lv = rp(T(SC + 'get_current_level', {})[1]); o['nivel'] = lv
    if FASE in ('leer', 'aplicar', 'guardar', 'volver'):
        if 'Test_QuestCtrl' not in lv: o['PARAR'] = 'abrir Test_QuestCtrl (guardar antes lo que haya)'; return o
        J = json.loads(T(AS + 'read_file', {'file_path': D + 'enganche.json'})[1]); sg = json.dumps(T(BT + 'list_graphs', {'blueprint': B})[1])
        o['falta'] = [f for f in MARCA if (':' + f + '"') not in sg] + ([] if T(AS + 'exists', {'path': PN})[1] else [PN])
        if o['falta']: o['PARAR'] = 'falta algo: 3_bp.py, o las funciones comunes de Breath'; return o
        if FASE != 'guardar':
            e = {}; antes = {f: dsl(FL, f) for f in MARCA}
            for f in MARCA:
                s = antes[f]
                if MARCA[f] in s: e[f] = 'ya tiene el panel'
                elif f == 'SayPage': e[f] = 'como se espera' if norm(s) == norm(dsl(DEMO, f)) else 'CAMBIO: no es la de la demo'
                else: e[f] = 'como se espera' if ('Appear' if f == 'ShowPanel' else 'Vanish') in s else 'CAMBIO'
                if FASE == 'leer' and MARCA[f] not in s: T(AS + 'write_file', {'file_path': D + 'out/antes_' + f + '.txt', 'content': s})
            o['estado'] = e; o['listo'] = not any('CAMBIO' in e[f] for f in e)
            if not o['listo']: o['PARAR'] = 'alguien cambio una funcion: sumar su cambio en generar_enganche.py'
            if FASE == 'leer' or not o['listo']: return o
        if FASE == 'aplicar':
            if ('"' + J['var'] + '"') not in json.dumps(T(BT + 'list_variables', {'blueprint': B})[1]): o['var'] = T(BT + 'add_object_variable', {'blueprint': B, 'name': J['var'], 'object_class': {'refPath': J['clase']}})[0]
            for f in J['nuevas']:
                if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
            T(BT + 'compile_blueprint', {'blueprint': B}); w = {}
            for f in J['orden']:
                w[f] = escribe(f, J['nuevo'][f])
                if not w[f]: o['PARAR'] = 'fallo ' + f + ': NO guardar; correr volver'; break
            o['escrito'] = w; o['compila'] = compila(); s = {f: dsl(FL, f) for f in J['orden']}
            T(AS + 'write_file', {'file_path': D + 'out/despues_enganche.txt', 'content': '\n\n'.join([s[f] for f in J['orden']])})
            a = s['PanelAbre']
            o['control'] = {'PanelAbre': a[:500], 'respaldo (1,1)': [a.count('Appear'), s['HidePanel'].count('Vanish')], 'llamadas por nombre (1,1,1)': [a.count('ZInsAbre'), s['PanelFrase'].count('ZInsFrase'), s['HidePanel'].count('ZInsDoCerrar')], 'voz en SayPage (1)': s['SayPage'].count('|Say '),
                            'marcas (3 true)': [MARCA[f] in s[f] for f in MARCA], 'pagina 1': 'SetPage 1' in s['ShowPanel']}
        if FASE == 'volver':
            o['escrito'] = {f: escribe(f, J['base'][f]) for f in J['base']}; o['compila'] = compila()
        if FASE == 'guardar':
            o['compila'] = compila()
            if o['compila'][0]: o['guardado'] = T(AS + 'save_assets', {'asset_paths': [BP]})[0]; o['sucio'] = T(AS + 'is_dirty', {'asset_path': BP})[1]
    else:
        L = [n for n in NIV if n in lv]
        if len(L) != 1: o['PARAR'] = 'abrir uno de los tres niveles de Zemdaris'; return o
        A = actores(); z = de_clase(A, 'BP_ZemInstr_SC'); o['antes'] = len(A)
        if FASE == 'quitar':
            for a in z: T(SC + 'remove_from_scene', {'actor': {'refPath': a}})
        if FASE == 'colocar':
            ps = de_clase(A, 'PlayerStart') or [a for a in A if a.split('PersistentLevel.')[-1].startswith('PlayerStart')]; fl = de_clase(A, 'BP_ZemFlow_SC') or de_clase(A, 'BP_DemoFlow_SC')
            if len(ps) != 1 or len(fl) != 1 or len(z) > 1: o['PARAR'] = 'PlayerStart, director o panel repetido'; o['ps'] = ps; o['fl'] = fl; o['z'] = z; return o
            t = T(AC + 'get_actor_transform', {'actor': {'refPath': ps[0]}})[1]; p = t['location']; y = float(t['rotation']['yaw']); eye = float(prop(fl[0], 'EyeRef')); r = math.radians(y)
            xf = {'location': {'x': p['x'] + 150.0 * math.cos(r), 'y': p['y'] + 150.0 * math.sin(r), 'z': p['z'] + eye - 2.0}, 'rotation': {'pitch': 0, 'yaw': y + 90.0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
            if not z:
                ok, s = T(SC + 'add_to_scene_from_asset', {'asset_path': PN, 'name': 'BP_ZemInstr_SC_C_0', 'xform': xf})
                if not ok: o['PARAR'] = 'no se coloco'; o['log'] = LOG[:5]; return o
                z = [rp(s[0] if isinstance(s, list) else s)]; T(AC + 'set_label', {'actor': {'refPath': z[0]}, 'label': 'Instr_Panel'})
            T(AC + 'set_actor_transform', {'actor': {'refPath': z[0]}, 'xform': xf, 'worldspace': True})
            for k, v in (('Auto', -1), ('bUbicar', True)): T(OT + 'set_properties', {'instance': {'refPath': z[0]}, 'values': json.dumps({k: v})})
            o['panel'] = z[0].split('.')[-1]; o['pose'] = T(AC + 'get_actor_transform', {'actor': {'refPath': z[0]}})[1]; o['perillas (-1, true, 150, -2)'] = [prop(z[0], k) for k in ('Auto', 'bUbicar', 'Dist', 'Alto')]; o['director'] = [fl[0].split('.')[-1], 'Exp', prop(fl[0], 'Exp'), 'EyeRef', eye]
        if FASE == 'guardar_nivel':
            if len(z) == 1 and prop(z[0], 'Auto') != -1: o['PARAR'] = 'Auto tiene que quedar en -1'; return o
            o['guardado'] = T(AS + 'save_assets', {'asset_paths': L})[0]; o['sucio'] = T(AS + 'is_dirty', {'asset_path': L[0]})[1]
        B2 = actores(); o['despues'] = len(B2); o['paneles'] = len(de_clase(B2, 'BP_ZemInstr_SC'))
    o['log'] = LOG[:8]; return o
  except BaseException as ex:
    o['fatal'] = str(ex)[:300]; o['log'] = LOG[:8]; return o
