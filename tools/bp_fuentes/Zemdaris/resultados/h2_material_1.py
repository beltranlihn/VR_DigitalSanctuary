import json
# apply_v7_mat.py - MAT V7 (V7-102 / V7-103). Arma en el editor lo que dice un plan de plan_v7_mat.py (out/mat/plan_<pkg>.json).
# Copia de apply_sc_materials.py (skill unreal-vr) con lo que hace falta aca: varios Custom por material (PS + WPO),
# nodos auxiliares por Desc (Transform, ScreenPosition, CollectionParameter, Time con periodo, Constant3Vector), enlaces
# entre nodos, salidas a Emissive / Opacity / WPO, texturas con SamplerType y mallas esqueletales.
# Se pega ENTERO como `script` de execute_tool_script. La tool llama a run() (NO poner `result = run()`, gotcha 493).
# Idempotente (reconoce parametros por nombre, nodos por Desc y Custom por Description). Nunca levanta (BaseException).
# PKG  = familia | sensor | mando | paleta | contenedor | hall2
# MODE = 'check'     -> solo lee: existen texturas, mallas, padres y MPC; slots reales de cada malla (no escribe nada)
#        'mpc'       -> crea/actualiza los MPC del plan
#        'masters'   -> crea/arma los materiales maestros (sin recompile: el recompile va aparte, leyendo el LOG)
#        'instances' -> crea las MI y les pone sus valores
#        'assign'    -> asigna slot -> material en cada malla (StaticMeshTools / SkeletalMeshTools)
PKG = 'ventana'
MODE = 'masters'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
MIT = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SMT = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
SKT = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
PLANDIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Zemdaris/resultados/plan_'
# PKG y MODE pueden ser listas: se corre cada paquete con cada modo, en orden
LOG = []
def T(name, payload):
    try:
        v = execute_tool(name, json.dumps(payload))['returnValue']
        try:
            v = json.loads(json.dumps(v))
        except BaseException:
            pass
        return True, v
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def G(ref, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': props})
    if not ok or v is None:
        return None
    try:
        return json.loads(v) if isinstance(v, str) else v
    except BaseException:
        return None
def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]
def C(frm, fout, to, tin):
    if not frm or not to:
        return False
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': fout, 'to_expression': {'refPath': to}, 'to_input_name': tin})[0]
def R(path):
    return path + '.' + path.rsplit('/', 1)[1]
def EX(path):
    ok, v = T(AS + 'exists', {'path': path})
    return bool(ok and v)
def run():
    pk = PKG if isinstance(PKG, list) else [PKG]
    md = MODE if isinstance(MODE, list) else [MODE]
    if len(pk) == 1 and len(md) == 1:
        return run_one(pk[0], md[0])
    res = {}
    for a in pk:
        for b in md:
            res[a + '/' + b] = run_one(a, b)
            del LOG[:]
    return res
def run_one(PKG, MODE):
  try:
    PLAN = PLANDIR + PKG + '.json'
    ok, txt = T(AS + 'read_file', {'file_path': PLAN})
    if not ok:
        return {'err': 'no pude leer el plan ' + PLAN, 'log': LOG}
    plan = json.loads(txt)
    out = {'pkg': PKG, 'mode': MODE}
    if MODE == 'check':
        out['check'] = check(plan)
    elif MODE == 'mpc':
        out['mpc'] = [mpc(M) for M in plan.get('mpcs', [])]
    elif MODE == 'masters':
        for M in plan['materials']:
            out[M['material'].rsplit('/', 1)[1]] = master(M)
    elif MODE == 'instances':
        out['instancias'] = instances(plan)
    elif MODE == 'assign':
        out['slots'] = assign(plan)
    out['log'] = list(LOG[:40])
    return out
  except BaseException as e:
    return {'err': 'run :: ' + str(e)[:300], 'log': list(LOG)}
def check(plan):
    need = set()
    for M in plan['materials']:
        for t in M.get('textures', []):
            need.add(t['default'])
        for n in M.get('nodes', []):
            if n['cls'].endswith('CollectionParameter'):
                need.add(n['props']['Collection']['refPath'].split('.')[0])
    for I in plan['instances']:
        need.add(I['parent'])
        for v in I['textures'].values():
            need.add(v)
    falta = sorted(p for p in need if not EX(p) and not any(p == M['material'] for M in plan['materials']))
    mallas = {}
    for mesh in plan['assign']:
        if not EX(mesh):
            mallas[mesh.rsplit('/', 1)[1]] = 'NO EXISTE'
            continue
        tool = SKT if mesh.rsplit('/', 1)[1].startswith('SK_') else SMT
        ok, v = T(tool + 'get_material_slots', {'mesh': {'refPath': R(mesh)}})
        mallas[mesh.rsplit('/', 1)[1]] = v
    return {'faltan': falta, 'slots_reales': mallas, 'materiales_que_ya_existen': [M['material'] for M in plan['materials'] if EX(M['material'])]}
