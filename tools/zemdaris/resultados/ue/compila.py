# recompila CUAL y lo guarda. Los errores de shader salen en el LOG: buscar el nombre del material y "error".
def run():
    try:
        m = no_listo(False)
        if m: return fin({'PARAR': m})
        p = CUAL
        return fin({'recompila': T(MT + 'recompile', {'material_or_function': ref(R(p))})[0], 'guarda': T(AS + 'save_assets', {'asset_paths': [p]})[0]})
    except BaseException as e: return {'fatal': str(e)[:300], 'err': ' || '.join(ERR[:6])}
