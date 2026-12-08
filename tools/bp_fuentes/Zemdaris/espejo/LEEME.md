# BP_ZemMirrorLink_SC: el robot se reinicia con las gafas (2026-12-08)

- `/sc/st` lleva una casilla más al final, la 9: una marca al azar que las gafas eligen cada vez que abren un nivel (`ZMarcaPon`, desde `ZStMenu`). Las casillas 0 a 8 siguen igual; el robot de Barcelona lee por posición y no la mira.
- `ZReinicio` (desde `ZLevelStep`, solo robot): toma la primera marca que llega con su mismo nivel. Si después llega otra durante 1 s y el nivel sigue siendo el mismo, vuelve a abrir el nivel una vez, sin opciones, como al encender. Si el robot acaba de abrir (menos de 8 s), solo toma la marca nueva.
- Un APK anterior no manda la casilla 9: el robot no hace nada distinto.
- Cubre lo que el nombre del nivel no dice: reinicio dentro del menú, y cerrar y volver a abrir la app de las gafas. Si al robot le llegan los dos agarres, se reinicia él solo con su `BP_ZemExit_SC`.
- Prueba: `tools/zemdaris/gafas_falsas.py` contra el robot empaquetado.
- Estos `.dsl` reemplazan a `ZStMenu` y `ZLevelStep` de `../b1/plan_b_mirror.json`.
