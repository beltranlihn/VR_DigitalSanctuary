# escribe FUNCS (y el EventGraph si EVG) del Blueprint de JSON, compila y guarda solo si no hubo errores. Corta a los 45 s: 'faltan' dice que queda.
def run():
    try:
        m = no_listo()
        if m: return fin({'PARAR': m})
        d = arch(JSON); B = d['bp']; mal = {}; faltan = []; o = {}
        if not EX(B.split('.')[0]): return fin({'PARAR': 'no existe ' + B})
        for n in FUNCS + (['EventGraph'] if EVG else []):
            if time.time() - T0 > 45: faltan.append(n); continue
            limpia(B + ':' + n); k = len(ERR)
            if not T(BT + 'write_graph_dsl', {'graph': ref(B + ':' + n), 'code': d['evg'] if n == 'EventGraph' else d['codes'][n]})[0]: mal[n] = ERR[k:k + 1]
        ok, c = T(BT + 'compile_blueprint', {'blueprint': ref(B)}); o['mal'] = mal; o['faltan'] = faltan; o['compila'] = str(c)[:900] if ok else 'FALLO ' + str(ERR[-1:])
        o['guarda'] = T(AS + 'save_assets', {'asset_paths': [B.split('.')[0]]})[0] if ok and not mal and not faltan else 'NO guardado'
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
