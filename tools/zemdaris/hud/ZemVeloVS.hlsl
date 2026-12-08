// ZemVeloVS - M_ZemVeloExp_SC (copia de M_TourVeil_SC con prueba de profundidad), WPO de MUNDO. Es el velo de las tres experiencias.
// La esfera se trae a 22 cm de cada ojo: tapa todo lo que hay en la escena menos el HUD, que se dibuja a ~14 cm (ZemAlFrenteVS).
// Entrada: P (posicion de mundo relativa a la camara, sin offsets).
float3 d = P - ResolvedView.TranslatedWorldCameraOrigin;
return normalize(d) * 22.0 - d;