def mpc(M):
    p = M['path']
    folder, name = p.rsplit('/', 1)
    out = {'mpc': name}
    if not EX(p):
        ok, r = T(MT + 'create_parameter_collection', {'folder_path': folder, 'asset_name': name})
        out['creado'] = ok
    vec = [{'parameterName': v['name'], 'defaultValue': {'r': v['default'][0], 'g': v['default'][1], 'b': v['default'][2], 'a': v['default'][3]}} for v in M.get('vectors', [])]
    sca = [{'parameterName': v['name'], 'defaultValue': v['default']} for v in M.get('scalars', [])]
    vals = {}
    if vec:
        vals['vectorParameters'] = vec
    if sca:
        vals['scalarParameters'] = sca
    out['set'] = S(R(p), vals) if vals else True
    out['leido'] = G(R(p), ['vectorParameters', 'scalarParameters'])
    return out
def master(M):
    out = {}
    MATP = M['material']
    folder, NAME = MATP.rsplit('/', 1)
    MATR = R(MATP)
    MAT = {'refPath': MATR}
    if not EX(MATP):
        ok, r = T(MT + 'create_material', {'folder_path': folder, 'asset_name': NAME})
        out['creado'] = ok
        if not ok:
            return out
    S(MATR, M['flags'])
    ok, exprs = T(MT + 'get_expressions', {'material_or_function': MAT})
    byParam, byDesc, cust = {}, {}, {}
    for e in (exprs or []):
        r = e['refPath']
        cls = r.split(':')[-1]
        if 'Parameter' in cls and 'Collection' not in cls:
            v = G(r, ['ParameterName'])
            if v:
                byParam[v['ParameterName']] = r
        elif cls.split('_')[0] == 'MaterialExpressionCustom':          # no CustomPrimitiveData
            v = G(r, ['Description'])
            if v:
                cust[v['Description']] = r
        else:
            v = G(r, ['Desc'])
            if v and v.get('Desc'):
                byDesc[v['Desc']] = r
    n = 0
    for i, p in enumerate(M['params']):
        if p['kind'] == 'vector':
            d = p['default']
            vals = {'Group': p['group'], 'DefaultValue': {'r': d[0], 'g': d[1], 'b': d[2], 'a': d[3]}}
            cls = 'MaterialExpressionVectorParameter'
        elif p['kind'] == 'texobj':     # Texture Object Parameter (entra a un Custom como Texture2D; p. ej. un RT leido con .Load)
            vals = {'Group': p['group'], 'Texture': {'refPath': R(p['default'])}, 'SamplerType': p.get('sampler', 'SAMPLERTYPE_LinearColor')}
            cls = 'MaterialExpressionTextureObjectParameter'
        else:
            vals = {'Group': p['group'], 'DefaultValue': p['default']}
            vals.update(p.get('props', {}))
            cls = 'MaterialExpressionScalarParameter'
        if p['name'] in byParam:
            S(byParam[p['name']], vals)
            continue
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': -1600 + (i // 14) * 300, 'y': -800 + (i % 14) * 120})
        if not ok:
            continue
        vals['ParameterName'] = p['name']
        S(r['refPath'], vals)
        byParam[p['name']] = r['refPath']
        n += 1
    out['params_nuevos'] = n
    def helper(desc, cls, props, xx, yy):
        if desc in byDesc:
            if props:
                S(byDesc[desc], props)
            return byDesc[desc]
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': xx, 'y': yy})
        if not ok:
            return None
        pr = dict(props)
        pr['Desc'] = desc
        S(r['refPath'], pr)
        byDesc[desc] = r['refPath']
        return r['refPath']
    for k, h in enumerate(M.get('nodes', [])):
        helper(h['desc'], h['cls'], h['props'], -1300, -1500 + 90 * k)
    tex = {}
    for k, t in enumerate(M.get('textures', [])):
        uvh = byDesc.get('UV%d' % t['uv']) or helper('UV%d' % t['uv'], 'MaterialExpressionTextureCoordinate', {'CoordinateIndex': t['uv']}, -1300, -1700)
        vals = {'Group': t['group'], 'Texture': {'refPath': R(t['default'])}, 'SamplerType': t['sampler']}
        if t['name'] in byParam:
            S(byParam[t['name']], vals)
            tex[t['name']] = byParam[t['name']]
        else:
            ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionTextureSampleParameter2D'}, 'x': -1000, 'y': -1900 - 260 * k})
            if not ok:
                continue
            vals['ParameterName'] = t['name']
            S(r['refPath'], vals)
            tex[t['name']] = r['refPath']
            byParam[t['name']] = r['refPath']
        C(uvh, '', tex[t['name']], 'UVs')
    def src(s):
        k = s['kind']
        if k == 'param':
            return byParam.get(s['param']), s.get('pin', '')
        if k == 'tex':
            return tex.get(s['param']), s['pin']
        if k == 'node':
            return byDesc.get(s['desc']), s.get('pin', '')
        if k == 'custom':
            return cust.get(s['desc']), s.get('pin', '')
        return None, ''
    res = {}
    for j, c in enumerate(M['customs']):
        d = c['desc']
        if d not in cust:
            ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionCustom'}, 'x': -300, 'y': -200 - 500 * j})
            if not ok:
                res[d] = 'no se pudo crear'
                continue
            cust[d] = r['refPath']
        ref = cust[d]
        S(ref, {'Description': d, 'OutputType': c['outputType'], 'Code': c['code']})
        S(ref, {'AdditionalOutputs': []})
        if c.get('additionalOutputs'):
            S(ref, {'AdditionalOutputs': c['additionalOutputs']})
        S(ref, {'Inputs': []})
        S(ref, {'Inputs': [{'inputName': e['name']} for e in c['inputs']]})
        okc, fallos = 0, []
        for e in c['inputs']:
            frm, fo = src(e['src'])
            if frm and C(frm, fo, ref, e['name']):
                okc += 1
            else:
                fallos.append(e['name'])
        res[d] = {'entradas': len(c['inputs']), 'conectadas': okc, 'fallos': fallos}
    out['customs'] = res
    lk = []
    for L in M.get('links', []):
        frm, fo = src(L['from'])
        lk.append(C(frm, fo, byDesc.get(L['to']), L['pin']))
    out['enlaces'] = '%d de %d' % (sum(1 for x in lk if x), len(lk))
    so = []
    for o in M['outputs']:
        frm, fo = src(o['from'])
        so.append(bool(frm) and T(MT + 'connect_to_output', {'expression': {'refPath': frm}, 'output_name': fo, 'material_property': o['prop']})[0])
    out['salidas'] = '%d de %d' % (sum(1 for x in so if x), len(so))
    want = set(p['name'] for p in M['params']) | set(t['name'] for t in M.get('textures', []))
    out['params_sobrantes'] = sorted(x for x in byParam if x not in want)
    out['flags'] = G(MATR, list(M['flags'].keys()))
    return out
