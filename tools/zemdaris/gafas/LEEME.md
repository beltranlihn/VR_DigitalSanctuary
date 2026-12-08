# Probar ZEMDARIS en las gafas, por USB y sin ponérselas

- `bash pasada.sh NOMBRE breath:en:r,heart:es:l,draw:en:r` : recorrido completo con una persona simulada (`../piloto.py`), sin sonido. Deja `NOMBRE.vr` (registro), `.pil` (informe y FALLAS) y `.sis` (temperatura y memoria) en `%TEMP%/gafas`.
- `python ../medir_parse.py %TEMP%/gafas/NOMBRE.vr` : fps, ms de GPU y tirones por nivel y fase. Presupuesto: 13,9 ms.
- `bash cal.sh NOMBRE ["orden de consola|otra"]` : solo el menú y la calibración, para comparar versiones en un minuto y medio.
- `python fotos.py NOMBRE` al mismo tiempo que `pasada.sh` : fotos de la calibración y de los resultados. `bash cap.sh NOMBRE` : una foto. Solo con la app abierta: si no, se ve la habitación.
- **Al terminar: `bash restaurar.sh`** (deja la IP del espejo, el sensor de proximidad, los límites y el volumen como para el público).

El relevo lleva los mensajes del piloto por el cable. Se compila una vez y se copia a las gafas:
`aarch64-linux-android29-clang -O2 -static relevo.c -o relevo` (NDK), `adb push relevo /data/local/tmp/` y `adb shell chmod 755 /data/local/tmp/relevo`.

Las medidas limpias se hacen sin fotos y dos veces por versión.

**Volumen:** si las gafas están conectadas a un audífono o parlante Bluetooth, el sonido sale por ahí y `restaurar.sh` no puede subir ese volumen (solo el de los parlantes propios). Subirlo con el botón de las gafas. Se ve con `adb shell dumpsys audio`, en `STREAM_MUSIC`, línea `Devices`.

**Tirones de la primera vez:** ENTERING tiene dos de unos 100 ms (al asentarse el sensor y a los 30 s de respirar) solo la primera vez después de abrir la app. En una feria: abrir la app y hacer una pasada completa de ENTERING antes del público. Cada cambio de nivel congela cerca de 1 s, tapado por el velo.
