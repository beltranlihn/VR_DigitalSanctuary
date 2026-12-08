# 4_nivel.py: BP_ZemMenuArte_SC en L_Zem_Menu. Se manda a execute_tool_script con FASE cambiada. Sin PIE. El nivel es del Integrador.
#  'leer'     (cualquier nivel) no escribe: dice si BP_ZemMenu_SC tiene lo que lee el arte (los botones de la mano van por etiqueta; 'colocar' los comprueba). Correr ANTES de 3_bp.py.
#  'colocar'  (L_Zem_Menu abierto) pone el actor. NO guarda.   'quitar' lo saca: vuelve el menu de antes. NO guarda.   'guardar' guarda el nivel.
import json
FASE = 'leer'
X = 'editor_toolset.toolsets.'; BT = X + 'blueprint.BlueprintTools.'; AS = X + 'asset.AssetTools.'; SC = X + 'scene.SceneTools.'; AC = X + 'actor.ActorTools.'
MB = '/Game/Zemdaris/Blueprints/BP_ZemMenu_SC'; PN = '/Game/Zemdaris/Blueprints/BP_ZemMenuArte_SC'; LV = '/Game/Zemdaris/Maps/L_Zem_Menu'
LEE = ['Phase', 'PT', 'RT', 'Choice', 'HovA', 'HovB', 'HovC', 'BtnStart', 'BtnA', 'BtnB', 'BtnC', 'BtnEn', 'BtnEs', 'Title', 'Voice']
LOG = []
def T(n, p):
    try: return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def plano(d): return dict((str(k), v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]) for k, v in d.items())
def actores(): return [rp(a) for a in (T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or []) if 'PersistentLevel.' in rp(a)]
def run():
  o = {'fase': FASE}
  try:
    ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if pie is not False and str(pie).lower() != 'false': return {'PARAR': 'PIE corriendo'}
    lv = rp(T(SC + 'get_current_level', {})[1]); o['nivel'] = lv
    if FASE == 'leer':
        sv = json.dumps(T(BT + 'list_variables', {'blueprint': {'refPath': MB + '.BP_ZemMenu_SC'}})[1])
        o['falta'] = [v for v in LEE if ('"' + v + '"') not in sv and ('"b' + v + '"') not in sv]; o['listo'] = not o['falta']; o['log'] = LOG[:5]; return plano(o)
    if LV not in lv: o['PARAR'] = 'abrir L_Zem_Menu (guardar antes lo que haya)'; return plano(o)
    A = actores(); z = [a for a in A if 'BP_ZemMenuArte_SC_C' in a]; o['antes'] = len(A)
    if FASE == 'colocar' and not z:
        ok, s = T(SC + 'add_to_scene_from_asset', {'asset_path': PN, 'name': 'BP_ZemMenuArte_SC_C_0', 'xform': {'location': {'x': -3600, 'y': 0, 'z': 196.97}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
        if not ok: o['PARAR'] = 'no se coloco'
        else: T(AC + 'set_label', {'actor': {'refPath': rp(s[0] if isinstance(s, list) else s)}, 'label': 'Menu_Arte'})
    if FASE == 'quitar':
        for a in z: T(SC + 'remove_from_scene', {'actor': {'refPath': a}})
    if FASE == 'guardar': o['guardado'] = T(AS + 'save_assets', {'asset_paths': [LV]})[0]; o['sucio'] = T(AS + 'is_dirty', {'asset_path': LV})[1]
    B = actores(); o['despues'] = len(B); o['arte'] = len([a for a in B if 'BP_ZemMenuArte_SC_C' in a]); o['mano'] = 'botones ShareButton: ' + str(len([a for a in B if 'BP_ShareButton_SC_C' in a])) + ' (con los de mano, 8)'
    o['manos (1, 1)'] = [len(T(SC + 'find_actors', {'name': '', 'tag': t, 'collision_channels': []})[1] or []) for t in ('demo_hand_l', 'demo_hand_r')]
    o['log'] = LOG[:6]; return plano(o)
  except BaseException as ex:
    o['fatal'] = str(ex)[:300]; o['log'] = LOG[:6]; return plano(o)
