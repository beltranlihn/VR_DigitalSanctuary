// paso_comun.hlsl - M_ZemPaso (paso_luz) y M_ZemPasoTinta (paso_tinta): unlit, translucidos, dos caras. SM_ZemPaso_SC = una esfera de 150 cm alrededor de la persona (ranura 0, la luz)
// y un recorte de la misma esfera al frente (ranura 1, graficas y titulo). Van separados porque en un solo shader toda la vista pagaba las graficas (Quest 3: 17 ms, 55 fps). El Blueprint pone los parametros en las dos ranuras.
// La calibracion (la linea se ordena, se curva y se vuelve el indice) sobre una ventana de luz azul, el portal que envuelve, el azul que pasa a hueso y el titulo.
// LP = posicion local en la esfera (+X adelante, +Y derecha, +Z arriba). p = metros sobre una lamina a 1,5 m, y hacia ABAJO. Todo es funcion de T.
struct ZR {
  float2 dx; float2 dy; float px; float2 at;
  float pz(Texture2D tx, SamplerState ss, float2 p, float2 o, float2 s, float4 r) {
    float2 q = (p - o) / s;
    if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) return 0.0;
    float2 k = r.zw / (s * at);
    return tx.SampleGrad(ss, (r.xy + q * r.zw) / at, dx * k, dy * k).r;
  }
  // linea de texto: x = eje (al = 0 izquierda, 0.5 centro), y = linea base, em en metros
  float tt(Texture2D tx, SamplerState ss, float2 p, float x, float y, float em, float4 r, float al) {
    float2 s = float2(r.z / r.w * 1.26 * em, 1.26 * em);
    return pz(tx, ss, p, float2(x - al * s.x, y - 0.98 * em), s, r);
  }
  // numero de dos cifras tabulares
  float nn(Texture2D tx, SamplerState ss, float2 p, float x, float y, float em, float4 r, float cw, float v, float al) {
    float w = cw / r.w * 1.26 * em; float x0 = x - al * 2.0 * w; float g = p.x < x0 + w ? floor(v / 10.0 + 0.001) : fmod(v, 10.0);
    float xc = p.x < x0 + w ? x0 : x0 + w;
    return pz(tx, ss, p, float2(xc, y - 0.98 * em), float2(w, 1.26 * em), float4(r.x + g * cw, r.y, cw, r.w));
  }
  float sm(float x) { x = saturate(x); return x * x * (3.0 - 2.0 * x); }
  float eo(float x) { x = 1.0 - saturate(x); return 1.0 - x * x * x; }
  // las cuatro medidas (0 enfoque, 1 relajacion, 2 calma, 3 pulso): x a lo largo en metros, corren hacia la izquierda con el tiempo. env = cuanta energia hay ahi
  // u = x + t * 0.10 (m). Todo cierra en 1,20 m: las tiras horneadas R_B0..R_B2 (gen_registro.py) son ESTA funcion. env = cuanta energia hay ahi
  float env(float u, float j) {
    float w = u * 5.235988;
    if (j < 0.5) return 0.0270 * (0.20 + 0.80 * sm(0.42 + 0.40 * sin(w * 2.0) + 0.28 * sin(w * 5.0 + 1.0) + 0.16 * sin(w * 9.0)));
    if (j < 1.5) return 0.0420 * (0.10 + 0.90 * sm(0.40 + 0.48 * sin(w * 2.0 + 2.1) + 0.26 * sin(w * 4.0)));
    return 0.0400 * (0.62 + 0.26 * sin(w + 0.6) + 0.12 * sin(w * 3.0));
  }
  float banda(float u, float j) {
    float w = u * 5.235988;
    if (j < 0.5) return env(u, j) * (0.84 * sin(w * 51.0 + 1.3 * sin(w * 4.0) + 0.6 * sin(w * 11.0)) + 0.16 * sin(w * 29.0));
    if (j < 1.5) return env(u, j) * (0.92 * sin(w * 30.0 + 0.8 * sin(w * 3.0)) + 0.08 * sin(w * 12.0));
    if (j < 2.5) return env(u, j) * (0.80 * sin(w * 12.0 + 0.9 * sin(w * 2.0)) + 0.20 * sin(w * 24.0 + 1.2 * sin(w * 2.0)));
    float k = frac(u / 1.2) * 6.0; float i = floor(k); float b = k - i - 0.02 * sin(1.0471976 * i); float4 z = (b - float4(0.20, 0.315, 0.345, 0.56)) / float4(0.030, 0.0125, 0.011, 0.050); z = exp(-0.5 * z * z);   // el mismo latido de R_EC
    return 0.08208 * (0.22 - 0.5 + 0.72 * (0.11 * z.x + z.y - 0.22 * z.z + 0.25 * z.w));
  }
};
ZR R;
float3 d = normalize(LP);
float2 p = 1.5 * float2(d.y, -d.z) / max(d.x, 0.05);
R.at = ATS; R.dx = ddx(p); R.dy = ddy(p); R.px = max(max(length(R.dx), length(R.dy)), 0.00005);
float3 INK = float3(0.0030, 0.0060, 0.0296); float3 INT = float3(0.069, 0.063, 0.058); float3 AMB = float3(1.0, 0.1441, 0.0); float3 HUE = float3(0.86, 0.84, 0.79);
// ---- la luz
float u = (T - tPO) / 5.0; float ESC = lerp(0.90, 1.13, R.sm((T - 2.6) / 3.4));   // las graficas van de 36 a 45 grados mientras la ventana se acerca (empieza a 2,75 m): con la cabeza 20 cm corrida siguen enteras sobre lo celeste
