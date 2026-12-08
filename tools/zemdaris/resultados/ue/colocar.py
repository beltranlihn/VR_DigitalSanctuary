# con L_Zem_Breath, _Heart o _Draw abierto: coloca UNA instancia de BPP (o la borra si QUITAR). NO guarda: despues del PIE, n2_guardar_nivel.
def run():
    try:
        m = no_listo(False)
        if m: return fin({'PARAR': m})
        niv = rp(T(SCN + 'get_current_level', {})[1]); N = BPP.rsplit('/', 1)[1]; o = {'nivel': niv}
        if not any(x in niv for x in ('L_Zem_Breath', 'L_Zem_Heart', 'L_Zem_Draw')): return fin({'PARAR': 'abrir un L_Zem_* de experiencia', 'nivel': niv})
        if not EX(BPP): return fin({'PARAR': 'no existe ' + BPP})
        def hay(q): return [rp(a) for a in (T(SCN + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})[1] or []) if q + '_C' in rp(a).split('.')[-1]]
        L = hay(N); o['antes'] = len(L); o['kit'] = len(hay('BP_DemoHudKit_SC')); o['res'] = len(hay('BP_DemoResults_SC')) + len(hay('BP_ZemRes_SC'))
        if QUITAR:
            for a in L: T(SCN + 'remove_from_scene', {'actor': ref(a)})
        elif not L:
            ok, s = T(SCN + 'add_to_scene_from_asset', {'asset_path': BPP, 'name': N + '_C_0', 'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
            if not ok: return fin({'PARAR': 'no se coloco'})
            T(AC + 'set_label', {'actor': ref(rp(s[0] if isinstance(s, list) else s)), 'label': ETQ})
        L = hay(N); o['ahora'] = len(L)
        if L: o['perillas'] = lee(L[0], ['Nuevo', 'Dist'])
        return fin(o)
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
