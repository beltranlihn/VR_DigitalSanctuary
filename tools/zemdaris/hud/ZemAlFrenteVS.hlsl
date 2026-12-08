// ZemAlFrenteVS - M_ZemHud3, M_ZemHudVentana y M_ZemHudCuna, WPO de MUNDO: el HUD siempre se dibuja por delante.
// Cada vertice se acerca al OJO que lo mira por la misma recta (Cerca = 0,42 de su distancia): en cada ojo cae en el mismo pixel, con el mismo
// tamano y la misma convergencia, pero su profundidad es la de algo a ~14 cm. Manos, mandos, sensores, paleta, trazos y paneles quedan detras, y
// las partes del propio HUD se siguen tapando bien entre ellas (la pieza es opaca: sin prueba de profundidad se verian unas a traves de otras).
// Entradas: O (WPO que ya traia el material, mundo), P (posicion de mundo relativa a la camara, sin offsets), Cerca.
return O - (P + O - ResolvedView.TranslatedWorldCameraOrigin) * (1.0 - Cerca);
