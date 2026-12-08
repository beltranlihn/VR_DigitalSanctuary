# 3_bp.py: arma BP_ZemInstr_SC desde bp_instr.json. Repetible: sigue donde quedo. Sin PIE. Se manda a execute_tool_script con FASE cambiada.
# 'esqueleto': BP, variables, componente Panel, evento Cerrado, funciones vacias con sus parametros, valores.  'escribir': el DSL de cada
# funcion vacia (corta a los 40 s: volver a correr).  'nodos' (entre esqueleto y escribir): no escribe, pregunta al catalogo por cada nodo que
# usa el DSL y dice los que faltan; si sale 'corte', repetir con DESDE en ese numero. Si 'faltan' no queda vacio, no escribir.  'cablear': BeginPlay -> Arranca, Tick -> Tick; compila y guarda si sale limpio.
import json, time, re
FASE = 'esqueleto'
DESDE = 0
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Zemdaris/instr/'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'; AS = 'editor_toolset.toolsets.asset.AssetTools.'; AC = 'editor_toolset.toolsets.actor.ActorTools.'; OT = 'editor_toolset.toolsets.object.ObjectTools.'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def plano(d):
    return dict((str(k), v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1800]) for k, v in d.items())
def run(): return plano(_run())
def _run():
  t0 = time.time(); out = {'fase': FASE}
  try:
    ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if pie is not False and str(pie).lower() != 'false': return {'err': 'PIE corriendo'}
    ok, s = T(AS + 'read_file', {'file_path': D + 'bp_instr.json'}); J = json.loads(s)
    N = J['nombre']; PK = J['carpeta'] + '/' + N; HBP = PK + '.' + N; B = {'refPath': HBP}
    if FASE == 'esqueleto':
        ok, ex = T(AS + 'exists', {'path': PK})
        if not ex: out['create'] = T(BT + 'create', {'folder_path': J['carpeta'], 'asset_name': N, 'asset_type': {'refPath': '/Script/Engine.Actor'}})[0]
        ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
        for n, t in J['vars']:
            if ('"' + n + '"') not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
        for n, c, k in J['objs']:
            if ('"' + n + '"') not in sv:
                p = {'blueprint': B, 'name': n, 'object_class': {'refPath': c}}
                if k: p['container_type'] = k
                T(BT + 'add_object_variable', p)
        ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
        if not any(rp(c).split('.')[-1].startswith('Panel') for c in (cs or [])):
            T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.SkeletalMeshComponent'}, 'name': 'Panel'})
        ok, ed = T(BT + 'list_event_dispatchers', {'blueprint': B})
        if J['evento'] not in json.dumps(ed): T(BT + 'add_event_dispatcher', {'blueprint': B, 'name': J['evento']})
        ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
        for n, code, ps in J['funcs']:
            if (':' + n + '"') not in sg:
                T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': n})
                for p, t in ps: T(BT + 'add_function_param', {'graph': {'refPath': HBP + ':' + n}, 'param_name': p, 'param_type': t, 'input_param': True})
        for v in J['editables']: T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': v, 'instance_editable': True})
        T(BT + 'compile_blueprint', {'blueprint': B})
        ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); C = rp(cdo)
        for v in J['cdo']: T(OT + 'set_properties', {'instance': {'refPath': C}, 'values': json.dumps(v)})
        for v in J['panel']: T(OT + 'set_properties', {'instance': {'refPath': C + '.Panel'}, 'values': json.dumps(v)})
        n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile'] = len(LOG) == n0
        out['cdo'] = T(OT + 'get_properties', {'instance': {'refPath': C}, 'properties': ['Dist', 'Alto', 'Auto', 'bUbicar', 'AnimArmar', 'AnimDesarmar', 'Pieles']})[1]
        out['panel'] = T(OT + 'get_properties', {'instance': {'refPath': C + '.Panel'}, 'properties': ['skinnedAsset', 'overrideMaterials', 'CastShadow', 'TranslucencySortPriority']})[1]
        out['graphs'] = T(BT + 'list_graphs', {'blueprint': B})[1]
    elif FASE == 'nodos':
        ids = set()
        for n, code, ps in J['funcs']:
            for m in re.findall(r'\(([A-Za-z0-9]+\|[^\s"]+)', re.sub(r'"[^"]*"', '""', code)):
                while m.count(')') > m.count('('): m = m[:-1]
                ids.add(m)
        ids = sorted(ids); G = {'refPath': HBP + ':' + J['funcs'][0][0]}; fal = []; out['total'] = len(ids)
        for i in range(DESDE, len(ids)):
            if time.time() - t0 > 40: out['corte'] = i; break
            ok, r = T(BT + 'find_node_types', {'graph': G, 'type_id_filter': ids[i], 'context_pins': []})
            hay = [(x.get('type_id') if isinstance(x, dict) else str(x)) for x in (r or [])]
            if ids[i] not in hay: fal.append([ids[i], hay[:3]])
        out['faltan'] = fal
    elif FASE == 'escribir':
        for n, code, ps in J['funcs']:
            if time.time() - t0 > 40: out['corte'] = n; break
            G = {'refPath': HBP + ':' + n}; ok, d = T(BT + 'read_graph_dsl', {'graph': G})
            if str(d).count('(') > 3: out[n] = 'ya'; continue
            ok, _ = T(BT + 'write_graph_dsl', {'graph': G, 'code': code}); out[n] = ok
            if not ok: break
        n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile'] = len(LOG) == n0
    elif FASE == 'cablear':
        G = {'refPath': HBP + ':EventGraph'}; ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''}); ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf if isinstance(inf, list) else []
        w = {}
        for ev, fn in [(e, [n for n, c, p in J['funcs'] if n.endswith(q)][0]) for e, q in (('AddEvent|EventBeginPlay', 'Arranca'), ('AddEvent|EventTick', 'Tick'))]:
            if any(x['type_id'] in ('|' + fn, 'CallFunction|' + fn) for x in inf): w[fn] = 'ya'; continue
            e = [x for x in inf if x['type_id'] == ev]
            if e: ei = e[0]
            else:
                ok, en = T(BT + 'add_event', {'blueprint': B, 'event_name': ev.split('|')[-1].replace('Event', '', 1)}); ok, ei = T(BT + 'get_node_infos', {'nodes': [en]}); ei = ei[0]
            eo = [q for q in ei['output_pins'] if q['type_id'] == 'Exec'][0]
            ok, cn = T(BT + 'create_node', {'graph': G, 'type_id': 'CallFunction|' + fn, 'pos': {'x': ei['position']['x'] + 300, 'y': ei['position']['y']}}); ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
            r = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
            if fn.endswith('Tick'): r.append(T(BT + 'connect_pins', {'output_pin': [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds'][0]['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['name'] == 'Dt'][0]['pin_id']})[0])
            w[fn] = r
        out['wire'] = w; n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile'] = len(LOG) == n0
        tx = ''
        for n, code, ps in J['funcs'] + [['EventGraph', '', []]]: tx += str(T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':' + n}})[1]) + '\n\n'
        T(AS + 'write_file', {'file_path': D + 'out/leido.txt', 'content': tx})
        out['ajenas (vacio)'] = re.findall('Class[|][A-Za-z0-9]+[|](?:' + '|'.join([n for n, c, p in J['funcs']]) + ')', tx)
        if out['compile'] and not out['ajenas (vacio)']: out['guardado'] = T(AS + 'save_assets', {'asset_paths': [PK]})[0]
    out['seg'] = round(time.time() - t0, 1); out['log'] = LOG[:8]; return out
  except BaseException as ex:
    out['fatal'] = str(ex)[:300]; out['log'] = LOG[:8]; return out
