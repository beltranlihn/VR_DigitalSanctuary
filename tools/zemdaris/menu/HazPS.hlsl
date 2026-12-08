// HazPS - M_ZemHaz_SC (unlit, ADITIVO, una capa): el haz de la ventana como VOLUMEN. En vez de tomar muestras, la luz que junta la mirada al cruzar el haz se calcula exacta (perfil 1 - r2, borde muy suave).
// La malla solo lo contiene: cerrada, con las caras hacia adentro, asi se dibuja una vez por pixel y las figuras nunca lo cortan. Humo: dos lecturas de T_ShaftNoise, como Core/Light/M_LightShaft.
// Entradas: UV0 = (x, y), UV1 = (z, 0) del cuarto (m); Vl = de la camara al pixel en el espacio del actor (cm); TexH, Abre, Fuerza, T, Px.
float3 P = float3(UV0, UV1.x), q = float3(Vl.y, Vl.z, -Vl.x) * 0.01; q = float3(q.x * @GC@ - q.z * @GS@, q.y, q.z * @GC@ + q.x * @GS@); float dist = max(length(q), 0.001); float3 D = q / dist, O = P - q;
float2 ej = @EJE@, w2 = @EW@, u2 = @EU@, esc = float2(@SU@, @SW@);      // el eje corre (x, y) por cada metro de z; la seccion es una elipse
float2 cr = O.xy - float2(0.0, 1.85) - ej * (O.z + 0.325), d = D.xy - ej * D.z; float2 n0 = float2(dot(cr, u2), dot(cr, w2)) / esc, n1 = float2(dot(d, u2), dot(d, w2)) / esc;
float a = max(dot(n1, n1), 0.0001), b = dot(n0, n1), c = dot(n0, n0), h = sqrt(max(b * b - a * (c - 1.0), 0.0));
float lo = max((-b - h) / a, 0.0), hi = min((-b + h) / a, dist); hi = max(hi, lo);
float suma = (hi - lo) * (1.0 - c) - b * (hi * hi - lo * lo) - a * (hi * hi * hi - lo * lo * lo) / 3.0;      // la integral de 1 - r2 entre la entrada y la salida
float3 M = O + D * (0.5 * (lo + hi)); float v = saturate(dot(M - float3(0.0, 1.85, -0.325), @DIR@) / 4.6), frente = -0.3 + 1.7 * smoothstep(0.1, 0.82, Abre);
float2 u = float2(dot(M.xy, u2), dot(M, @DIR@) * 0.38) * 0.4 + M.z * float2(0.13, 0.05);          // el humo, estirado a lo largo del haz
float humo = TexH.Sample(TexHSampler, u + float2(0.012, 0.004) * T).r * 0.65 + TexH.Sample(TexHSampler, u * 2.7 - float2(0.02, 0.007) * T).r * 0.35;
float fase = 1.1225 / (1.1225 + 0.7 * dot(D, @DIR@)); fase *= sqrt(fase);          // mirando hacia la ventana brilla mas
float k = max(suma, 0.0) * lerp(1.0, humo * 2.0, 0.5) * lerp(1.3, 0.68, v) * fase * smoothstep(v - 0.25, v + 0.02, frente), g = frac(sin(dot(Px, float2(12.9898, 78.233))) * 43758.5453) - 0.5;
return (1.0 - exp(-lerp(float3(0.045, 0.32, 1.0), float3(1.0, 1.0, 1.0), 0.045) * Fuerza * k)) * (1.0 + g * 0.08);
