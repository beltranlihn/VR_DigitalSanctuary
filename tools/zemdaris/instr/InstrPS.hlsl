// InstrPS - M_ZemInstr_SC (unlit, TRANSLUCIDO): la lamina del panel de instrucciones de ZEMDARIS con su contenido animado.
// Contenido = laminas del lab aprobado (render_laminas.py). Aqui: que celda se ve en cada segundo, las ondas, el circulo y el texto.
// UV0 = la ventana armada, 0..1, (0,0) arriba a la izquierda, 131 x 69 cm. Se trabaja en METROS de la ventana (m; y hacia arriba).
// Entradas: UV, T (s del lab: Abrir + 0,4), Sale (0..1: el contenido se desvanece), Exp (0 Breath 1 Heart 2 Draw), Idi (0 EN 1 ES),
//   Mano (0 der 1 izq), Senal (0..1: circulo de la respiracion / pulso del latido), Zona (0..1: sensor apoyado), Img, Txt (TextureObject),
//   Px, Color, Brillo, Opacity, Tinta, Dither. Salida = color; Alpha (salida extra) = opacidad.
#define TR(x, a, b) smoothstep(a, b, x)
#define BANDA(d, r, w) exp(-((d) - (r)) * ((d) - (r)) / ((w) * (w)))
#define PASO(i, s) if (t >= s) { n = i; ts = s; }
float2 m = float2((UV.x - 0.5) * 1.31, (0.5 - UV.y) * 0.69);
float3 P = Color * Brillo * Opacity; float A = Opacity;                  // premultiplicado: lamina, imagen, luz, texto
float queda = 1.0 - saturate(Sale), esD = step(1.5, Exp), esH = step(0.5, Exp) * (1.0 - esD);
float t = T; if (esD > 0.5 && T > 15.7) t = 2.0 + frac((T - 15.7) / 13.7) * 13.7;         // Draw: el bucle vuelve a la primera frase
float dx = Idi * (1.0 - esD) * lerp(0.0375, 0.03, esH);                  // en espanol el bloque va corrido (centrado optico del lab)
float p = frac(max(T - 3.8, 0.0) / 4.8) * 4.8;                           // Breath y Heart: el bucle de la espera
float zs = TR(Zona, 0.0, 0.3);
// centros de la luz: el sensor de frente y el contacto de perfil
float2 CF = lerp(lerp(float2(-0.3901, -0.1117), float2(-0.4056, -0.1117), Mano), lerp(float2(-0.3828, -0.0420), float2(-0.3801, -0.0420), Mano), esH) + float2(dx, 0.0);
float2 CP = lerp(float2(-0.1291, -0.1114), lerp(float2(-0.1528, -0.0441), float2(-0.1373, -0.0442), Mano), esH) + float2(dx, 0.0);
float2 eF = m - CF, eP = m - CP; float dF = length(eF), dP = length(eP);
// ---- la imagen: dos celdas de 3 x 3 que se funden ----
float4 win = lerp(float4(-0.53 + dx, 0.19, 0.57, 0.57), float4(-0.575 - 0.05 * Mano, 0.32, 0.68, 0.68), esD);
float c0 = esH * 4.0 + Mano * 2.0, c1 = c0 + 1.0;
float k = max(TR(p, 0.3, 1.5) * (1.0 - TR(p, 3.4, 4.2)), zs);            // el sensor llega a la mano; apoyado, queda
float rr = TR(T, 1.8, 3.4) * 0.55, ve = 1.0 - TR(min(dF, dP), rr - 0.08, rr);       // la figura aparece desde el sensor
if (esD > 0.5) {
  float n = 0.0, ts = -9.0;
  PASO(1.0, 2.9) PASO(2.0, 3.8) PASO(3.0, 5.2) PASO(4.0, 6.5) PASO(5.0, 9.1) PASO(6.0, 10.4) PASO(7.0, 11.6) PASO(8.0, 12.2) PASO(9.0, 14.4)
  c0 = max(n - 1.0, 0.0); c1 = n > 8.5 ? 0.0 : n; k = TR(t, ts, ts + 0.22); ve = TR(T, 1.8, 2.5);
}
float2 q = float2((m.x - win.x) / win.z, (win.y - m.y) / win.w), b = 1.0 - smoothstep(float2(0.472, 0.49), float2(0.498, 0.498), abs(q - 0.5));      // el borde de la celda se funde (la sombra de la paleta)
float2 u0 = (float2(c0 - 3.0 * floor(c0 / 3.0), floor(c0 / 3.0)) + clamp(q, 0.002, 0.998)) / 3.0;
float2 u1 = (float2(c1 - 3.0 * floor(c1 / 3.0), floor(c1 / 3.0)) + clamp(q, 0.002, 0.998)) / 3.0;
float4 i0 = Img.Sample(ImgSampler, u0), i1 = Img.Sample(ImgSampler, u1);
float v = ve * queda * b.x * b.y, ai = lerp(i0.a, i1.a, k) * v; float3 ci = lerp(i0.rgb * i0.a, i1.rgb * i1.a, k) * v;
// Breath y Heart: la figura salia casi del gris de la lamina. El cuerpo (neutro) baja de valor y pesa mas; el sensor (con color) queda igual
if (esD < 0.5) {
  float3 cu = ci / max(ai, 0.001); float ne = 1.0 - smoothstep(0.12, 0.35, max(cu.r, max(cu.g, cu.b)) - min(cu.r, min(cu.g, cu.b)));
  float bz = smoothstep(0.34, 0.52, cu.g); ci *= lerp(float3(1.0, 1.0, 1.0), float3(0.97, 0.94, 1.06) * lerp(0.36, 0.66, bz), ne);
}
P = ci + P * (1.0 - ai); A = ai + A * (1.0 - ai);
// ---- la luz (Breath, Heart): esperando, dos ondas que entran; apoyado, el circulo que respira o que late ----
if (esD < 0.5) {
  float s1 = saturate((p - 1.5) / 1.15), s2 = saturate((p - 2.12) / 1.15), w1 = TR(s1, 0.0, 1.0), w2 = TR(s2, 0.0, 1.0);
  float a1 = 0.85 * pow(max(sin(3.14159 * s1), 0.0001), 0.7) * (1.0 - zs), a2 = 0.85 * pow(max(sin(3.14159 * s2), 0.0001), 0.7) * (1.0 - zs);
  float LF = BANDA(dF, lerp(0.12, 0.036, w1), 0.004) * a1 + BANDA(dF, lerp(0.12, 0.036, w2), 0.004) * a2;
  float LP = BANDA(dP, lerp(0.018, 0.105, w1), 0.004) * a1 + BANDA(dP, lerp(0.018, 0.105, w2), 0.004) * a2;
  float S = saturate(Senal), r = lerp(lerp(0.042, 0.115, S), 0.045 + 0.006 * S, esH);
  float giro = frac(atan2(eF.x, eF.y) / 6.28318 + 1.0), barre = 1.0 - TR(giro, Zona * 1.03 - 0.012, Zona * 1.03);      // el aro se completa desde arriba
  LF += BANDA(dF, r, 0.0045) * (0.95 * barre + 0.22 * (1.0 - step(0.999, Zona))) * zs;
  LF += (1.0 - TR(dF, r - 0.05, r)) * lerp(0.16 + 0.16 * S, 0.12 + 0.3 * S, esH) * zs;
  LF += esH * zs * BANDA(dF, lerp(0.095, 0.045, S), lerp(0.012, 0.0045, S)) * 0.9 * sqrt(S);      // cada latido: una onda que sale y se apaga
  float rp = lerp(lerp(0.04, 0.1, S), 0.095 - 0.055 * S, esH);
  LP += (BANDA(dP, rp, 0.0045) + 0.6 * BANDA(dP, 0.55 * rp, 0.004)) * 0.9 * lerp(1.0, min(1.0, 0.25 + S), esH) * zs;
  LP *= TR(-eP.x / max(dP, 0.0001), 0.362, 0.702);                       // de perfil, solo hacia adentro del cuerpo
  float med = -0.29 + dx; LF *= 1.0 - TR(m.x, med - 0.03, med + 0.02); LP *= TR(m.x, med - 0.02, med + 0.02);
  float L = saturate(LF + LP) * queda * TR(T, 2.6, 3.4); float3 cl = lerp(float3(0.306, 0.265, 0.879), float3(0.889, 0.164, 0.258), esH);
  P = cl * L + P * (1.0 - L); A = L + A * (1.0 - L);
}
// ---- el texto: sube y aparece de arriba abajo; en Draw, tres frases con la voz (ZD1 a 0, ZD2 a 4,1 y ZD3 a 8,2 s de Abrir) ----
float ct = esH, f0 = 2.2, f1 = 9999.0;
if (esD > 0.5) { ct = 2.0; f0 = 2.0; f1 = 4.5; if (t >= 4.5) { ct = 3.0; f0 = 4.5; f1 = 8.6; } if (t >= 8.6) { ct = 4.0; f0 = 8.6; f1 = 15.7; } }
float kt = 1.0 - saturate((t - f0 - (0.2 - m.y) * 1.2) / 0.7); kt = 1.0 - kt * kt * kt;
float2 g = float2((m.x - 0.03) / 0.69, (0.22 - m.y - (1.0 - kt) * 0.03) / 0.46), h = step(abs(g - 0.5), float2(0.498, 0.498));
float2 ut = (float2(ct - 2.0 * floor(ct / 2.0), floor(ct / 2.0)) + clamp(g, 0.002, 0.998)) * float2(0.5, 1.0 / 3.0);
float at = Txt.Sample(TxtSampler, ut).r * kt * (1.0 - TR(t, f1 - 0.4, f1)) * queda * h.x * h.y;
P = Tinta * at + P * (1.0 - at); A = at + A * (1.0 - at);
float3 col = P / max(A, 0.001);
col += (frac(dot(Px, float2(0.7548776662, 0.5698402910))) - 0.5) * Dither / 255.0;
Alpha = A;
#undef TR
#undef BANDA
#undef PASO
return col;
