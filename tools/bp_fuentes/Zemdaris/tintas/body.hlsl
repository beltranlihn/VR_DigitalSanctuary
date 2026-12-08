// ZemResultadosPS - M_ZemResultados (unlit, translucido): la lamina del panel aprobado + los RESULTADOS de una experiencia.
// Composicion = web/zemdaris-lab/escenas/resultados/lienzo.js, en CM REALES del panel a escala 1,2 (157,2 x 82,8).
// UV = ventana 0..1, (0,0) arriba a la izquierda. Atlas: T_ZemResultadosAtlas (cobertura en R; textos, cifras y curvas horneadas).
// Exp 0 Entering (respiracion), 1 Surrounding (dibujo), 2 Recognizing (latido). Idioma 0 EN, 1 ES. T = s desde que entra el contenido.
// Cifra = numero de la experiencia (por min / trazos / latidos). IdxIni, IdxFin = indice. TC = T en que empieza el cierre (grande = nunca).
// Datos de DEMOSTRACION: el rotulo entra con la primera cifra y se va con la ultima. Salida = color; Alpha = opacidad.
struct ZR {
  float2 dx; float2 dy; float px; float2 at;
  float eo(float x) { x = 1.0 - saturate(x); return 1.0 - x * x * x; }
  float es(float x) { x = saturate(x); return x * x * (3.0 - 2.0 * x); }
  // pieza del atlas en la caja o..o+s (cm)
  float pz(Texture2D tx, SamplerState ss, float2 p, float2 o, float2 s, float4 r) {
    float2 q = (p - o) / s;
    if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) return 0.0;
    float2 k = r.zw / (s * at);
    return tx.SampleGrad(ss, (r.xy + q * r.zw) / at, dx * k, dy * k).r;
  }
  // texto: x izquierda, y linea base, em = cuerpo (cm), k = entrada (sube desde su linea)
  float ancho(float em, float4 r) { return em * 1.26 * r.z / r.w; }
  float txt(Texture2D tx, SamplerState ss, float2 p, float x, float y, float em, float4 r, float k) {
    if (k <= 0.0) return 0.0;
    float2 o = float2(x, y - 0.98 * em);
    float m = step(o.y, p.y) * step(p.y, y + 0.28 * em);
    return m * pz(tx, ss, p, o + float2(0.0, (1.0 - eo(k)) * 1.3 * em), float2(ancho(em, r), 1.26 * em), r) * saturate(k * 4.0);
  }
  // cifra tabular: g 0..9, 10 = punto. cw = ancho de celda en px del atlas, av = avance en cm
  float gl(Texture2D tx, SamplerState ss, float2 p, float xc, float y, float em, float4 r, float cw, float g) {
    float w = cw / r.w * 1.26 * em;
    return pz(tx, ss, p, float2(xc - 0.5 * w, y - 0.98 * em), float2(w, 1.26 * em), float4(r.x + g * cw, r.y, cw, r.w));
  }
  // numero entero (dec 0) o con un decimal (dec 1), borde DERECHO en xr. n = digitos
  float cuantos(float v) { return v >= 999.5 ? 4.0 : (v >= 99.5 ? 3.0 : (v >= 9.5 ? 2.0 : 1.0)); }
  float num(Texture2D tx, SamplerState ss, float2 p, float xr, float y, float em, float4 r, float cw, float av, float v, float dec, float k) {
    if (k <= 0.0 || p.y < y - em || p.y > y + 0.3 * em || p.x > xr + em) return 0.0;
    float y2 = y + (1.0 - eo(k)) * 1.3 * em; float a = 0.0; float x = xr;
    float n = floor(v * (dec > 0.5 ? 10.0 : 1.0) + 0.5);
    if (dec > 0.5) { a = gl(tx, ss, p, x - 0.5 * av, y2, em, r, cw, fmod(n, 10.0)); x -= av; a = max(a, gl(tx, ss, p, x - 0.22 * av, y2, em, r, cw, 10.0)); x -= 0.44 * av; n = floor(n / 10.0 + 0.001); }
    for (int i = 0; i < 4; i++) {
      if (i == 0 || n > 0.5) { a = max(a, gl(tx, ss, p, x - 0.5 * av, y2, em, r, cw, fmod(n, 10.0))); x -= av; n = floor(n / 10.0 + 0.001); }
    }
    return a * saturate(k * 4.0);
  }
  float disco(float2 p, float2 c, float r) { return r < 0.01 ? 0.0 : saturate(0.5 - (length(p - c) - r) / px); }
  // curva horneada (margen 0,6 cm) que se revela hasta k
  float cur(Texture2D tx, SamplerState ss, float2 p, float2 o, float2 s, float4 r, float k) {
    return k <= 0.0 ? 0.0 : pz(tx, ss, p, o - 0.6, s + 1.2, r) * saturate((o.x + s.x * k * 1.02 - p.x) / 0.25);
  }
  // curva periodica que corre: f = corrimiento 0..1
  float rio(Texture2D tx, SamplerState ss, float2 p, float2 o, float2 s, float4 r, float k, float f) {
    if (k <= 0.0 || p.x < o.x || p.x > o.x + s.x * k) return 0.0;
    float u = frac((p.x - o.x) / s.x + f);
    float2 q = float2(o.x + u * s.x, p.y);
    return pz(tx, ss, q, o - 0.6, s + 1.2, r) * saturate((p.x - o.x) / 0.3) * saturate((o.x + s.x * k - p.x) / 0.3);
  }
};
ZR R;
float2 W = float2(157.2, 82.8);
// la curva del panel se compensa aca: vistas desde la persona, las lineas quedan rectas (lienzo.js: curvar)
float2 p = UV * W;
float sc = 1.0 - 1.2 * (1.0 - cos((p.x - 78.6) / 180.0));
p.y = 36.4 + (p.y - 36.4) / sc;
R.at = ATS; R.dx = ddx(p); R.dy = ddy(p); R.px = max(max(length(R.dx), length(R.dy)), 0.0005);
float3 INK = float3(0.0242, 0.0222, 0.0203); float3 NOTA = float3(0.0685, 0.0630, 0.0578);
float3 AMB = float3(0.4452, 0.1559, 0.0024); float3 ROSA = float3(0.4233, 0.0284, 0.0762);
float3 CE = Exp < 0.5 ? float3(0.1022, 0.0802, 0.5776) : (Exp < 1.5 ? float3(0.0160, 0.2874, 0.1441) : ROSA);
float3 c = Color; float a = Opacity; float m = 0.0;
bool esp = Idioma > 0.5;
// barrido de luz al despertar
float sw = T * 150.0 - 30.0 - (p.x * 0.85 + p.y * 0.45);
c = lerp(c, float3(1.0, 1.0, 1.0), exp(-sw * sw / 70.0) * 0.5 * step(0.0, T));
float S = T - TC;                                         // s desde el cierre
float vI = 1.0 - R.es((S - 0.55) / 0.4); float vE = 1.0 - R.es((S - 0.35) / 0.4); float vL = 1.0 - R.es((S - 0.15) / 0.4); float vO = 1.0 - R.es(S / 0.4);
float XT = 15.6; float X5 = 80.4; float XR = 141.6;
if (p.y > 60.0 && S < 1.2) {
  // ---- 4 - actividad cerebral al pie + "Demo data", siempre
  float4 rd = esp ? R_DEMO_S : R_DEMO_E;
  m = R.txt(Atlas, AtlasSampler, p, XR - R.ancho(3.6, rd), 65.4, 3.6, rd, (T - 0.5) / 0.8) * vI;
  m = max(m, R.txt(Atlas, AtlasSampler, p, XT, 65.4, 3.6, esp ? R_EEG_S : R_EEG_E, (T - 7.4) / 0.8) * vO);
  c = lerp(c, NOTA, m); a = lerp(a, 0.98, m);
  m = R.rio(Atlas, AtlasSampler, p, float2(XT, 67.65), float2(126.0, 5.25), R_ONDA, R.eo((T - 7.7) / 1.9), T / 6.0) * vO;
  c = lerp(c, INK, m); a = lerp(a, 0.98, m);
} else if (p.x < 78.0 && S < 1.2) {
  // ---- 1 - el indice: rotulo, cifra muy grande, su curva y de donde partio
  float k = R.eo((T - 0.8) / 2.6); float ya = 34.65; float alto = 15.0;
  m = R.disco(p, float2(12.6, 11.0), 0.8 * R.eo((T - 0.3) / 0.6)) * vI;
  c = lerp(c, AMB, m); a = lerp(a, 0.98, m);
  m = R.txt(Atlas, AtlasSampler, p, XT, 12.15, 3.6, esp ? R_IND_S : R_IND_E, (T - 0.3) / 0.8);
  float v = lerp(IdxIni, IdxFin, k); float avB = 12.6;
  m = max(m, R.num(Atlas, AtlasSampler, p, XT - 0.9 + avB * R.cuantos(v), 30.15, 20.0, R_DB, CWB, avB, v, 0.0, (T - 0.42) / 0.8));
  m *= vI; c = lerp(c, INK, m); a = lerp(a, 0.98, m);
  if (p.y > 33.0 && p.y < 51.0) {
    float4 rc = Exp < 0.5 ? R_I0 : (Exp < 1.5 ? R_I1 : R_I2); float4 rf = Exp < 0.5 ? R_IF0 : (Exp < 1.5 ? R_IF1 : R_IF2);
    float2 o = float2(XT, ya); float2 s = float2(54.9, alto);
    float f = R.pz(Atlas, AtlasSampler, p, o, s, rf) * step(p.x, XT + 54.9 * k) * 0.3 * vI;
    c = lerp(c, AMB, f); a = lerp(a, max(a, 0.8), f);
    m = R.cur(Atlas, AtlasSampler, p, o, s, rc, k);
    // la sesion vuelve a pasar: una luz recorre la curva cada 9 s
    float q = (p.x - XT) / 54.9 - frac((T - 8.0) / 9.0) * 1.3 + 0.1; float vida = exp(-q * q * 160.0) * step(8.0, T);
    m *= vI; c = lerp(c, lerp(AMB, float3(1.0, 0.82, 0.5), vida * 0.8), m); a = lerp(a, 0.98, m);
  }
  if (p.y > 50.0) {
    float4 r1 = esp ? R_INI_S : R_INI_E; float4 r2 = esp ? R_FIN_S : R_FIN_E; float av = 2.62;
    float x1 = XT + R.ancho(3.6, r1) + 1.2; float x2 = x1 + av * 2.0 + 4.0; float x3 = x2 + R.ancho(3.6, r2) + 1.2;
    float k1 = (T - 0.9) / 0.8; float k2 = (T - 3.0) / 0.8;
    m = max(R.txt(Atlas, AtlasSampler, p, XT, 54.15, 3.6, r1, k1), R.txt(Atlas, AtlasSampler, p, x2, 54.15, 3.6, r2, k2));
    m = max(m, R.num(Atlas, AtlasSampler, p, x1 + av * 2.0, 54.15, 4.0, R_DS, CWS, av, IdxIni, 0.0, k1)) * vI;
    c = lerp(c, NOTA, m); a = lerp(a, 0.98, m);
    m = R.num(Atlas, AtlasSampler, p, x3 + av * 2.0, 54.15, 4.0, R_DS, CWS, av, IdxFin, 0.0, k2) * vI;
    c = lerp(c, INK, m); a = lerp(a, 0.98, m);
  }
} else if (p.y < 32.2 && S < 1.2) {
  // ---- 2 - lo propio de la experiencia
  float k = R.eo((T - 3.6) / 2.4); float kt = (T - 3.3) / 0.8;
  m = R.txt(Atlas, AtlasSampler, p, X5, 12.15, 3.6, Exp < 0.5 ? R_X0 : (Exp < 1.5 ? R_X1 : R_X2), kt) * vE;
  c = lerp(c, INK, m); a = lerp(a, 0.98, m);
  if (Exp > 0.5 && Exp < 1.5) {
    // SURROUNDING: la cuenta real a la derecha y, debajo, sus trazos como una partitura: cada uno entra en su momento, en su tinta
    float4 ru = esp ? R_U1_S : R_U1_E; if (abs(Cifra - 1.0) < 0.5) ru.z = esp ? 236.0 : 278.0; float xu = XR - R.ancho(3.6, ru);
    m = R.txt(Atlas, AtlasSampler, p, xu, 12.15, 3.6, ru, kt - 0.15) * vE; c = lerp(c, NOTA, m); a = lerp(a, 0.98, m);
    m = R.num(Atlas, AtlasSampler, p, xu - 1.2, 12.15, 4.0, R_DS, CWS, 2.62, Cifra * k, 0.0, kt - 0.15) * vE; c = lerp(c, INK, m); a = lerp(a, 0.98, m);
    if (p.y > 14.0) {
      float n = clamp(Cifra, 0.0, 22.0);
      for (int i = 0; i < 22; i++) {
        float fi = float(i);
        if (fi < n) {
          float h1 = frac(fi * 0.618034 + 0.31); float h2 = frac(fi * 0.754878 + 0.12); float h3 = frac(fi * 0.569840 + 0.47);
          float L = lerp(7.0, 17.0, h3) * lerp(1.25, 1.0, n / 22.0); float x0 = X5 + 0.6 + (60.0 - L) * (fi + 0.5 * h2) / max(n, 1.0);
          float t0 = fi / max(n, 1.0) * 0.86; float ll = L * saturate((k - t0) / 0.14);
          if (ll > 0.01 && p.x > x0 - 1.0 && p.x < x0 + L + 1.0) {
            float u = clamp(p.x - x0, 0.0, ll); float w = lerp(0.18, 0.42, h2); float fa = h3 * 6.2832; float am = lerp(0.8, 2.6, h1);
            float yy = 16.9 + 11.8 * h1 + am * (sin(u * w + fa)); float sl = am * w * cos(u * w + fa);
            float d = length(float2(p.x - x0 - u, (p.y - yy) / sqrt(1.0 + sl * sl))) - 0.26;
            float g = fmod(fi * 3.0 + floor(h3 * 2.0), 4.0);
            float3 ct = g < 0.5 ? float3(0.479, 0.141, 0.069) : (g < 1.5 ? float3(0.485, 0.254, 0.027) : (g < 2.5 ? float3(0.112, 0.275, 0.147) : float3(0.078, 0.188, 0.434)));
            if (TinA.x > -0.5) {
              // la tinta que uso la persona: TinA y TinB llevan 4 trazos por canal, en base 4 (tecla de la paleta 0..3)
              float jt = floor(fi * 0.25 + 0.01); float q = jt < 0.5 ? TinA.x : (jt < 1.5 ? TinA.y : (jt < 2.5 ? TinA.z : (jt < 3.5 ? TinB.x : (jt < 4.5 ? TinB.y : TinB.z))));
              float kt4 = fi - jt * 4.0; q = floor((q + 0.25) / (kt4 < 0.5 ? 1.0 : (kt4 < 1.5 ? 4.0 : (kt4 < 2.5 ? 16.0 : 64.0)))); g = q - 4.0 * floor(q * 0.25);
              ct = g < 0.5 ? float3(0.768, 0.807, 0.753) : (g < 1.5 ? float3(0.392, 0.644, 0.521) : (g < 2.5 ? float3(0.270, 0.552, 0.658) : float3(0.017, 0.058, 0.050)));
              // los claros se pierden en el papel: filo fino de su mismo tono, mas oscuro
              m = saturate(0.5 - (d - 0.09) / R.px) * vE; c = lerp(c, ct * (g < 0.5 ? 0.36 : 0.62), m); a = lerp(a, 0.98, m);
            }
            m = saturate(0.5 - d / R.px) * vE; c = lerp(c, ct, m); a = lerp(a, 0.98, m);
          }
        }
      }
    }
  } else {
    // ENTERING: la respiracion de la sesion, cada vez mas lenta y honda. RECOGNIZING: el registro del latido (ECG), que sigue corriendo
    float2 o = float2(99.0, 15.15); float2 s = float2(42.6, 15.75); bool b = Exp < 0.5;
    float v = b ? lerp(Cifra + 3.9, Cifra, k) : Cifra * k; float n = b ? R.cuantos(v) + 1.44 : R.cuantos(v);
    m = R.num(Atlas, AtlasSampler, p, X5 - 0.3 + 4.55 * n, 20.4, 7.2, R_DB, CWB, 4.55, v, b ? 1.0 : 0.0, kt - 0.15) * vE;
    c = lerp(c, INK, m); a = lerp(a, 0.98, m);
    m = R.txt(Atlas, AtlasSampler, p, X5, 25.4, 3.6, b ? (esp ? R_U0_S : R_U0_E) : (esp ? R_U2_S : R_U2_E), kt - 0.3) * vE;
    c = lerp(c, NOTA, m); a = lerp(a, 0.98, m);
    if (p.x > 98.0) {
      if (b) {
        float f = R.pz(Atlas, AtlasSampler, p, o, s, R_RESPF) * step(p.x, o.x + s.x * k) * 0.28 * vE; c = lerp(c, CE, f); a = lerp(a, max(a, 0.8), f);
        m = R.cur(Atlas, AtlasSampler, p, o, s, R_RESP, k) * vE;
      } else m = R.rio(Atlas, AtlasSampler, p, o, s, R_ECGA, k, T / 7.6) * vE;
      c = lerp(c, CE, m); a = lerp(a, 0.98, m);
    }
  }
} else if (S < 1.2) {
  // ---- 3 - cuatro lecturas: nombre, trazo corto y valor final (se evalua solo la fila del pixel)
  float fi = clamp(floor((p.y - 32.15) / 6.0), 0.0, 3.0); float yb = 36.15 + 6.0 * fi; float t0 = 5.4 + 0.45 * fi;
  float4 rn = fi < 0.5 ? (esp ? R_L0_S : R_L0_E) : (fi < 1.5 ? (esp ? R_L1_S : R_L1_E) : (fi < 2.5 ? (esp ? R_L2_S : R_L2_E) : (esp ? R_L3_S : R_L3_E)));
  float vf = fi < 0.5 ? (Exp < 0.5 ? 50.0 : (Exp < 1.5 ? 52.0 : 58.0)) : (fi < 1.5 ? (Exp < 1.5 ? 53.0 : 54.0) : (fi < 2.5 ? 92.0 : 64.0));
  m = R.txt(Atlas, AtlasSampler, p, X5, yb, 3.6, rn, (T - t0) / 0.8);
  m = max(m, R.num(Atlas, AtlasSampler, p, XR, yb, 4.0, R_DS, CWS, 2.62, vf, 0.0, (T - t0 - 0.3) / 0.8)) * vL;
  c = lerp(c, INK, m); a = lerp(a, 0.98, m);
  if (p.x > 108.0 && p.x < 127.5) {
    float k = R.eo((T - t0 - 0.2) / 1.2); float2 o = float2(112.5, yb - 3.0); float3 cc = INK;
    if (fi > 2.5) { m = R.rio(Atlas, AtlasSampler, p, float2(112.5, yb - 4.1), float2(12.6, 5.4), R_ECGB, k, T / 1.875); cc = ROSA; }
    else {
      float2 s = float2(12.6, 3.0);
      float4 rt = Exp < 0.5 ? (fi < 0.5 ? R_T00 : (fi < 1.5 ? R_T01 : R_T02)) : (Exp < 1.5 ? (fi < 0.5 ? R_T10 : (fi < 1.5 ? R_T11 : R_T12)) : (fi < 0.5 ? R_T20 : (fi < 1.5 ? R_T21 : R_T22)));
      m = R.cur(Atlas, AtlasSampler, p, o, s, rt, k);
    }
    m *= vL; c = lerp(c, cc, m); a = lerp(a, 0.98, m);
  }
}
if (S > 0.6) {
  // ---- el cierre: una sola frase
  float x = 78.6 - 0.5 * R.ancho(7.2, esp ? R_G1_S : R_G1_E);
  m = max(R.txt(Atlas, AtlasSampler, p, x, 39.0, 7.2, esp ? R_G1_S : R_G1_E, (S - 0.9) / 0.8), R.txt(Atlas, AtlasSampler, p, x, 47.4, 7.2, esp ? R_G2_S : R_G2_E, (S - 1.0) / 0.8));
  c = lerp(c, INK, m); a = lerp(a, 0.98, m);
}
Alpha = a;
c += (frac(dot(Px, float2(0.7548776662, 0.5698402910))) - 0.5) * 2.0 / 255.0;
return c;
