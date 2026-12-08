// exportar_series.mjs: las curvas de la sesion de DEMOSTRACION (las mismas de web/zemdaris-lab, sin tocarla) a series.json.
//   node tools/zemdaris/resultados/exportar_series.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const aqui = path.dirname(fileURLToPath(import.meta.url)), lab = path.join(aqui, '../../../web/zemdaris-lab');
const carga = async (f) => { const s = fs.readFileSync(path.join(lab, f), 'utf8'); const tmp = path.join(process.env.TEMP || '/tmp', 'zem_' + path.basename(f).replace('.js', '.mjs')); fs.writeFileSync(tmp, s); return import(pathToFileURL(tmp)); };
const D = await carga('kit/datos.js'), S = await carga('escenas/resultados/sesion.js'), Datos = D.Datos ?? D.default;
const out = {};
for (const exp of ['breath', 'heart', 'draw']) {
  const s = S.crearSesion({ Datos }, exp), r = (p) => ({ norma: [...p.norma], inicio: p.inicio, fin: p.fin });
  out[exp] = { latidos: s.latidos, indice: r(s.indice), focus: { ...r(s.corta.focus), fin: s.focus.fin }, relax: { ...r(s.corta.relax), fin: s.relax.fin }, calm: { ...r(s.corta.calm), fin: s.calm.fin }, lpm: { fin: s.lpm.fin }, lpmLimpio: r(s.lpmLimpio), breath: { norma: [...s.breath.norma], porMin: s.breath.porMin } };
}
fs.writeFileSync(path.join(aqui, 'series.json'), JSON.stringify(out));
for (const e in out) console.log(e, out[e].latidos, out[e].indice.inicio.toFixed(1), out[e].indice.fin.toFixed(1), ['focus', 'relax', 'calm', 'lpm'].map((k) => out[e][k].fin.toFixed(1)).join(' '), out[e].breath.porMin.toFixed(2));
