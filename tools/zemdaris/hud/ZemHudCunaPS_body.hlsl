// ZemHudCunaPS - M_ZemHudCuna (unlit, translucido, plano de 5,2 cm en cada cuna del HUD3). Cuerpos mate, sin luz de escena.
// Lado 1 = derecha: EL INDICE (piedra, arco ambar, cifra), siempre. Lado 0 = izquierda: LO QUE HACES:
//   Entering: un domo que se llena con el aire (Nivel 0..1) · Recognizing: un domo que late (Golpe 1..0) y una onda por latido (Nivel = edad s)
//   Surrounding: una cuenta por cada trazo hecho (Nivel = cuantos), en las cuatro tintas · menu (Exp -1): una piedra en reposo.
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
  float disco(float2 p, float r) { return saturate(0.5 - (length(p) - r) / px); }
  float aro(float2 p, float r, float w) { return saturate(0.5 - (abs(length(p) - r) - w) / px); }
  // piedra mate: claro arriba a la izquierda, sombra suave abajo
  float3 domo(float2 p, float r, float3 col, float3 som) { float2 n = p / max(r, 0.01); float z = sqrt(saturate(1.0 - dot(n, n))); return lerp(som, col, saturate(0.42 + 0.58 * dot(float3(n, z), float3(-0.40, -0.55, 0.73)))); }
  float sombra(float2 p, float r) { return exp(-max(length(p - float2(0.06, 0.14)) - r * 0.92, 0.0) * 5.0) * 0.32; }
};
ZR R;
float2 p = (UV - 0.5) * 5.2;
R.at = ATS; R.dx = ddx(p); R.dy = ddy(p); R.px = max(max(length(R.dx), length(R.dy)), 0.0005);
float3 SOM = float3(0.093, 0.105, 0.195); float3 INK = float3(0.042, 0.038, 0.034); float3 AMB = float3(0.80, 0.335, 0.035);
float3 c = SOM; float a = 0.0; float m = 0.0;
float q = saturate(Ver); float e = q - 1.0; float s = max(1.0 + 2.2 * e * e * e + 1.2 * e * e, 0.001); p /= s;   // entra con rebote corto
if (Lado > 0.5) {
  a = R.sombra(p, 1.68); m = R.disco(p, 1.68); c = lerp(c, R.domo(p, 1.68, float3(0.93, 0.92, 0.90), float3(0.60, 0.62, 0.68)), m); a = max(a, m);
  m = R.aro(p, 2.07, 0.075); c = lerp(c, float3(0.53, 0.57, 0.69), m); a = max(a, m);
  float f = saturate(Indice / 100.0) * 6.28319; float an = atan2(p.x, -p.y); an = an < 0.0 ? an + 6.28319 : an;
  m = R.aro(p, 2.07, 0.135) * saturate((f - an) * 2.07 / R.px + 0.5); c = lerp(c, AMB, m); a = max(a, m);
  m = max(R.disco(p - 2.07 * float2(sin(f), -cos(f)), 0.25), 0.0); c = lerp(c, float3(0.92, 0.55, 0.20), m); a = max(a, m);
  float v = clamp(floor(Indice + 0.5), 0.0, 99.0);
  m = max(R.gl(Atlas, AtlasSampler, p, -0.66, 0.77, 2.1, R_D, CW, floor(v / 10.0 + 0.001)), R.gl(Atlas, AtlasSampler, p, 0.66, 0.77, 2.1, R_D, CW, fmod(v, 10.0)));
  c = lerp(c, INK, m); a = max(a, m);
} else if (Exp > -0.5 && Exp < 0.5) {
  float r = 2.05 * (0.46 + 0.54 * saturate(Nivel));
  a = R.sombra(p, r); m = R.disco(p, r); c = lerp(c, R.domo(p, r, float3(0.74, 0.71, 0.95), float3(0.33, 0.30, 0.60)), m); a = max(a, m);
  m = R.aro(p, 2.27, 0.045); c = lerp(c, float3(0.25, 0.23, 0.67), m); a = max(a, m);
} else if (Exp > 1.5) {
  float r = 1.28 * (1.0 + 0.2 * Golpe); float t = saturate(Nivel / 0.75); float ro = lerp(1.35, 2.3, 1.0 - (1.0 - t) * (1.0 - t));
  m = R.aro(p, ro, 0.05) * 0.85 * (1.0 - t); c = lerp(c, float3(0.69, 0.19, 0.26), saturate(m * 4.0)); a = max(R.sombra(p, r), m);
  m = R.disco(p, r); c = lerp(c, R.domo(p, r, float3(0.93, 0.50, 0.55), float3(0.46, 0.17, 0.21)), m); a = max(a, m);
} else if (Exp > 0.5) {
  a = R.sombra(p, 2.1); m = R.disco(p, 2.1); c = lerp(c, R.domo(p, 2.1, float3(0.93, 0.92, 0.90), float3(0.62, 0.64, 0.69)), m); a = max(a, m);
  float n = clamp(Nivel, 0.0, 30.0);
  for (int i = 0; i < 30; i++) {
    float fi = float(i);
    if (fi < n) {
      float g = fi * 2.39996; float rr = 0.325 * sqrt(fi + 0.35); float2 d = p - rr * float2(sin(g), -cos(g));
      float k = fmod(fi, 4.0); float3 ct = k < 0.5 ? float3(0.584, 0.242, 0.144) : (k < 1.5 ? float3(0.645, 0.381, 0.077) : (k < 2.5 ? float3(0.332, 0.539, 0.423) : float3(0.212, 0.386, 0.694)));
      m = R.disco(d, 0.235); c = lerp(c, R.domo(d, 0.235, ct * 1.15, ct * 0.6), m);
    }
  }
} else {
  a = R.sombra(p, 1.5); m = R.disco(p, 1.5); c = lerp(c, R.domo(p, 1.5, float3(0.93, 0.92, 0.90), float3(0.62, 0.64, 0.69)), m); a = max(a, m);
}
Alpha = a * saturate(Ver * 3.0);
return c;
