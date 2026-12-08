float2 ATS = float2(2048.0, 2048.0);
float4 R_D = float4(8.0, 8.0, 1270.0, 239.0);
float4 R_HAR0 = float4(8.0, 1026.0, 298.0, 66.0);
float4 R_HAR1 = float4(314.0, 1026.0, 277.0, 66.0);
float4 R_DEM0 = float4(599.0, 1026.0, 346.0, 66.0);
float4 R_DEM1 = float4(953.0, 1026.0, 771.0, 66.0);
float CW = 127.0;
float2 H_ATS = float2(1024.0, 512.0);
float4 H_R_D = float4(8.0, 182.0, 836.0, 131.0);
float H_CW = 76.0;
// ZemVueloPS - M_ZemVuelo (unlit, translucido): el indice Harmony mientras viaja de la calibracion al HUD. Un plano, dos extremos exactos:
//   Fl = 0: lo mismo que dibuja ZemPasoPS en la esfera (arco naranja, cifra de peso 600, HARMONY y DEMO DATA).   Fl = 1: lo mismo que ZemHudCunaPS con Lado = 1 y Ver = 1.
// Unidades: las de la cuna (el plano mide 5,2; el aro, 2,07 de radio). En la esfera ese aro mide 0,52 x 1,13 = 0,5876 m: el plano empieza midiendo 147,61 cm.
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
  float tt(Texture2D tx, SamplerState ss, float2 p, float y, float em, float4 r) { float2 s = float2(r.z / r.w * 1.26 * em, 1.26 * em); return pz(tx, ss, p, float2(-0.5 * s.x, y - 0.98 * em), s, r); }
  float sm(float x) { x = saturate(x); return x * x * (3.0 - 2.0 * x); }
  float disco(float2 p, float r) { return saturate(0.5 - (length(p) - r) / px); }
  float aro(float2 p, float r, float w) { return saturate(0.5 - (abs(length(p) - r) - w) / px); }
  float3 domo(float2 p, float r, float3 col, float3 som) { float2 n = p / max(r, 0.01); float z = sqrt(saturate(1.0 - dot(n, n))); return lerp(som, col, saturate(0.42 + 0.58 * dot(float3(n, z), float3(-0.40, -0.55, 0.73)))); }
  float sombra(float2 p, float r) { return exp(-max(length(p - float2(0.06, 0.14)) - r * 0.92, 0.0) * 5.0) * 0.32; }
};
ZR R;
float2 p = (UV - 0.5) * 5.2; float w = saturate(Fl); float g = R.sm((w - 0.5) / 0.45);   // w: medidas y tinta; g: la piedra del HUD, que aparece en la segunda mitad
R.at = ATS; R.dx = ddx(p); R.dy = ddy(p); R.px = max(max(length(R.dx), length(R.dy)), 0.0005);
float3 INK = lerp(float3(0.0030, 0.0060, 0.0296), float3(0.042, 0.038, 0.034), w); float3 AMB = lerp(float3(1.0, 0.1441, 0.0), float3(0.80, 0.335, 0.035), w);
float3 c = float3(0.093, 0.105, 0.195); float m = 0.0; float n = 0.0;
float a = R.sombra(p, 1.68) * g;
// sin piedra debajo, cada trazo se compone solo; con la piedra, igual que en la cuna
#define PON(col, q) { m = saturate(q); n = m + a * (1.0 - m); c = lerp(c, col, lerp(m / max(n, 0.0001), m, g)); a = lerp(n, max(a, m), g); }
PON(R.domo(p, 1.68, float3(0.93, 0.92, 0.90), float3(0.60, 0.62, 0.68)), R.disco(p, 1.68) * g)
PON(lerp(INK, float3(0.53, 0.57, 0.69), g), R.aro(p, 2.07, lerp(0.0916, 0.075, w)) * lerp(0.14, 1.0, g))
float f = saturate(Indice / 100.0) * 6.28319; float an = atan2(p.x, -p.y); an = an < 0.0 ? an + 6.28319 : an;
PON(AMB, R.aro(p, 2.07, lerp(0.0916, 0.135, w)) * saturate((f - an) * 2.07 / R.px + 0.5))
PON(float3(0.92, 0.55, 0.20), R.disco(p - 2.07 * float2(sin(f), -cos(f)), 0.25 * g) * g)
// la cifra: cambia de tamano, de separacion y de peso (600 -> 400: un fundido entre los dos atlas)
float v = clamp(floor(Indice + 0.5), 0.0, 99.0); float d1 = floor(v / 10.0 + 0.001); float d0 = fmod(v, 10.0);
float em = lerp(1.6719, 2.1, w); float by = lerp(0.7962, 0.77, w); float xc = lerp(0.5597, 0.66, w); float z0 = 0.0; float z1 = 0.0;
if (w < 1.0) z0 = max(R.gl(Atlas, AtlasSampler, p, -xc, by, em, R_D, CW, d1), R.gl(Atlas, AtlasSampler, p, xc, by, em, R_D, CW, d0));
R.at = H_ATS;
if (w > 0.0) z1 = max(R.gl(AtlasH, AtlasHSampler, p, -xc, by, em, H_R_D, H_CW, d1), R.gl(AtlasH, AtlasHSampler, p, xc, by, em, H_R_D, H_CW, d0));
R.at = ATS;
PON(INK, lerp(z0, z1, w))
// los rotulos se quedan atras: HARMONY primero; DEMO DATA acompana al numero hasta que llega la piedra
if (w < 0.6) {
  float4 rh = Idioma > 0.5 ? R_HAR1 : R_HAR0; float4 rd = Idioma > 0.5 ? R_DEM1 : R_DEM0;
  PON(INK, R.tt(Atlas, AtlasSampler, p, -0.7563, 0.2946, rh) * (1.0 - R.sm(w * 4.0)))
  PON(INK, R.tt(Atlas, AtlasSampler, p, -2.3287, 0.1752, rd) * (1.0 - R.sm((w - 0.2) / 0.35)))
}
#undef PON
Alpha = a;
return c;
