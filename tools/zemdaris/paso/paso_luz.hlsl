#define GRANO (frac(52.9829189 * frac(dot(floor(Px), float2(0.06711056, 0.00583715)))) - 0.5)
// UNA sola ventana: la mascara es el disco de luz REAL del muro (Cen = su centro, cm desde el centro de la esfera) visto desde cada ojo; al cruzarlo, todo lo de adelante ya es luz
float3 e = LP * 3.0 - Vw; float3 D = normalize(Vw); float h0 = Cen.x - e.x; float tr = h0 / (abs(D.x) < 0.0001 ? 0.0001 : D.x);
float2 z0 = (e.yz + D.yz * tr - Cen.yz) * 0.01; float r0 = length(z0); float fw = max(fwidth(r0), 0.0005);
float den = tr > 0.0 ? saturate(0.5 - (r0 - 1.125) / fw) : 0.0;
float m = h0 > 0.0 ? den : 1.0 - den;
m = max(m, max(1.0 - Cal, R.sm((u - 0.5) / 0.25)));
if (m <= 0.0) { Alpha = 0.0; return float3(0.0, 0.0, 0.0); }   // SALE: fuera de la ventana no hay nada que calcular
float3 c = lerp(float3(0.352, 0.730, 0.965), float3(0.136, 0.462, 0.855), saturate(0.5 + 0.75 * (0.7 * d.y - 0.7 * d.z)));
// arranca con el color exacto de la ventana (VentanaPS) y aclara en 3 s
float3 cv = float3(0.045, 0.32, 1.0); float gd = smoothstep(-1.1, 1.1, dot(z0 / 1.12, float2(-0.62, 0.78)));
float3 luz = 0.8 * (1.0 - exp(-((cv * 0.9 + 0.03) * 2.72 * lerp(0.74, 1.3, gd) + (cv * 0.5 + 0.5) * gd * gd * 0.5)));
c = lerp(luz, c, max(1.0 - Cal, R.sm(T / 2.0)) * (1.0 - Cal * step(0.0, h0) * smoothstep(0.5, 1.12, r0)));   // en el borde sigue siendo el color del canto: no se ve donde empieza
float th = acos(clamp(d.x, -1.0, 1.0)); float b = R.sm(R.sm((u - 0.58) / 0.39) * 1.7 - 0.7 * th / 3.14159);
c = lerp(c, HUE, b);
float a = m * lerp(1.0, R.sm(T / 1.4) * lerp(1.0 - smoothstep(0.75, 1.12, r0), 1.0, R.sm((T - 1.8) / 1.4)), Cal);   // al principio el borde deja ver el haz, que se apaga en 3 s
// FIN LUZ
float gr = GRANO;   // tramado: sin franjas en los degradados
#undef GRANO
Alpha = saturate(a + gr * 0.012 * step(a, 0.999) * step(0.001, a));
return c + gr * 0.004;
