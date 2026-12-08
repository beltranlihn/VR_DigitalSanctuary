# con un L_Zem_* de experiencia abierto y sin PIE: el titulo lo muestra el Paso, asi que el director no lo repite y su velo arranca en hueso (VUELTA = True repone). NO guarda: despues, p7_guardar_nivel.
# PanelAt NO es cuando sale el panel: es el paso a la fase 1. El panel sale a PanelAt + 1,0 (GrabStep) + 1,8 (fase 2; en Draw 1,5). Aca: panel a los 5,5 s en los tres.
# La fase 2 apaga el velo de golpe (FVeil), asi que PanelAt + 1,0 tiene que ser mayor que VeilA1. En Draw el velo arranca en 1,2: a 1,0 s RenderPctStep cambia la resolucion del visor a 115.
ANTES = {'VeilA0': 3.0, 'VeilA1': 6.0, 'PanelAt': 9.8, 'TitleHide': 9.4, 'CTop': [0.16, 0.22, 0.4, 1.0], 'CHor': [0.3, 0.4, 0.62, 1.0]}
PASO = {'VeilA0': 0.5, 'VeilA1': 3.5, 'PanelAt': 2.7, 'TitleHide': 0.0, 'CTop': [0.86, 0.84, 0.79, 1.0], 'CHor': [0.86, 0.84, 0.79, 1.0]}
DRAW = {'VeilA0': 1.2, 'PanelAt': 3.0}
def plano(v): return [v.get(k, v.get(k.upper(), 1.0)) for k in 'rgba'] if isinstance(v, dict) else v
def igual(a, b):
    if a is None: return False
    a = a if isinstance(a, list) else [a]; b = b if isinstance(b, list) else [b]
    return len(a) == len(b) and all(abs(x - y) < 0.002 for x, y in zip(a, b))
def run():
    try:
        m = no_listo(False); niv = rp(T(SCN + 'get_current_level', {})[1])
        if m or not any(x in niv for x in ('L_Zem_Breath', 'L_Zem_Heart', 'L_Zem_Draw')): return fin({'PARAR': m or 'abrir un L_Zem_* de experiencia', 'nivel': niv})
        L = [rp(a) for a in (T(SCN + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or []) if 'BP_ZemFlow_SC_C' in rp(a).split('.')[-1]]
        if len(L) != 1: return fin({'PARAR': 'directores en el nivel: %d' % len(L), 'nivel': niv})
        ks = list(ANTES); d = lee(L[0], ks) or {}; hay = {k: plano(d.get(k, d.get(k[0].lower() + k[1:]))) for k in ks}; NUEVO = dict(PASO, **(DRAW if 'L_Zem_Draw' in niv else {})); de, a = (NUEVO, ANTES) if VUELTA else (ANTES, NUEVO)
        if all(igual(hay[k], a[k]) for k in ks): return fin({'nivel': niv, 'ya_estaba': True})
        raro = [k for k in ks if not igual(hay[k], de[k]) and not igual(hay[k], a[k])]
        if raro: return fin({'PARAR': 'alguien cambio estos valores: ponerlos en ANTES antes de seguir, o no se podra volver', 'raro': raro, 'hay': hay, 'nivel': niv})
        for k in ks: pon(L[0], {k: dict(zip('rgba', a[k])) if isinstance(a[k], list) else a[k]})
        d = lee(L[0], ks) or {}; q = {k: plano(d.get(k, d.get(k[0].lower() + k[1:]))) for k in ks}
        return fin({'nivel': niv, 'antes': hay, 'ahora': q, 'mal': {k: q[k] for k in ks if not igual(q[k], a[k])}})
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
