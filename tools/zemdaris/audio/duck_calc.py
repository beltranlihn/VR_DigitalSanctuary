# duck_calc.py - ZEMDARIS Breath: cada frase de los anillos contra musica + pad + plucks, con la bajada mientras habla Alma. Calculo, sin reproducir nada.
import sys, numpy as np, mezcla as m
SR = m.SR; mv = m.M['L_Zem_Breath']; pv = m.PV; mus = m.carga(m.MX + 'AmbBreath.wav')[1]
A = lambda n: m.carga(n)[1]; PAD = dict(I=A(m.DA + 'SND_PacerPadInhale_Demo.wav'), H=A(m.PB + 'PadHold.wav'), E=A(m.DA + 'SND_PacerPadExhale_Demo.wav')); PL = dict(I=A(m.PB + 'PluckInhale.wav'), H=A(m.PB + 'PluckHold.wav'), E=A(m.PB + 'PluckExhale.wav'))
F = dict(BI1='I', BI2='I', BF1='I', BF4='I', BH='H', BF2='H', BE1='E', BE2='E', BF3='E', BF5='H', BF6='E')
def env(n, dur, db, baja, sube):                       # rampa lineal de K en dB, como el BP: baja mientras habla (dur + 0,2 s), luego vuelve
    t = np.arange(n) / SR; k = np.clip(t / baja, 0, 1); f = dur + 0.2; return 10 ** (-db * np.where(t < f, k, np.clip(k[min(int(f * SR), n - 1)] - (t - f) / sube, 0, 1)) / 20)
def calc(i, l, db, baja=0.3, sube=0.8):
    p, v, _ = m.vo(i, l); x = A(p); n = len(x); r = []
    for off in (20, 50, 80, 110, 140):
        B = mus[off * SR:off * SR + n] * mv; R = np.zeros((n, 2), 'f4'); m.pon(R, PAD[F[i]], 0, pv)
        for s in range(0, n // SR + 1): m.pon(R, PL[F[i]], s, pv)
        fondo = (B + R) * env(n, n / SR, db, baja, sube)[:, None]; act = np.abs(x).max(1); w = np.convolve(act, np.ones(2400) / 2400, 'same') > 0.01   # solo los tramos con voz
        r.append(m.mide(x[w] * v)[0] - m.mide(fondo[w])[0])
    return float(np.median(r)), min(r)
if __name__ == '__main__':
    D = (0, 4, 5, 6, 7); print('frase idioma dur |', *['-%d dB' % d for d in D], '| peor tramo con el ultimo')
    for l in ('EN', 'ES'):
        for i in F: q = [calc(i, l, d) for d in D]; print(i, l, '%.1f' % (len(A(m.vo(i, l)[0])) / SR), '|', *['%+.1f' % a for a, _ in q], '| %+.1f' % q[-1][1], flush=True)
