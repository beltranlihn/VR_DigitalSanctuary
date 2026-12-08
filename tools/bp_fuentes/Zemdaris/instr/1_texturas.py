# 1_texturas.py: importa las 5 texturas de los paneles de instrucciones (tex_instr.json). Repetible. Se manda a execute_tool_script.
import json
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Zemdaris/instr/'
AS = 'editor_toolset.toolsets.asset.AssetTools.'; OT = 'editor_toolset.toolsets.object.ObjectTools.'; TX = 'editor_toolset.toolsets.texture.TextureTools.'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def run():
  try:
    out = {}
    ok, s = T(AS + 'read_file', {'file_path': D + 'tex_instr.json'}); paths = []
    for t in json.loads(s):
        p = t['carpeta'] + '/' + t['n']; ref = {'refPath': p + '.' + t['n']}
        ok, ex = T(AS + 'exists', {'path': p})
        if not ex: T(TX + 'import_file', {'folder_path': t['carpeta'], 'asset_name': t['n'], 'source_file': t['png']})
        for v in t['props']: T(OT + 'set_properties', {'instance': ref, 'values': json.dumps(v)})
        ok, sz = T(TX + 'get_size', {'texture': ref}); ok, g = T(OT + 'get_properties', {'instance': ref, 'properties': ['SRGB', 'CompressionSettings', 'MipGenSettings']})
        out[t['n']] = str(sz) + ' ' + str(g)[:160]; paths.append(p)
    out['guardado'] = T(AS + 'save_assets', {'asset_paths': paths})[0]; out['log'] = json.dumps(LOG[:6]); return out
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': json.dumps(LOG[:6])}
