# crea el Blueprint de SPEC: variables, funciones vacias con parametros, componentes y valores. Idempotente. Test_QuestCtrl abierto.
def uno(b):
    o = {}; P = b['path']; B = R(P); Bo = ref(B)
    if not EX(P): o['crea'] = T(BT + 'create', {'folder_path': P.rsplit('/', 1)[0], 'asset_name': P.rsplit('/', 1)[1], 'asset_type': ref('/Script/Engine.Actor')})[0]
    sv = json.dumps(T(BT + 'list_variables', {'blueprint': Bo})[1]); n = 0
    for v, t, ed in b['vars']:
        if ('"' + v + '"') in sv: continue
        if t.startswith('obj:'): n += T(BT + 'add_object_variable', {'blueprint': Bo, 'name': v, 'object_class': ref(t[4:])})[0]
        elif t.endswith('[]'): n += T(BT + 'add_variable', {'blueprint': Bo, 'name': v, 'type_name': t[:-2], 'container_type': 'Array'})[0]
        else: n += T(BT + 'add_variable', {'blueprint': Bo, 'name': v, 'type_name': t})[0]
    o['vars_nuevas'] = n; T(BT + 'compile_blueprint', {'blueprint': Bo})
    for v, t, ed in b['vars']:
        if ed: T(BT + 'set_variable_instance_editable', {'blueprint': Bo, 'variable_name': v, 'instance_editable': True})
    sg = json.dumps(T(BT + 'list_graphs', {'blueprint': Bo})[1]); n = 0
    for f, ps in b['funcs']:
        if (':' + f + '"') in sg: continue
        if not T(BT + 'add_function_graph', {'blueprint': Bo, 'graph_name': f})[0]: continue
        n += 1
        for q, t in ps:
            if t == 'LinearColor': T(BT + 'add_struct_function_param', {'graph': ref(B + ':' + f), 'param_name': q, 'struct_type': ref('/Script/CoreUObject.LinearColor'), 'input_param': True})
            else: T(BT + 'add_function_param', {'graph': ref(B + ':' + f), 'param_name': q, 'param_type': t, 'input_param': True})
    o['funcs_nuevas'] = n
    cdo = rp(T(BT + 'get_default_object', {'blueprint': Bo})[1]); raiz = rp(T(AC + 'get_root_component', {'actor': ref(cdo)})[1])
    ya = {}
    for c in (T(AC + 'get_components', {'actor': ref(cdo)})[1] or []): ya[rp(c).split(':')[-1].split('.')[-1].replace('_GEN_VARIABLE', '')] = rp(c)
    for c in b['comps']:
        if c['name'] not in ya:
            ok, x = T(AC + 'add_component', {'owner': ref(cdo), 'component_type': ref(c['class']), 'name': c['name']})
            if not ok: continue
            ya[c['name']] = rp(x)
            if raiz and raiz != 'None' and raiz != rp(x): T(AC + 'set_parent_component', {'component': ref(rp(x)), 'parent': ref(raiz)})
        x = ya[c['name']]
        for k in c['props']: pon(x, {k: c['props'][k]})
        l, g, s = c['xf']
        pon(x, {'relativeLocation': '(X=%f,Y=%f,Z=%f)' % tuple(l)}); pon(x, {'relativeRotation': '(Pitch=%f,Yaw=%f,Roll=%f)' % tuple(g)}); pon(x, {'relativeScale3D': '(X=%f,Y=%f,Z=%f)' % tuple(s)})
        pon(x, {'castShadow': False}); pon(x, {'bodyInstance': {'collisionEnabled': 'NoCollision', 'collisionProfileName': 'NoCollision'}})
        o[c['name']] = lee(x, ['overrideMaterials', 'relativeLocation', 'relativeRotation', 'relativeScale3D'])
    T(BT + 'compile_blueprint', {'blueprint': Bo}); cdo = rp(T(BT + 'get_default_object', {'blueprint': Bo})[1])
    for k in b['cdo']: pon(cdo, {k: b['cdo'][k]})
    o['cdo'] = lee(cdo, list(b['cdo'].keys())); o['guarda'] = T(AS + 'save_assets', {'asset_paths': [P]})[0]
    return o
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        J = arch(SPEC); falta = []
        for b in J['bps']:
            falta += [t[4:].split('.')[0] for v, t, e in b['vars'] if t.startswith('obj:') and not EX(t[4:].split('.')[0])]
            for c in b['comps']: falta += [q['refPath'].split('.')[0] for q in c['props']['overrideMaterials'] if not EX(q['refPath'].split('.')[0])]
        if falta: return fin({'PARAR': 'faltan assets', 'falta': falta})
        return fin({b['path'].rsplit('/', 1)[1]: uno(b) for b in J['bps']})
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
