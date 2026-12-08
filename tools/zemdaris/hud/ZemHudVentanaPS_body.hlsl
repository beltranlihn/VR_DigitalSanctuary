// ZemHudVentanaPS - M_ZemHudVentana (unlit, translucido, slot 1 de SK_HUD3_SC): lo que se lee en la ventana del HUD.
// Tres cosas y ninguna mas: el tiempo que queda (segundos reales), la SENAL de la experiencia y la linea ambar del indice.
// UV = ventana 0..1. Se trabaja en cm de la pieza (12,36 x 5,46); a 75 cm el reloj mide 0,96 grados de alto y va centrado.
// Exp -1 menu (EEG, sin reloj), 0 Entering, 1 Surrounding, 2 Recognizing. Seg = s que quedan (< 0: sin reloj). Ver = encendido 0..1. ConReloj 0..1 (suave): 0 = sin reloj, la senal sube y queda centrada en la ventana.
// H0..H3 = las ultimas 16 muestras de la respiracion (H0.x la mas nueva, una cada 0,6 s), HF = fraccion desde la ultima.
// Lat = edad (s) de los ultimos 4 latidos que SONARON (99 = ninguno): el pico del registro cae con el sonido.
struct ZR {
  float2 dx; float2 dy; float px; float2 at;
  float pz(Texture2D tx, SamplerState ss, float2 p, float2 o, float2 s, float4 r) {
    float2 q = (p - o) / s;
    if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) return 0.0;
    float2 k = r.zw / (s * at);
    return tx.SampleGrad(ss, (r.xy + q * r.zw) / at, dx * k, dy * k).r;
  }
  float gl(Texture2D tx, SamplerState ss, float2 p, float xc, float y, float em, float4 r, float cw, float g) {
    float w = cw / r.w * 1.26 * em;
    return pz(tx, ss, p, float2(xc - 0.5 * w, y - 0.98 * em), float2(w, 1.26 * em), float4(r.x + g * cw, r.y, cw, r.w));
  }
  float sel(float4 v, float i) { return i < 0.5 ? v.x : (i < 1.5 ? v.y : (i < 2.5 ? v.z : v.w)); }
  float h(float4 a, float4 b, float4 c, float4 d, float i) {
    i = clamp(i, 0.0, 15.0); return i < 3.5 ? sel(a, i) : (i < 7.5 ? sel(b, i - 4.0) : (i < 11.5 ? sel(c, i - 8.0) : sel(d, i - 12.0)));
  }
  float aire(float4 a, float4 b, float4 c, float4 d, float x) {
    float i = floor(x); float f = x - i; float v0 = h(a, b, c, d, i - 1.0); float v1 = h(a, b, c, d, i); float v2 = h(a, b, c, d, i + 1.0); float v3 = h(a, b, c, d, i + 2.0);
    return v1 + 0.5 * f * (v2 - v0 + f * (2.0 * v0 - 5.0 * v1 + 4.0 * v2 - v3 + f * (3.0 * (v1 - v2) + v3 - v0)));
  }
  float gs(float t, float c, float w) { t = (t - c) / w; return exp(-t * t); }
  float lat1(float t) { return 0.12 * gs(t, -0.17, 0.045) - 0.12 * gs(t, -0.05, 0.02) + gs(t, 0.0, 0.026) - 0.24 * gs(t, 0.05, 0.022) + 0.25 * gs(t, 0.30, 0.075); }
  float ecg(float4 L, float e) { return lat1(L.x - e) * saturate(L.x * 12.0) + lat1(L.y - e) + lat1(L.z - e) + lat1(L.w - e) + 0.012 * sin(e * 3.1); }
  float seg(float2 p, float2 a, float2 b) { float2 u = p - a; float2 v = b - a; return length(u - v * saturate(dot(u, v) / max(dot(v, v), 0.000001))); }
};
ZR R;
float2 p = UV * float2(12.36, 5.46);
R.at = ATS; R.dx = ddx(p); R.dy = ddy(p); R.px = max(max(length(R.dx), length(R.dy)), 0.0005);
float3 INK = lerp(float3(0.042, 0.038, 0.034), float3(0.880, 0.870, 0.840), Claro); float3 AMB = lerp(float3(0.552, 0.212, 0.0116), float3(0.930, 0.520, 0.150), Claro);   // Claro 0..1: tinta clara sobre fondo oscuro
float3 CE = Exp < -0.5 ? INK : (Exp < 0.5 ? float3(0.171, 0.146, 0.558) : (Exp < 1.5 ? lerp(float3(0.050, 0.130, 0.090), float3(0.430, 0.800, 0.600), Claro) : float3(0.470, 0.080, 0.130)));
float3 c = float3(0.955, 0.947, 0.922); float a = lerp(min(0.32, Opaco), Opaco, Ver); float m = 0.0;   // Opaco = fondo encendido; la tinta queda llena aunque se baje
float X0 = 1.45; float X1 = 10.91; float XT = 0.5 * (X0 + X1) - 1.78;
if (p.y < 2.0) {
  if (Seg >= 0.0) {
    float s = ceil(Seg - 0.001); float mi = floor(s / 60.0 + 0.0001); float r = s - mi * 60.0; float av = 1.105; float y = 1.76; float em = 1.7;
    m = R.gl(Atlas, AtlasSampler, p, XT + 0.48, y, em, R_D, CW, fmod(mi, 10.0));
    m = max(m, R.gl(Atlas, AtlasSampler, p, XT + 1.23, y - 0.06, em, R_D, CW, 10.0));
    m = max(m, R.gl(Atlas, AtlasSampler, p, XT + 1.97, y, em, R_D, CW, floor(r / 10.0 + 0.001)));
    m = max(m, R.gl(Atlas, AtlasSampler, p, XT + 1.97 + av, y, em, R_D, CW, fmod(r, 10.0)));
  }
  m *= smoothstep(0.4, 1.0, ConReloj);
  c = lerp(c, INK, m * Ver); a = max(a, m * Ver);
}
float u = (p.x - X0) / (X1 - X0); float borde = saturate((p.x - X0) / 0.35) * step(p.x, X1 + 0.15);
float2 pc = p + float2(0.0, 0.72 * (1.0 - ConReloj));
if (u > -0.02 && u < 1.03 && pc.y > 1.5) {
  if (Exp > -0.5 && Exp < 0.5) {
    float x = (1.0 - min(u, 1.0)) * 13.0 + 1.0 - HF; float e = 0.05;
    float v = R.aire(H0, H1, H2, H3, x); float v2 = R.aire(H0, H1, H2, H3, x + e);
    float y = 4.30 - 1.95 * v; float sl = (v2 - v) / e * 13.0 / (X1 - X0) * 1.95;
    m = saturate(0.5 - (abs(pc.y - y) / sqrt(1.0 + sl * sl) - 0.13) / R.px) * step(p.x, X1) * borde;
    float yc = 4.30 - 1.95 * R.aire(H0, H1, H2, H3, 1.0 - HF);
    m = max(m, saturate(0.5 - (length(pc - float2(X1, yc)) - 0.25) / R.px));
  } else if (Exp > 1.5) {
    float st = 0.045; float x0 = floor(p.x / st) * st; float es = 5.4 / (X1 - X0); float d = 9.0;
    float2 q = float2(x0 - 4.0 * st, 0.0); q.y = 3.95 - 1.85 * R.ecg(Lat, (X1 - q.x) * es);
    for (int i = -3; i <= 5; i++) { float2 n = float2(x0 + float(i) * st, 0.0); n.y = 3.95 - 1.85 * R.ecg(Lat, (X1 - n.x) * es); d = min(d, R.seg(pc, q, n)); q = n; }
    m = saturate(0.5 - (d - 0.085) / R.px) * step(p.x, X1) * borde;
  } else {
    float f = frac(u + T / 2.6);
    m = R.pz(Atlas, AtlasSampler, float2(X0 + f * (X1 - X0), pc.y), float2(X0 - 0.3, 1.65), float2(X1 - X0 + 0.6, 3.2), R_EEG) * step(0.0, u) * step(u, 1.0) * borde;
  }
  c = lerp(c, CE, m * Ver); a = max(a, m * Ver);
}
// la linea del indice, siempre, al pie: sale del dial
float yi = 4.86 - (0.05 * sin(p.x * 0.8 + T * 0.35) + 0.035 * sin(p.x * 1.7 + T * 0.6));
m = saturate(0.5 - (abs(p.y - yi) - 0.055) / R.px) * step(X0, p.x) * step(p.x, X1 + 0.5) * Ver;
c = lerp(c, AMB, m); a = max(a, m);
Alpha = a;
c += (frac(dot(Px, float2(0.7548776662, 0.5698402910))) - 0.5) * 2.0 / 255.0;
return c;
