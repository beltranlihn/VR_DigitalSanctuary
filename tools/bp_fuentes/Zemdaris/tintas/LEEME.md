# Tintas: los trazos del panel de resultados de SURROUNDING salen con los colores que uso la persona

- `body.hlsl`: cuerpo del Custom de `M_ZemResultados` (parametros nuevos `TinA` y `TinB`, por defecto -1 = colores de siempre).
- `pantintas.dsl`: funcion `PanTintas` de `BP_ZemPanelRes_SC`, llamada en `Abrir` despues de `PanSub`.
- Lee `GradA` y `GradB` de cada trazo de `StrokeHistory` (`BaseColor` no sirve: en modo degradado es siempre blanco) y, con el rojo mayor de los dos, lo lleva a una de las 4 tintas de la paleta (umbrales 0,58 / 0,33 / 0,14).
  Van 4 trazos por canal, en base 4. Con mas de 22 trazos toma 22 repartidos.
- Sin trazos, o en ENTERING y RECOGNIZING, el panel queda como antes.
- Log: `ZEM tinta=<0..3> rojo=<valor>`, una linea por trazo.
