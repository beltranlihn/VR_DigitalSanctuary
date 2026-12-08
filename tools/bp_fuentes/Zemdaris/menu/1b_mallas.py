# 1b_mallas.py: importa las 6 mallas del menu (tres figuras, ventana, suelo y haz) en /Game/Zemdaris/Meshes. Se manda a execute_tool_script. Repetible: si corta por tiempo, se manda otra vez
# hasta que 'faltan' quede vacio. Con REHACER = ['SM_...'] vuelve a importar esas. Pone los valores del importador que necesita y los devuelve siempre.
import json, time
REHACER = []
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Zemdaris/menu/'; DST = '/Game/Zemdaris/Meshes'
X = 'editor_toolset.toolsets.'; AT = X + 'asset.AssetTools.'; SM = X + 'static_mesh.StaticMeshTools.'; OT = X + 'object.ObjectTools.'
DEFS = ['/Script/UnrealEd.Default__FbxImportUI:StaticMeshImportData', '/Script/UnrealEd.Default__FbxStaticMeshImportData']
NEW = {'bGenerateLightmapUVs': False, 'bAutoGenerateCollision': False, 'bCombineMeshes': True, 'normalImportMethod': 'FBXNIM_ImportNormals'}
LOG = []
def T(n, p):
    try: return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def js(v):
    try: return json.loads(v) if isinstance(v, str) else (v if isinstance(v, dict) else {})
    except BaseException: return {}
def run():
  t0 = time.time(); o = {}; antes = {}
  try:
    ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if pie is not False and str(pie).lower() != 'false': return {'PARAR': 'PIE corriendo'}
    L = json.loads(T(AT + 'read_file', {'file_path': D + 'mallas_menu.json'})[1])
    for d in DEFS: antes[d] = js(T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': list(NEW)})[1])
    try:
        for d in DEFS:
            for k in NEW:
                if k in antes[d]: T(OT + 'set_properties', {'instance': {'refPath': d}, 'values': json.dumps({k: NEW[k]})})
        for m in L:
            if time.time() - t0 > 28: break
            p = DST + '/' + m['n']; ok, ex = T(AT + 'exists', {'path': p})
            if ex and m['n'] not in REHACER: continue
            T(SM + 'import_file', {'folder_path': DST, 'asset_name': m['n'], 'source_file': m['fbx'], 'import_materials': False, 'import_textures': False, 'combine_meshes': True})
            T(SM + 'remove_collisions', {'mesh': {'refPath': p + '.' + m['n']}})
    finally:
        for d in DEFS:
            for k in NEW:
                if k in antes.get(d, {}): T(OT + 'set_properties', {'instance': {'refPath': d}, 'values': json.dumps({k: antes[d][k]})})
    falta, rutas = [], []
    for m in L:
        p = DST + '/' + m['n']; ok, ex = T(AT + 'exists', {'path': p})
        if not ex: falta.append(m['n']); continue
        rutas.append(p); ref = {'refPath': p + '.' + m['n']}; o[m['n']] = 'triangulos ' + str(T(SM + 'get_triangle_count', {'mesh': ref})[1]) + ' de ' + str(m['tris']) + ' | caja ' + json.dumps(T(SM + 'get_bounds', {'mesh': ref})[1], default=str)[:260] + ' | esperada ' + m['caja']
    o['guardado'] = str(T(AT + 'save_assets', {'asset_paths': rutas})[0]) if rutas else 'nada'; o['faltan'] = json.dumps(falta); o['log'] = json.dumps(LOG[:6]); return o
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': json.dumps(LOG[:6])}
