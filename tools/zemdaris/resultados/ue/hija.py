# crea HIJA como clase hija de PADRE y sobrescribe OVR (funciones heredadas sin retorno = eventos) con una llamada a Nada, que solo deja una linea en el log.
# Asi el cuadro de la demo conserva ResData, Shown y sus sonidos, pero no dibuja en Canvas. Test_QuestCtrl abierto, sin PIE. Idempotente.
def info(n):
    ok, i = T(BT + 'get_node_infos', {'nodes': [ref(n)]}); i = i[0] if isinstance(i, list) and i else i
    return i if isinstance(i, dict) else {}
def pin(n, salida, nom):
    for p in (info(n).get('output_pins' if salida else 'input_pins') or []):
        if str(p.get('name', '')).lower() == nom: return p.get('pin_id')
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        o = {}; B = R(HIJA); Bo = ref(B); g = B + ':EventGraph'; mal = []
        if not EX(HIJA): o['crea'] = T(BT + 'create', {'folder_path': HIJA.rsplit('/', 1)[0], 'asset_name': HIJA.rsplit('/', 1)[1], 'asset_type': ref(R(PADRE) + '_C')})[0]
        o['padre'] = rp(T(BT + 'get_parent', {'blueprint': Bo})[1])
        if PADRE.rsplit('/', 1)[1] not in o['padre']: return fin(dict(o, PARAR='el padre no es ' + PADRE))
        if (':Nada"') not in json.dumps(T(BT + 'list_graphs', {'blueprint': Bo})[1]):
            T(BT + 'add_function_graph', {'blueprint': Bo, 'graph_name': 'Nada'})
            if not T(BT + 'write_graph_dsl', {'graph': ref(B + ':Nada'), 'code': '(fn Nada ()\n  (Development|PrintString "ZEMRES: dibujo viejo saltado" :bPrintToScreen false))\n'})[0]: return fin(dict(o, PARAR='no se escribio Nada'))
            T(BT + 'compile_blueprint', {'blueprint': Bo})
        y = 600; hechos = []
        for f in OVR:
            y += 220
            if T(BT + 'find_nodes', {'graph': ref(g), 'title': f})[1]: hechos.append(f + ' ya estaba'); continue
            ok, ev = T(BT + 'add_event', {'blueprint': Bo, 'event_name': f, 'position': {'x': 0, 'y': y}})
            if not ok or not ev: mal.append(f + ' sin evento'); continue
            ok, c = T(BT + 'create_node', {'graph': ref(g), 'type_id': 'CallFunction|Nada', 'pos': {'x': 380, 'y': y}})
            a = pin(rp(ev), True, 'then'); b = pin(rp(c), False, 'execute') if ok and c else None
            if not a or not b or not T(BT + 'connect_pins', {'output_pin': a, 'input_pin': b})[0]: mal.append(f + ' sin unir')
            else: hechos.append(f)
        ok, c = T(BT + 'compile_blueprint', {'blueprint': Bo}); o['hechos'] = hechos; o['mal'] = {'x': mal} if mal else {}; o['compila'] = str(c)[:600] if ok else 'FALLO'
        o['guarda'] = T(AS + 'save_assets', {'asset_paths': [HIJA]})[0] if ok and not mal else 'NO guardado'
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
