# Traspaso: el PC de la casa sigue el contenido de ZEMDARIS (2026-12-08)

Beltrán se llevó a GITEX el PC nuevo y las gafas. Desde el mensaje "TIENES EL MANDO" **solo edita Unreal el PC de la casa**.

## Preparar
1. `git pull` de `core/esqueleto` al commit que indique el mensaje.
2. Descomprimir `traspaso_zemdaris.zip` (borrador `zemdaris-noche`) sobre la raíz del repo: trae los scripts de `VR_Test/Saved/ClaudeScripts/Zemdaris/`, `docs/zemdaris-vr/`, `tools/zemdaris/` y `tools/bp_fuentes/Zemdaris/`.
3. Los scripts llevan la ruta `D:/Studio/02_Proyectos/06_VR Development/VR Unreal`. Si el repo está en otra carpeta, reemplazarla en todos antes de usarlos.
4. Leer `relevo/EDITOR.md` completo (trampas pagadas anoche) y `PRODUCCION-UNREAL.md`.

## Orden del trabajo (uno por vez; un paquete probado después de cada bloque)
| # | Bloque | Scripts | Aprobado |
|---|---|---|---|
| 0 | Lo que el último mensaje diga que faltó (teclas de la paleta, mano del espejo) | `draw/turno2/`, `b1/` | sí |
| 1 | Voces: la música baja 6 dB cuando habla la voz | `audio/ue_5_duck.py` | sí |
| 2 | ENTERING: terreno a z −30 y calentamiento de la metaball. El subtítulo se queda al 50 % | `breath/RETOQUES.md`, `R_nivel.py`, `R_tick.py` | sí |
| 3 | Resultados nuevos (r1 a r7), HUD nuevo (h1 a h5, `Opaco` 0,70) y colocarlos en los niveles. El subtítulo final de SURROUNDING tapa FINISH: arreglarlo aquí | `resultados/` | sí |
| 4 | Calibración y título en blanco (p1 a p8) | `paso/` | sí |
| 5 | Instrucciones nuevas en los tres niveles, en inglés y español | `instr/` | sí |

## Reglas
- Originales de Barcelona (`/Game/SoulCharger/...`) no se tocan: todo en `/Game/Zemdaris/`.
- Respaldo del mapa o Blueprint antes de cada bloque. Guardar solo lo propio y comprobar `True` y la hora del archivo.
- Nunca compilar con PIE corriendo. Nunca leer grafos en masa con `read_graph_dsl`.
- Antes de cada paquete: `python tools/demo/verificar_perillas.py --zem`.
- Cerrar Unreal con normalidad. Si se cae: Skip al restaurar y `ModelContextProtocol.StartServer`.
- Datos simulados siempre con "Demo data" / "Datos de demostración".
- **Las gafas están en la feria:** nada se puede medir en el visor desde la casa. Cada paquete se prueba en PIE y con el Windows en mudo, y se entrega como APK + Windows (solo archivos cambiados) en el borrador, del MISMO commit. La sesión de GITEX lo baja, lo instala por USB y mide.
- Si un bloque falla, volver atrás con su script `*_volver` / `*_quitar` y seguir con el siguiente.
