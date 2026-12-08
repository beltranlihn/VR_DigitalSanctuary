// VentanaPS - M_ZemVentana_SC (unlit, OPACO): la abertura redonda con su canto y el halo del muro. Port de entorno/cuarto.js (muro, canto, luz-afuera), sin mapas horneados.
// Entradas: UV0 = (x, y) desde el centro (m); UV1 = (recorrido por el canto, pieza: 0 muro, 1 canto, 2 luz); TexT = piso-teja, Abre (0..1), T, Px.
float3 C = float3(0.045, 0.32, 1.0), cI = lerp(C, 1.0, 0.1); float disco = smoothstep(0.0, 0.42, Abre), r = length(UV0), pz = floor(UV1.y + 0.5), s = UV1.x;
float gd = smoothstep(-1.1, 1.1, dot(UV0 / 1.12, float2(-0.62, 0.78)));
float3 luz = 1.0 - exp(-((C * 0.9 + 0.03) * 2.72 * lerp(0.74, 1.3, gd) + lerp(C, 1.0, 0.5) * gd * gd * 0.5));
float esM = step(pz, 0.5), esL = step(1.5, pz), d = lerp(max(0.2513 - s, 0.0), r - 1.28 + 0.2513, esM), bajo = smoothstep(0.2, 1.7, UV0.y + 1.85);
float I = exp(-d / 0.11) * 5.0 + exp(d * d * -1.2) * 0.22 * bajo + 0.14 * exp(-max(r - 1.28, 0.0) * 1.5) * bajo;
float2 gp = lerp(UV0 / max(r, 0.001) * (1.28 - s), UV0, esM);          // en el canto el grano avanza con su recorrido (s): proyectado de frente se estiraba en rayas
float3 tj = TexT.Sample(TexTSampler, gp / 2.1 + float2(0.37, 0.61)).rgb; tj = lerp(float3(0.275, 0.202, 0.145), tj, 0.4) * float3(0.97, 1.18, 1.1);
float pega = saturate(dot(UV0 / max(r, 0.001), @EW@)) * (1.0 - esM) * smoothstep(0.0, 0.2, s);          // el haz le da al canto de abajo
float3 muro = (1.0 - exp(-tj * 0.258 * (cI * I + C * 16.0 * pega))) * (1.0 - smoothstep(2.2, 3.4, r)) * smoothstep(-1.85, -1.2, UV0.y);
float f = lerp(smoothstep(0.0, 0.7413, s), 1.0, esL) * (1.0 - esM);
float3 col = lerp(muro, luz * 0.8, f * f) * disco;
col += (frac(dot(Px, float2(0.7548776662, 0.5698402910))) - 0.5) * 1.5 / 255.0 * saturate((col.r + col.g + col.b) * 60.0);
return max(col, 0.0);