def instances(plan):
    res = {}
    for I in plan['instances']:
        p = I['path']
        folder, name = p.rsplit('/', 1)
        if not EX(p):
            ok, r = T(MIT + 'create', {'folder_path': folder, 'asset_name': name, 'parent': {'refPath': R(I['parent'])}})
            if not ok:
                res[name] = 'fallo'
                continue
        ref = {'refPath': R(p)}
        n, tot = 0, 0
        for k, v in I['scalars'].items():
            tot += 1
            n += T(MIT + 'set_scalar_parameter', {'instance': ref, 'name': k, 'value': v})[0]
        for k, v in I['vectors'].items():
            tot += 1
            n += T(MIT + 'set_vector_parameter', {'instance': ref, 'name': k, 'value': {'r': v[0], 'g': v[1], 'b': v[2], 'a': v[3]}})[0]
        for k, v in I['textures'].items():
            tot += 1
            n += T(MIT + 'set_texture_parameter', {'instance': ref, 'name': k, 'value': {'refPath': R(v)}})[0]
        res[name] = '%d de %d' % (n, tot)
    return res
def assign(plan):
    res = {}
    for mesh, slots in plan['assign'].items():
        if not EX(mesh):
            res[mesh.rsplit('/', 1)[1]] = 'NO EXISTE'
            continue
        tool = SKT if mesh.rsplit('/', 1)[1].startswith('SK_') else SMT
        n = 0
        for slot, mat in slots.items():
            n += T(tool + 'set_material', {'mesh': {'refPath': R(mesh)}, 'slot_name': slot, 'material': {'refPath': R(mat)}})[0]
        res[mesh.rsplit('/', 1)[1]] = '%d de %d' % (n, len(slots))
    return res
