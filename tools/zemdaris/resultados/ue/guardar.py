# guarda el nivel L_Zem_* abierto (y nada mas)
def run():
    try:
        m = no_listo(False); niv = rp(T(SCN + 'get_current_level', {})[1]).split('.')[0]
        if m or '/Game/Zemdaris/Maps/L_Zem_' not in niv: return fin({'PARAR': m or 'no es un L_Zem_*', 'nivel': niv})
        return fin({'nivel': niv, 'guarda': T(AS + 'save_assets', {'asset_paths': [niv]})[0]})
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
