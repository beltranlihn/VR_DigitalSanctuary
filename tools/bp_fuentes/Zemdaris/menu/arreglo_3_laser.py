# arreglo_3_laser.py (pegar entero, Test_QuestCtrl abierto): los botones de idioma y los de la mano estan en el MISMO sitio y el laser pegaba en el de la mano, oculto.
# Cada boton recibe el laser solo en su fase: idioma 2, mano -1, piedras y BACK 4. Ademas pone las mallas del lugar con la ventana de frente.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'; AS='editor_toolset.toolsets.asset.AssetTools.'; SC='editor_toolset.toolsets.scene.SceneTools.'; OT='editor_toolset.toolsets.object.ObjectTools.'
BP='/Game/Zemdaris/Blueprints/BP_ZemMenuArte_SC.BP_ZemMenuArte_SC'; FN='ZArtEsconde'
ANTERIOR='(fn ZArtEsconde ()\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnStart (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnA (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnB (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnC (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnEn (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnEs (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Variables|Default|GetHandL) true)\n  (Rendering|SetActorHiddenInGame (Variables|Default|GetHandR) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetTitle (Variables|Default|GetMenu)) true))\n'
NUEVO='(fn ZArtEsconde ()\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnStart (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnA (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnB (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnC (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnEn (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetBtnEs (Variables|Default|GetMenu)) true)\n  (Rendering|SetActorHiddenInGame (Variables|Default|GetHandL) true)\n  (Rendering|SetActorHiddenInGame (Variables|Default|GetHandR) true)\n  (Rendering|SetActorHiddenInGame (Class|BPZemMenuSC|GetTitle (Variables|Default|GetMenu)) true)\n  (Collision|SetActorEnableCollision (Class|BPZemMenuSC|GetBtnEn (Variables|Default|GetMenu)) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 2))\n  (Collision|SetActorEnableCollision (Class|BPZemMenuSC|GetBtnEs (Variables|Default|GetMenu)) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 2))\n  (Collision|SetActorEnableCollision (Variables|Default|GetHandL) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) -1))\n  (Collision|SetActorEnableCollision (Variables|Default|GetHandR) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) -1))\n  (Collision|SetActorEnableCollision (Class|BPZemMenuSC|GetBtnStart (Variables|Default|GetMenu)) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 4))\n  (Collision|SetActorEnableCollision (Class|BPZemMenuSC|GetBtnA (Variables|Default|GetMenu)) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 4))\n  (Collision|SetActorEnableCollision (Class|BPZemMenuSC|GetBtnB (Variables|Default|GetMenu)) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 4))\n  (Collision|SetActorEnableCollision (Class|BPZemMenuSC|GetBtnC (Variables|Default|GetMenu)) (== (Class|BPZemMenuSC|GetPhase (Variables|Default|GetMenu)) 4)))\n'
MALLAS={'Ventana':'SM_ZemMenuVentanaFrente','Suelo':'SM_ZemMenuSueloFrente','Haz':'SM_ZemMenuHazFrente'}
LOG=[]
def T(n,p):
    try: return True, execute_tool(n,json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:400]); return False, None
def rp(x): return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def escribir(g,code):
    ok,ns=T(BT+'find_nodes',{'graph':{'refPath':g},'title':''})
    if not ok or not ns: return False,0,0
    for n in ns:
        if 'FunctionEntry' not in rp(n): T(BT+'delete_node',{'node':{'refPath':rp(n)}})
    ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':g},'code':code})
    ok2,ns2=T(BT+'find_nodes',{'graph':{'refPath':g},'title':''})
    return ok,len(ns),len(ns2 or [])
def run():
    o={}
    if T('EditorToolset.EditorAppToolset.IsPIERunning',{})[1]: return {'err':'PIE corriendo'}
    if 'Test_QuestCtrl' not in rp(T(SC+'get_current_level',{})[1]): return {'err':'abrir Test_QuestCtrl'}
    B={'refPath':BP}; g=BP+':'+FN
    ok,a,b=escribir(g,NUEVO); o['nodos']=str([ok,a,b])
    if not ok: o['vuelta']=str(escribir(g,ANTERIOR)); o['log']=json.dumps(LOG[:8]); return o
    ok,cdo=T(BT+'get_default_object',{'blueprint':B}); C=rp(cdo)
    for c,m in MALLAS.items():
        T(OT+'set_properties',{'instance':{'refPath':C+'.'+c},'values':json.dumps({'StaticMesh':{'refPath':'/Game/Zemdaris/Meshes/'+m+'.'+m}})})
    ok,c=T(BT+'compile_blueprint',{'blueprint':B}); o['compila']=str([ok,c])[:300]
    ok,cdo=T(BT+'get_default_object',{'blueprint':B}); C=rp(cdo)
    for c in MALLAS: o[c]=str(T(OT+'get_properties',{'instance':{'refPath':C+'.'+c},'properties':['StaticMesh','overrideMaterials']})[1])[:300]
    if ok: o['guardado']=str(T(AS+'save_assets',{'asset_paths':[BP.split('.')[0]]})); o['sucio']=str(T(AS+'is_dirty',{'asset_path':BP.split('.')[0]})[1])
    o['leido']=str(T(BT+'read_graph_dsl',{'graph':{'refPath':g}})[1])[-1500:]
    o['sav2']=str(T(AS+'save_assets',{'asset_paths':[BP.split('.')[0]]}))
    o['log']=json.dumps(LOG[:8]); return o
