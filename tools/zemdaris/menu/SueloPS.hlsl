// SueloPS - M_ZemSuelo_SC (unlit, OPACO): el charco de luz en el suelo de hormigon (mapa de luz horneado del lab), la sombra de las tres figuras y el color de la encendida a su pie (sombra.py).
// Entradas: UV0 = (x, z) del cuarto (m); TexL = luz-piso, TexT = piso-teja, TexS = T_ZemMenuSombra, Abre, Ks (Entering, Recognizing, Surrounding encendidas), Figs (0..1), Px.
float3 C = float3(0.045, 0.32, 1.0), cI = lerp(C, 1.0, 0.1); float disco = smoothstep(0.0, 0.42, Abre), charco = smoothstep(0.5, 1.0, Abre);
// La ventana esta girada: se pasa el punto a su marco (w) y el charco horneado (haz en diagonal) se busca donde caia el mismo rayo (o). El brillo del disco (g) no depende del haz.
float2 w = float2(UV0.x * @VC@ - UV0.y * @VS2@, UV0.x * @VS2@ + UV0.y * @VC@), o; o.y = @CAE@ * (w.y + 0.325) / 1.01151; o.x = w.x + 1.19543 * o.y; o.y -= 0.325; float del = step(0.0, w.y);
float3 lm = TexL.Sample(TexLSampler, float2((o.x + 9.0) / 22.0, max(o.y, 0.02) / 13.0)).rgb * del; lm.g = TexL.Sample(TexLSampler, float2((w.x + 9.0) / 22.0, w.y / 13.0)).g * del;
float4 tj = TexT.Sample(TexTSampler, UV0 / 2.6), so = TexS.Sample(TexSSampler, float2((UV0.x + 5.0) / 13.0, saturate(UV0.y / 8.0)));
float E = lm.r * 14.8997 * charco * lerp(1.0, tj.a * 2.0, 0.85), I = lm.g * 3.2113 * disco + lm.b * 0.97235 * charco; float3 x = tj.rgb * 0.323 * (C * E + cI * I), k = Ks * float3(so.gb, saturate((so.a - 0.0157) / 0.9843));
float3 man = (@FC0@ * k.x + @FC1@ * k.y + @FC2@ * k.z) * 0.8 * Figs;
float3 col = (1.0 - exp(-x)) * lerp(1.0, so.r, Figs) + man * lerp(0.6, 1.0, tj.a);
col += (frac(dot(Px, float2(0.7548776662, 0.5698402910))) - 0.5) * 1.5 / 255.0 * saturate((col.r + col.g + col.b) * 60.0);
return max(col, 0.0);
