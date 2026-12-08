# 1_niveles.py (execute_tool_script): en los cuatro niveles de ZEMDARIS deja en None los sonidos de aparecer y desaparecer de las instancias. Lee de vuelta y guarda solo si no se perdio ningun actor.
import json, time
X = 'editor_toolset.toolsets.'; OT = X + 'object.ObjectTools.'; AC = X + 'actor.ActorTools.'; SC = X + 'scene.SceneTools.'; AS = X + 'asset.AssetTools.'
ERR = []; T0 = time.time()
MUDOS = ('appearsound', 'vanishsound', 'plopsound', 'showsound', 'hidesound', 'chargesound', 'blobinsound', 'bloboutsound', 'mandosound')
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1] + ' :: ' + str(e)[:160]); return None
rp = lambda x: x['refPath'] if isinstance(x, dict) else str(x)
def js(s): return json.loads(s) if isinstance(s, str) else (s or {})
def actores(): return [rp(a) for a in (T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])]
def lee(q, k): return js(T(OT + 'get_properties', {'instance': {'refPath': q}, 'properties': [k]})).get(k)
def vacio(v): return v in (None, '', 'None') or 'None' == rp(v)
def run():
    o = {}
    try:
        if str(T('EditorToolset.EditorAppToolset.IsPIERunning', {})).lower() != 'false': return {'ALTO': 'PIE corriendo'}
        for lv in ('Breath', 'Heart', 'Draw', 'Menu'):
            M = '/Game/Zemdaris/Maps/L_Zem_' + lv; T(SC + 'load_level', {'level_path': M}); A = actores(); hechos = []; mal = []
            if M not in str(T(SC + 'get_current_level', {})): o[lv] = 'ALTO: no abrio'; continue
            for a in [x for x in A if 'BP_' in x]:
                for q in [a] + [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': a}}) or [])]:
                    if any(k in q for k in ('StaticMesh', 'Billboard', 'DefaultSceneRoot', '.TBTool')): continue
                    for k in [k for k in js(T(OT + 'list_properties', {'instance': {'refPath': q}})) if k.lower() in MUDOS]:
                        v = lee(q, k)
                        if vacio(v): continue
                        if not vacio(lee(q, k)): T(OT + 'set_properties', {'instance': {'refPath': q}, 'values': json.dumps({k: {'refPath': 'None'}})})
                        n = q.split('PersistentLevel.')[-1] + '.' + k + ' era ' + rp(v).split('.')[-1]
                        (hechos if vacio(lee(q, k)) else mal).append(n)
            n2 = len(actores()); o[lv] = json.dumps({'actores': [len(A), n2], 'hechos': hechos, 'MAL': mal})
            if n2 == len(A) and not mal and hechos: o[lv + ' guarda'] = str(T(AS + 'save_assets', {'asset_paths': [M]})) + ' sucio=' + str(T(AS + 'is_dirty', {'asset_path': M}))
    except BaseException as e: o['fatal'] = str(e)[:300]
    o['seg'] = str(round(time.time() - T0, 1)); o['err'] = ' || '.join(ERR[:6]); return o
