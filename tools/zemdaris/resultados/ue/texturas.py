# importa las texturas de CUALES (grises, lineales). Con T_ZemTerminar_Text crea ademas la etiqueta TERMINAR del boton. Cualquier nivel, sin PIE.
def run():
    try:
        m = no_listo(False)
        if m: return fin({'PARAR': m})
        J = arch('texturas.json'); o = {}; g = []
        for p, f in J['tx']:
            n = p.split('/')[-1]
            if n not in CUALES: continue
            if not EX(p): o['importa ' + n] = T(TXT + 'import_file', {'folder_path': p.rsplit('/', 1)[0], 'asset_name': n, 'source_file': f})[0]
            g.append(p); pon(R(p), {'neverStream': True})      # entera en memoria desde que carga el nivel
            if 'Terminar' not in n: pon(R(p), {'compressionSettings': 'TC_Grayscale'}); pon(R(p), {'sRGB': False})
            else: etiqueta(J, p, o); g.append(J['mi_es'])
            o[n] = lee(R(p), ['compressionSettings', 'sRGB'])
        o['guarda'] = T(AS + 'save_assets', {'asset_paths': g})[0]
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}

# la etiqueta en espanol = copia de la de FINISH con la textura nueva (mismo formato que T_Finish_Text)
def etiqueta(J, t, o):
    ft = lee('/Game/SoulCharger/Demo/Textures/T_Finish_Text.T_Finish_Text', ['compressionSettings', 'sRGB'])
    for k in (ft or {}): pon(R(t), {k: ft[k]})
    if not EX(J['mi_es']): T(AS + 'duplicate', {'path': J['mi_en'], 'new_path': J['mi_es']})
    v = lee(R(J['mi_es']), ['textureParameterValues']) or {}; n = None
    for e in (v.get('textureParameterValues') or v.get('TextureParameterValues') or []):
        if 'Finish' in json.dumps(e) or 'Terminar' in json.dumps(e): q = e.get('parameterInfo', e.get('ParameterInfo', {})); n = q.get('name', q.get('Name'))
    o['etiqueta'] = [n, T(MIT + 'set_texture_parameter', {'instance': ref(R(J['mi_es'])), 'name': n, 'value': ref(R(t))})[0]] if n else 'NO encontre el parametro: ' + json.dumps(v)[:400]
