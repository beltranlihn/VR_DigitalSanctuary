// ZemPasoPS - M_ZemPaso (unlit, translucido, dos caras): una esfera de 150 cm alrededor de la persona, UN solo pase.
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
  // la senal: de ruido (o = 0) a un ritmo parejo (o = 1)
  float onda(float s, float t, float o) {
    float ru = 0.50 * sin(s * 29.0 + t * 1.1) + 0.42 * sin(s * 67.0 - t * 2.3) + 0.36 * sin(s * 127.0 + t * 3.1) + 0.26 * sin(s * 251.0 - t * 4.7);
    float al = sin(s * 143.0 - t * 3.0) * (0.72 + 0.22 * sin(s * 11.0 + t * 0.7));
    return lerp(ru, al, o);
  }
};
ZR R;
float3 d = normalize(LP); float th = acos(clamp(d.x, -1.0, 1.0));
float2 p = 1.5 * float2(d.y, -d.z) / max(d.x, 0.05);
R.at = ATS; R.dx = ddx(p); R.dy = ddy(p); R.px = max(max(length(R.dx), length(R.dy)), 0.00005);
float3 INK = float3(0.0030, 0.0060, 0.0296); float3 INT = float3(0.069, 0.063, 0.058); float3 AMB = float3(1.0, 0.1441, 0.0); float3 HUE = float3(0.86, 0.84, 0.79);
// ---- la luz
float u = (T - tPO) / 5.0; float ESC = lerp(0.90, 1.13, R.sm((T - 2.6) / 3.4));   // las graficas van de 36 a 45 grados mientras la ventana se acerca (empieza a 2,75 m): con la cabeza 20 cm corrida siguen enteras sobre lo celeste
// UNA sola ventana: la mascara es el disco de luz REAL del muro (Cen = su centro, cm desde el centro de la esfera) visto desde cada ojo; al cruzarlo, todo lo de adelante ya es luz
float3 e = LP * 3.0 - Vw; float3 D = normalize(Vw); float h0 = Cen.x - e.x; float tr = h0 / (abs(D.x) < 0.0001 ? 0.0001 : D.x);
float2 z0 = (e.yz + D.yz * tr - Cen.yz) * 0.01; float r0 = length(z0); float fw = max(fwidth(r0), 0.0005);
float den = tr > 0.0 ? saturate(0.5 - (r0 - 1.125) / fw) : 0.0;
float m = h0 > 0.0 ? den : 1.0 - den;
m = max(m, max(1.0 - Cal, R.sm((u - 0.5) / 0.25)));
float3 c = lerp(float3(0.352, 0.730, 0.965), float3(0.136, 0.462, 0.855), saturate(0.5 + 0.75 * (0.7 * d.y - 0.7 * d.z)));
// arranca con el color exacto de la ventana (VentanaPS) y aclara en 3 s
float3 cv = float3(0.045, 0.32, 1.0); float gd = smoothstep(-1.1, 1.1, dot(z0 / 1.12, float2(-0.62, 0.78)));
float3 luz = 0.8 * (1.0 - exp(-((cv * 0.9 + 0.03) * 2.72 * lerp(0.74, 1.3, gd) + (cv * 0.5 + 0.5) * gd * gd * 0.5)));
c = lerp(luz, c, max(1.0 - Cal, R.sm(T / 2.0)) * (1.0 - Cal * step(0.0, h0) * smoothstep(0.5, 1.12, r0)));   // en el borde sigue siendo el color del canto: no se ve donde empieza
float b = R.sm(R.sm((u - 0.58) / 0.39) * 1.7 - 0.7 * th / 3.14159);
c = lerp(c, HUE, b);
float a = m * lerp(1.0, R.sm(T / 1.4) * lerp(1.0 - smoothstep(0.75, 1.12, r0), 1.0, R.sm((T - 1.8) / 1.4)), Cal);   // al principio el borde deja ver el haz, que se apaga en 3 s
// ---- la tinta va aparte de la luz (iP, iA) y siempre entera: oscura sobre lo celeste, clara sobre el muro. El cambio se calcula desde el centro de la cabeza (Cab): los dos ojos ven el mismo
float3 CLA = float3(0.80, 0.79, 0.75); float3 iP = float3(0.0, 0.0, 0.0); float iA = 0.0; float qi = 0.0;
float3 vC = LP * 3.0 - Cab; float hC = Cen.x - Cab.x; float tC = hC / (abs(vC.x) < 0.001 ? 0.001 : vC.x);
float rC = length((Cab.yz + vC.yz * tC - Cen.yz) * 0.01); float wC = 0.035 * max(Cen.x, 60.0) / 150.0;
float sl = tC > 0.0 ? 1.0 - smoothstep(1.125 - wC, 1.125 + wC, rC) : 0.0; sl = hC > 0.0 ? sl : 1.0 - sl;
sl = max(sl, max(1.0 - Cal, R.sm((u - 0.5) / 0.25))); sl = 1.0 - (1.0 - sl) * (1.0 - sl);
#define TINTA(osc, cla, q) { qi = saturate(q); iP = lerp(cla, osc, sl) * qi + iP * (1.0 - qi); iA = qi + iA * (1.0 - qi); }
float2 pT = p; float2 dxT = R.dx; float2 dyT = R.dy; float pxT = R.px;
// ---- la calibracion
p /= ESC; R.dx /= ESC; R.dy /= ESC; R.px /= ESC;   // las graficas caben dentro de la ventana
if (Cal > 0.5 && T < tVI && d.x > 0.5 && abs(p.x) < 1.05 && abs(p.y) < 1.15) {
  float f = 0.0; float es = 1.0; float2 P = p;   // en tVI el indice pasa al plano que viaja al numero del HUD (ZemVueloPS)
  float2 dx0 = R.dx; float2 dy0 = R.dy; float px0 = R.px; R.dx /= es; R.dy /= es; R.px /= es;
  float sale = 1.0;
  // la linea: se dibuja, se ordena, y se curva hasta cerrar el arco (k = curvatura; s = largo recorrido sobre ella)
  float km = R.sm((T - tAN) / (tAF - tAN)); float k = lerp(0.02, 1.92308, km); float y0 = lerp(-0.235, -0.63, km);
  float dib = R.sm((T - 0.3) / 2.2); float s0 = lerp(-0.53, 0.0, km); float s1 = lerp(lerp(-0.53, 0.53, dib), Indice * 0.0326726, km * km);
  float am = 0.092 * (1.0 - R.sm(km * 1.5)); float o = R.sm((T - tL1) / (tZ04 - tL1));
  float2 v = P - float2(0.0, y0 + 1.0 / k); float ang = atan2(v.x, -v.y); float mid = 0.5 * (s0 + s1);
  float re = ang - mid * k; re -= 6.28319 * floor(re / 6.28319 + 0.5); float s = mid + re / k; float ra = length(v) - 1.0 / k;
  float li = 0.0; float an = lerp(0.0062, 0.0230, km);
  if (abs(ra) < am * 1.6 + 0.04 && T > 0.3) {
    float h = am * R.onda(s, T, o); float h2 = (am * R.onda(s + 0.0005, T, o) - h) / 0.0005;
    li = saturate(0.5 - (abs(ra - h) / sqrt(1.0 + h2 * h2) - an) / R.px) * saturate((s - s0) / R.px + 0.5) * saturate((s1 - s) / R.px + 0.5) * lerp(R.sm((s - s0) / 0.006), 1.0, km);
  }
  if (km < 0.5 && dib > 0.0) li = max(li, (1.0 - saturate(km * 3.0)) * saturate(0.5 - (length(P - float2(s1, y0 - am * R.onda(s1, T, o))) - 0.019) / R.px));
  float pis = saturate(0.5 - (abs(ra) - 0.0230) / R.px) * R.sm((km - 0.92) / 0.08); TINTA(INK, CLA, 0.14 * pis)   // la pista del anillo
  // de tinta a naranja sin mezclar los dos: el naranja entra por la izquierda y corre por la linea
  float na = saturate((lerp(-0.56, 0.60, R.sm((T - tAN + 0.25) / 0.75)) - s) / 0.012 + 0.5) * step(0.0001, T - tAN + 0.25); na = max(na, step(tAN + 0.5, T));
  TINTA(lerp(INK, AMB, na), lerp(CLA, AMB, na), li * sale)
  // el indice y su nombre
  float q1 = saturate((T - tCU) / 0.4) * sale;
  if (q1 > 0.0) {
    float n = clamp(floor(Indice * R.eo((T - tCU) / (tCF - tCU)) + 0.5), 0.0, 99.0);
    TINTA(INK, CLA, q1 * R.nn(Atlas, AtlasSampler, P, 0.0, 0.070, 0.420, R_D, CW, n, 0.5))
    float4 rh = Idioma > 0.5 ? R_HAR1 : R_HAR0;
    TINTA(INK, CLA, saturate((T - tNO) / 0.4) * (1.0 - f) * R.tt(Atlas, AtlasSampler, P, 0.0, -0.270, 0.074, rh, 0.5))
  }
  float4 rd = Idioma > 0.5 ? R_DEM1 : R_DEM0;   // el rotulo viaja con el indice: nunca hay un dato sin el. Va arriba del anillo: abajo estan los subtitulos
  TINTA(INK, CLA, R.tt(Atlas, AtlasSampler, P, 0.0, -0.695, 0.044, rd, 0.5) * saturate((T - tUN - 0.5) / 0.5) * sale)
  R.dx = dx0; R.dy = dy0; R.px = px0;
  // las cuatro lecturas: cada una entra entera cuando la voz la nombra (crece un poco y se asienta, y su marca se dibuja) y se queda. Se van en su sitio antes de que la linea se cierre
  float un = R.sm((T - tUN) / 0.5); float ud = R.sm((T - tUN + 0.35) / 0.35);
  if (ud < 1.0 && p.y > -0.12 && p.y < 0.26) {
    for (int j = 0; j < 4; j++) {
      float fj = float(j); float tj = fj < 0.5 ? tL1 : (fj < 1.5 ? tL2 : (fj < 2.5 ? tL3 : tL4)); float tn = T - tj;
      float xj = Idioma > 0.5 ? (fj < 0.5 ? -0.556 : (fj < 1.5 ? -0.263 : (fj < 2.5 ? 0.110 : 0.361))) : (fj < 0.5 ? -0.551 : (fj < 1.5 ? -0.291 : (fj < 2.5 ? -0.030 : 0.231)));
      float al = saturate(tn / 0.12) * (1.0 - ud); float cr = lerp(0.82, 1.0, R.eo(tn / 0.55)); float2 ce = float2(0.105, 0.075);
      float2 g = (p - float2(xj, 0.0) - ce) / cr + ce; R.dx = dx0 / cr; R.dy = dy0 / cr; R.px = px0 / cr;
      if (al > 0.0 && g.x > -0.02 && g.x < 0.34) {
        float3 cf = fj < 0.5 ? float3(0.2600, 0.0, 0.9000) : (fj < 1.5 ? float3(0.0, 0.2346, 0.0482) : (fj < 2.5 ? float3(0.0, 0.0409, 0.8632) : float3(0.8632, 0.0, 0.0232)));
        float dm = 0.0525 * R.sm((tn - 0.10) / 0.45);
        TINTA(cf, cf, al * saturate(0.5 - (abs(g.x - dm) - dm) / R.px) * saturate(0.5 - (abs(g.y + 0.062) - 0.0095) / R.px) * step(0.0001, dm))
        float4 r0 = fj < 0.5 ? R_FOC0 : (fj < 1.5 ? R_REL0 : (fj < 2.5 ? R_CAL0 : R_PUL0)); float4 r1 = fj < 0.5 ? R_FOC1 : (fj < 1.5 ? R_REL1 : (fj < 2.5 ? R_CAL1 : R_PUL1));
        float4 rr = Idioma > 0.5 ? r1 : r0;
        float vj = fj < 0.5 ? 47.0 : (fj < 1.5 ? 48.0 : (fj < 2.5 ? 88.0 : 68.0)); vj = floor(vj - 16.0 * (1.0 - R.eo(tn / 0.9)) + 1.1 * sin(T * 0.9 + fj * 2.0) + 0.5);
        TINTA(INK, CLA, al * max(R.tt(Atlas, AtlasSampler, g, 0.0, 0.012, 0.046, rr, 0.0), R.nn(Atlas, AtlasSampler, g, -0.006, 0.168, 0.155, R_D, CW, vj, 0.0)))
      }
    }
    R.dx = dx0; R.dy = dy0; R.px = px0;
  }
  // datos de demostracion: siempre que haya un dato a la vista
  float de = R.tt(Atlas, AtlasSampler, p, 0.0, 0.262, 0.044, rd, 0.5) * saturate((T - 0.6) / 0.5) * (1.0 - un);
  TINTA(INK, CLA, de)
}
// ---- el titulo, en tinta sobre el blanco
p = pT; R.dx = dxT; R.dy = dyT; R.px = pxT;
float te = T - tTI;
if (Tit > 0.5 && te > 0.4 && te < 4.1 && d.x > 0.5 && abs(p.x) < 0.75 && abs(p.y) < 0.3) {
  float n0 = R.eo((te - 0.45) / 0.7); float n1 = R.eo((te - 0.95) / 0.7); float fu = 1.0 - saturate((te - 3.7) / 0.4);
  float4 rn = Exp < 0.5 ? R_N0 : (Exp < 1.5 ? R_N1 : R_N2);
  float4 a0 = Exp < 0.5 ? R_S000 : (Exp < 1.5 ? R_S100 : R_S200); float4 a1 = Exp < 0.5 ? R_S001 : (Exp < 1.5 ? R_S101 : R_S201);
  float4 b0 = Exp < 0.5 ? R_S010 : (Exp < 1.5 ? R_S110 : R_S210); float4 b1 = Exp < 0.5 ? R_S011 : (Exp < 1.5 ? R_S111 : R_S211);
  float4 l0 = Idioma > 0.5 ? b0 : a0; float4 l1 = Idioma > 0.5 ? b1 : a1;
  float z = n0 * R.tt(Atlas, AtlasSampler, p, -0.480, -0.060 + 0.015 * (1.0 - n0), 0.150, rn, 0.0);
  z = max(z, n1 * max(R.tt(Atlas, AtlasSampler, p, -0.47, 0.090 + 0.015 * (1.0 - n1), 0.076, l0, 0.0), R.tt(Atlas, AtlasSampler, p, -0.47, 0.189 + 0.015 * (1.0 - n1), 0.076, l1, 0.0)));
  c = lerp(c, INT, z * fu);
}
// tramado: sin franjas en los degradados
float gr = frac(52.9829189 * frac(dot(floor(Px), float2(0.06711056, 0.00583715)))) - 0.5;
float aF = iA + a * (1.0 - iA); c = (iP + c * a * (1.0 - iA)) / max(aF, 0.001);   // la tinta encima de la luz; donde no hay luz, queda sola sobre el muro
#undef TINTA
Alpha = saturate(aF + gr * 0.012 * step(aF, 0.999) * step(0.001, aF));
return c + gr * 0.004;
