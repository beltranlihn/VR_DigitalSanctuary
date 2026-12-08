# busca en el registro de nodos los ids de IDS que no tienen antecedente. Solo lee. 'faltan' tiene que salir vacio antes de escribir grafos. Despues de la estructura, con Test_QuestCtrl.
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        o = {}; faltan = []
        for i in IDS:
            if time.time() - T0 > 45: faltan.append(i + ' (sin tiempo)'); continue
            ok, L = T(BT + 'find_node_types', {'graph': ref(GRAFO), 'type_id_filter': i, 'context_pins': []}); s = [(x['type_id'] if isinstance(x, dict) and 'type_id' in x else str(x)) for x in (L or [])]
            if i not in s: faltan.append(i); o[i] = s[:6]
        o['faltan'] = faltan; o['mirados'] = len(IDS); return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
