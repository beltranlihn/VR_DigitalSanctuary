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
if (Cal > 0.5 && T < tVI && p.y > -0.76 && p.y < 0.46 && p.x > -0.66 && p.x < (T > tAN && T < tAF ? 1.0 : 0.66)) {
  float f = 0.0; float es = 1.0; float2 P = p;   // en tVI el indice pasa al plano que viaja al numero del HUD (ZemVueloPS)
  float2 dx0 = R.dx; float2 dy0 = R.dy; float px0 = R.px; R.dx /= es; R.dy /= es; R.px /= es;
  float sale = 1.0;
  // EL RELATO: 1) el registro: seis canales de EEG y uno de ECG, finos, corriendo. 2) la voz nombra una medida y un barrido la separa de sus canales: queda en su fila con su onda, su escala y su cifra.
  // 3) las cuatro ondas se aquietan, se juntan en un cordon y el cordon se cierra en el anillo; el naranja lo recorre: un solo numero.
  float q = R.sm((T - tAN) / 0.95); float km = R.sm((T - tAN - 0.50) / (tAF - tAN - 0.50)); float k = lerp(0.02, 1.92308, km); float yM = -0.0975; float y0 = lerp(yM, -0.63, km);
  float s0 = lerp(lerp(-0.225, -0.50, q), 0.0, km); float s1 = lerp(lerp(0.345, 0.50, q), Indice * 0.0326726, km * km);
  float2 v = P - float2(0.0, y0 + 1.0 / k); float ang = atan2(v.x, -v.y); float mid = 0.5 * (s0 + s1);
  float re = ang - mid * k; re -= 6.28319 * floor(re / 6.28319 + 0.5); float s = mid + re / k; float ra = length(v) - 1.0 / k;
  float pis = saturate(0.5 - (abs(ra) - 0.0230) / R.px) * R.sm((km - 0.92) / 0.08); TINTA(INK, CLA, 0.14 * pis)   // la pista del anillo
  float dat = 1.0 - R.sm((T - tAN + 0.15) / 0.40);   // rotulos, escalas y cifras: se van antes de que las ondas se junten
  if (dat > 0.0 && abs(P.x) < 0.64 && P.y > -0.45 && P.y < 0.23) {
    // ---- 1) el registro
    float ca = floor((P.y + 0.4075) / 0.0775); float fi = clamp(floor((P.y + 0.4075) / 0.155), 0.0, 3.0); float yf = -0.33 + 0.155 * fi;
    float tf = fi < 0.5 ? tL1 : (fi < 1.5 ? tL2 : (fi < 2.5 ? tL3 : tL4));
    float xb = lerp(-0.66, 0.66, R.sm((T - tf + 0.10) / 0.85));                          // el barrido de esta fila
    float nC = fi > 2.5 ? 6.0 : ca; float xr = lerp(-0.60, 0.60, R.sm((T - 0.30 - 0.11 * nC) / 1.55));   // la punta que escribe cada canal
    float yC = fi > 2.5 ? yf : -0.36875 + 0.0775 * ca; float aC = fi > 2.5 ? 0.090 : 0.070;
    if (P.x < xr && P.x > xb && ca >= 0.0) {
      float4 rE = fi > 2.5 ? R_EC : (nC < 0.5 || (nC > 2.5 && nC < 3.5) ? R_E0 : (nC < 1.5 || (nC > 3.5 && nC < 4.5) ? R_E1 : R_E2));
      float uu = frac((P.x + 0.58) / 1.20 + T * 0.060 + (fi > 2.5 ? 0.0 : (nC > 2.5 ? 0.37 + 0.03 * nC : 0.0)));
      { float e1 = R.pz(Atlas, AtlasSampler, float2(0.005 + uu * 1.20, P.y), float2(0.0, yC - 0.5 * aC), float2(1.21, aC), rE);
        TINTA(INK, CLA, e1 * smoothstep(-0.60, -0.55, P.x) * (1.0 - smoothstep(0.55, 0.60, P.x))) }
    }
    if (xr > -0.599 && xr < 0.599 && xb < xr) TINTA(INK, CLA, saturate(0.5 - (abs(P.x - xr) - 0.0016) / R.px) * saturate(0.5 - (abs(P.y - yC) - 0.5 * aC + 0.006) / R.px) * 0.55)
    // ---- 2) la fila
    float3 cf = fi < 0.5 ? float3(0.2600, 0.0, 0.9000) : (fi < 1.5 ? float3(0.0, 0.2346, 0.0482) : (fi < 2.5 ? float3(0.0, 0.0409, 0.8632) : float3(0.8632, 0.0, 0.0232)));
    if (xb > -0.655) {
      float tn = T - tf; float ve = step(P.x, xb) * dat; float2 g = P - float2(0.0, yf);
      float4 r0 = fi < 0.5 ? R_FOC0 : (fi < 1.5 ? R_REL0 : (fi < 2.5 ? R_CAL0 : R_PUL0)); float4 r1 = fi < 0.5 ? R_FOC1 : (fi < 1.5 ? R_REL1 : (fi < 2.5 ? R_CAL1 : R_PUL1)); float4 rr = Idioma > 0.5 ? r1 : r0;
      float vj = fi < 0.5 ? 47.0 : (fi < 1.5 ? 48.0 : (fi < 2.5 ? 88.0 : 68.0)); float vv = vj * R.eo((tn - 0.10) / 1.1) + 1.1 * sin(T * 0.9 + fi * 2.0) * R.sm((tn - 1.2) / 0.5);
      TINTA(INK, CLA, ve * max(R.tt(Atlas, AtlasSampler, g, -0.580, -0.004, 0.046, rr, 0.0), R.nn(Atlas, AtlasSampler, g, 0.586, 0.048, 0.138, R_D, CW, clamp(floor(vv + 0.5), 0.0, 99.0), 1.0)))
      // la escala: 25 marcas finas, llenas hasta el valor (pulso: de 40 a 120)
      float ni = (g.x + 0.578) / 0.0112; float id = floor(ni); float ll = fi > 2.5 ? (vv - 40.0) / 80.0 : vv / 100.0;
      if (id >= 0.0 && id < 25.0) { float on = step(id + 0.5, ll * 25.0); float hh = lerp(0.0085, 0.0125, on);
        TINTA(lerp(INK, cf, on), lerp(CLA, cf, on), ve * lerp(0.26, 1.0, on) * saturate(0.5 - (abs(ni - id - 0.5) * 0.0112 - 0.0021) / R.px) * saturate(0.5 - (abs(g.y - 0.033) - hh) / R.px)) }
      TINTA(INK, CLA, 0.20 * ve * step(fi, 2.5) * saturate(0.5 - (abs(g.y - 0.0775) - 0.0009) / R.px) * step(abs(P.x), 0.585))       // el renglon
      TINTA(cf, cf, (1.0 - R.sm((xb - 0.45) / 0.2)) * saturate(0.5 - (abs(P.x - xb) - 0.0030) / R.px) * step(abs(g.y), 0.068))      // el barrido
      float es2 = (xb - P.x) / 0.16; TINTA(cf, cf, 0.20 * (1.0 - R.sm((xb - 0.45) / 0.2)) * step(0.0, es2) * saturate(1.0 - es2) * saturate(1.0 - es2) * step(abs(g.y), 0.068))
    }
  }
  // ---- las cuatro ondas, en la coordenada que se curva (s a lo largo, ra a traves): de fila a cordon, de cordon a anillo
  if (T > tAF) TINTA(AMB, AMB, saturate(0.5 - (abs(ra) - 0.0230) / R.px) * saturate((s - s0) / R.px + 0.5) * saturate((s1 - s) / R.px + 0.5))   // ya es un solo anillo
  if (T > tL1 - 0.1 && T <= tAF && abs(ra) < 0.32 && s > s0 - 0.03 && s < s1 + 0.04) {
    float an = lerp(0.0029, 0.00590, q); float aq = 1.0 - q;
    float na = saturate((lerp(-0.56, Indice * 0.0326726 + 0.05, R.sm((T - tAN - 0.75) / 1.0)) - s) / 0.012 + 0.5) * step(0.0001, T - tAN - 0.75); na = max(na, step(tAN + 1.75, T));
    if (q > 0.97) TINTA(AMB, AMB, na * saturate(0.5 - (abs(ra) - 0.0222) / R.px) * saturate((s - s0) / R.px + 0.5) * saturate((s1 - s) / R.px + 0.5))
    for (int j = 0; j < 4; j++) {
      float fj = float(j); float tj = fj < 0.5 ? tL1 : (fj < 1.5 ? tL2 : (fj < 2.5 ? tL3 : tL4)); float of = lerp(0.2325 - 0.155 * fj, 0.01725 - 0.0115 * fj, q);
      float y = ra - of; float xw = lerp(-0.66, 0.66, R.sm((T - tj + 0.10) / 0.85));
      if (abs(y) < 0.070 * aq + 0.012 && (s < xw || xw > 0.655)) {
        float3 cj = fj < 0.5 ? float3(0.2600, 0.0, 0.9000) : (fj < 1.5 ? float3(0.0, 0.2346, 0.0482) : (fj < 2.5 ? float3(0.0, 0.0409, 0.8632) : float3(0.8632, 0.0, 0.0232)));
        float su = s + T * 0.10; float bor = lerp(R.sm((s - s0) / 0.05), saturate((s - s0) / R.px + 0.5), q) * step(s, s1 + R.px); float3 ct = lerp(cj, AMB, na);
        // la envolvente: cuanta energia tiene la banda
        if (fj < 2.5 && aq > 0.02) { float en = R.env(su, fj) * aq; float z = abs(y) / (en + 0.0060); TINTA(cj, cj, (0.07 + 0.20 * z * z) * aq * bor * step(s, s1) * saturate((1.0 - z) * (en + 0.0060) / R.px + 0.5)) }
        // el trazo, horneado; al aquietarse se vuelve un hilo
        float ca = 0.0; float4 rB = fj < 0.5 ? R_B0 : (fj < 1.5 ? R_B1 : (fj < 2.5 ? R_B2 : R_EC)); float hB = fj < 2.5 ? rB.w / 1300.0 : 0.0945;
        if (aq > 0.02) { float u0 = frac(su / 1.2) * 1.2; R.dx = float2(R.px, 0.0); R.dy = float2(0.0, R.px); ca = R.pz(Atlas, AtlasSampler, float2(u0 + 0.005, fj < 2.5 ? y : -y), float2(0.0, -0.5 * hB * aq), float2(1.21, hB * aq), rB) * R.sm(aq * 4.0); R.dx = dx0; R.dy = dy0; }
        ca = max(ca, saturate(0.5 - (abs(y) - an) / R.px) * R.sm((q - 0.25) / 0.45));
        TINTA(ct, ct, bor * ca * saturate((s1 - s) / R.px + 0.5))
        // la punta: el ahora
        if (q < 0.5 && xw > s1 && abs(s - s1) < 0.032) { float dp = length(float2(s - s1, y - aq * R.banda(s1 + T * 0.10, fj))); float pu = frac(T * 1.13 + 0.25 * fj); float ap = (1.0 - saturate(q * 4.0)) * R.sm((T - tj - 0.45) / 0.25);
          TINTA(cj, cj, 0.35 * ap * (1.0 - pu) * saturate(0.5 - (dp - 0.009 - 0.016 * pu) / R.px)) TINTA(cj, cj, ap * saturate(0.5 - (dp - 0.0092) / R.px)) }
      }
    }
  }
  // ---- el indice: la cifra, su nombre y una graduacion fina de 100 marcas por dentro del anillo
  float q1 = saturate((T - tCU) / 0.4) * sale;
  if (q1 > 0.0) {
    float cu = Indice * R.eo((T - tCU) / (tCF - tCU)); float n = clamp(floor(cu + 0.5), 0.0, 99.0);
    TINTA(INK, CLA, q1 * R.nn(Atlas, AtlasSampler, P, 0.0, 0.090, 0.420, R_D, CW, n, 0.5))
    float4 rh = Idioma > 0.5 ? R_HAR1 : R_HAR0;
    TINTA(INK, CLA, saturate((T - tNO) / 0.4) * (1.0 - f) * R.tt(Atlas, AtlasSampler, P, 0.0, -0.300, 0.074, rh, 0.5))
    float2 w = P - float2(0.0, -0.11); float rw = length(w); float aw = atan2(w.x, -w.y); aw = aw < 0.0 ? aw + 6.28319 : aw; float gw = aw / 0.0628319; float gi = floor(gw + 0.5); float ma = step(abs(gi / 10.0 - floor(gi / 10.0 + 0.5)), 0.01); float ll = step(gi, cu + 0.5);
    float lar = lerp(0.0085, 0.0165, ma); float rm = 0.474 - lar;   // se van antes de que el indice viaje al HUD
    TINTA(INK, CLA, R.sm((T - tAF + 0.15) / 0.45) * R.sm((tVI - 0.25 - T) / 0.4) * lerp(0.28, 0.85, ll) * saturate(0.5 - (abs(gw - gi) * 0.0628319 * rw - lerp(0.0014, 0.0022, ma)) / R.px) * saturate(0.5 - (abs(rw - rm) - lar) / R.px))
  }
  float4 rd = Idioma > 0.5 ? R_DEM1 : R_DEM0;   // el rotulo viaja con el indice: nunca hay un dato sin el. Va arriba del anillo: abajo estan los subtitulos
  TINTA(INK, CLA, R.tt(Atlas, AtlasSampler, P, 0.0, -0.695, 0.044, rd, 0.5) * saturate((T - tUN - 0.5) / 0.5) * sale)
  R.dx = dx0; R.dy = dy0; R.px = px0; float un = R.sm((T - tUN) / 0.5);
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
  TINTA(INT, INT, z * fu)
}
// FIN TINTA
#undef TINTA
Alpha = saturate(iA);
return iP / max(iA, 0.001);
