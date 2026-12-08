// NomPS - M_ZemMenuNom_SC (unlit, TRANSLUCIDO): el nombre de UNA figura al pie de ella. Tres planos (Nombres, NombreC, NombreB) muestran cada uno su parte de la textura de 224 x 28 cm.
// Cual = 0 ENTERING, 1 RECOGNIZING, 2 SURROUNDING (72 x 14 cm de la textura). Nom (x, y, z) = opacidad de cada uno.
float k = Cual < 0.5 ? Nom.x : (Cual < 1.5 ? Nom.y : Nom.z);
float2 u = float2(0.5 + ((Cual - 1.0) * 0.749 + (UV.x - 0.5) * 0.72) / 2.24, 0.4004 + (UV.y - 0.5) * 0.5);
float t = TexN.SampleBias(TexNSampler, u, -0.7).r;   // la textura va con NeverStream: el plano muestra un tercio de ella y la carga por partes traia un mip borroso
// un halo oscuro y suave: sobre el suelo azul y sobre la mancha de color la letra se lee igual que sobre lo oscuro
float h = TexN.SampleLevel(TexNSampler, u, 4.0).r + TexN.SampleLevel(TexNSampler, u, 5.0).r; float bo = smoothstep(0.5, 0.36, abs(UV.x - 0.5)) * smoothstep(0.5, 0.3, abs(UV.y - 0.5));
h = saturate(h * 0.9) * 0.85 * bo;
float a = t + h * (1.0 - t); Alpha = a * k;
return Hueso * (t / max(a, 0.001));
