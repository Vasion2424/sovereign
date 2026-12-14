"""Long horizon: plateau slope by linear regression with CI (TK-0B0B385D7FA7).

Read-only on experimentos/resultados_largo/ and notas/02b_horizonte_largo.md.
Writes only to notas/verif_mat/ (output is redirected there).

Run:
  py -3.13 -X utf8 notas/verif_mat/largo_meseta.py > notas/verif_mat/largo_meseta_salida.txt

Method:
  (a) OLS linear regression of acc100 against the cycle over the segments 900-1200 and 1200-1500 (endpoints included),
      on the mean across seeds (Student t CI, df = n-2) and per seed.
      Mean of per-seed slopes: bootstrap CI across seeds (8 seeds, B = 10000, seed 20261213).
      As a control for the series autocorrelation, a t CI with variance inflated by (1+rho)/(1-rho),
      rho = lag-1 autocorrelation of the residuals of the mean (AR(1) approximation).
  (b) If the CI includes 0 and the estimated gain over 300 cycles = 3 x slope per 100 cycles (pp of acc100),
      against the final level = mean across seeds of acc100 at cycle 1500.
  (c) Recomputes the per-seed and per-level table of notas/02b (section 3), its means, and the plateau table (section 6),
      and compares them with the values written in the note and with resumen_semilla_nivel.csv.
  (d) Plateau criterion per segment (bootstrap CI across seeds, the most honest since seeds are independent units):
        flat   : CI includes 0 and |gain over 300 cycles| < 1 pp
        rising : CI above 0
        falling: CI below 0
        ambiguous: CI includes 0 but |gain over 300 cycles| >= 1 pp
      "plateau from ~900" = sustained if both segments are flat; partial if only 1200-1500 is; no otherwise.
      Sensitivity: mean slope without seed 47 (ON_full affected).
"""
import csv
import hashlib
import os
import re
import sys
from collections import defaultdict

import warnings
warnings.filterwarnings("ignore", message="A NumPy version")  # numpy/scipy version warning
import numpy as np
from scipy import stats

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
EXP = os.path.join(BASE, "experimentos", "resultados_largo")
CSV_ACC = os.path.join(EXP, "acc100_por_ciclo.csv")
CSV_RES = os.path.join(EXP, "resumen_semilla_nivel.csv")
NOTA_02B = os.path.join(BASE, "notas", "02b_horizonte_largo.md")

SEED_BOOT = 20261213
B_BOOT = 10000
BRAZOS = ["OFF", "ON100", "ON_full"]
NIVELES = [70, 90]
TRAMOS = [(900, 1200), (1200, 1500)]
FIN = 1500
UMBRAL_PP = 1.0
SEED_SENS = 47


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path):
    return os.path.relpath(path, BASE).replace(os.sep, "/")


def cargar_acc(path):
    serie = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = (int(r["nivel_pct"]), r["brazo"], int(r["semilla"]))
            serie[k][int(r["post_ciclo"])] = float(r["acc100"])
    return serie


def cargar_resumen(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = (int(r["nivel_pct"]), r["brazo"], int(r["semilla"]))
            txt = r["ciclos_hasta_90"].strip()
            out[k] = {
                "pre": float(r["acc100_pre"]),
                "fin": float(r["acc100_fin"]),
                "rec": float(r["recuperacion_pct"]),
                "c90": int(float(txt)) if re.fullmatch(r"\d+(\.0+)?", txt) else None,
            }
    return out


def ols(x, y):
    n = len(x)
    xm, ym = x.mean(), y.mean()
    sxx = ((x - xm) ** 2).sum()
    b = ((x - xm) * (y - ym)).sum() / sxx
    a = ym - b * xm
    res = y - (a + b * x)
    s2 = (res ** 2).sum() / (n - 2)
    se = np.sqrt(s2 / sxx)
    rho = np.corrcoef(res[:-1], res[1:])[0, 1]
    return b, se, rho


def boot_ci(vals):
    rng = np.random.default_rng(SEED_BOOT)
    idx = rng.integers(0, len(vals), size=(B_BOOT, len(vals)))
    means = vals[idx].mean(axis=1)
    return np.percentile(means, 2.5), np.percentile(means, 97.5)


def clasifica(lo, hi, gain):
    if lo <= 0 <= hi and abs(gain) < UMBRAL_PP:
        return "plana"
    if lo > 0:
        return "sube"
    if hi < 0:
        return "baja"
    return "ambigua"


def fmt(x, d=4):
    return f"{x:.{d}f}"


def parse_nota(path):
    f_ = lambda s: float(s.replace(",", "."))
    filas, medias, meseta = {}, {}, {}
    nivel = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if "**Nivel 70 %**" in line:
                nivel = 70
            elif "**Nivel 90 %**" in line:
                nivel = 90
            m = re.match(r"^\| (\d+) \| (OFF|ON100|ON_full) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (\d+|no alcanza) \|", line)
            if m and nivel is not None:
                filas[(nivel, m.group(2), int(m.group(1)))] = {
                    "pre": f_(m.group(3)), "fin": f_(m.group(4)), "rec": f_(m.group(5)),
                    "c90": None if m.group(6) == "no alcanza" else int(m.group(6)),
                }
            m = re.match(r"^\| (70|90) \| (OFF|ON100|ON_full) \| ([\d,]+) ± ([\d,]+) \| ([\d,]+) \| (\d+)/8[^|]*\| (\d+) ± (\d+) \|", line)
            if m:
                medias[(int(m.group(1)), m.group(2))] = {
                    "rec_m": f_(m.group(3)), "rec_sd": f_(m.group(4)), "fin_m": f_(m.group(5)),
                    "n_alc": int(m.group(6)), "c_m": int(m.group(7)), "c_sd": int(m.group(8)),
                }
            m = re.match(r"^\| (70|90) \| (OFF|ON100|ON_full) \| ([\d,]+) \| ([\d,]+) \| ([+\-−]?[\d,]+) \| ([+\-− ]+) \|", line)
            if m:
                sg = []
                for tok in m.group(6).split():
                    sg.append(1 if tok == "+" else -1 if tok in ("-", "−") else 0)
                meseta[(int(m.group(1)), m.group(2))] = {
                    "last": f_(m.group(3)), "prev": f_(m.group(4)),
                    "diff": f_(m.group(5).replace("−", "-")), "signos": sg,
                }
    return filas, medias, meseta


def main():
    print("=== largo_meseta.py: horizonte largo, pendiente de meseta con IC ===")
    print("Base: <carpeta_proyecto>")
    h_ini = {CSV_ACC: sha256(CSV_ACC), CSV_RES: sha256(CSV_RES), NOTA_02B: sha256(NOTA_02B)}
    print("\nSHA256 al empezar:")
    for p, h in h_ini.items():
        print(f"  {h}  {rel(p)}")

    acc = cargar_acc(CSV_ACC)
    res = cargar_resumen(CSV_RES)
    seeds = sorted({k[2] for k in acc})
    ciclos = np.arange(0, FIN + 1)
    for k, d in acc.items():
        assert sorted(d) == list(range(FIN + 1)), f"serie incompleta {k}"
    print(f"\nSeries: {len(acc)} (nivel x brazo x semilla), ciclos 0..{FIN}, semillas {seeds}")
    print("Brazos analizados: OFF, ON100, ON_full. (CTRL_OFF presente en el CSV, fuera del encargo.)")

    C = {}
    for nivel in NIVELES:
        for br in BRAZOS:
            C[(nivel, br)] = np.array([[acc[(nivel, br, s)][c] for c in ciclos] for s in seeds])

    print("\nChequeo: ON100 == ON_full en nivel 70 (max |dif| sobre semillas y ciclos):",
          f"{np.abs(C[(70, 'ON100')] - C[(70, 'ON_full')]).max():.3g}")

    # ---------- (a) and (b) regressions ----------
    print("\n" + "=" * 100)
    print("(a)(b) PENDIENTES POR 100 CICLOS (pp de acc100) E IC 95 %")
    print("=" * 100)
    print("Pendiente = 1e4 x pendiente por ciclo en unidades de acc100 (acc 0-1 -> pp por 100 ciclos).")
    print("IC t: media de la curva (gl = n-2 = 299). IC AR: IC t con varianza x (1+rho)/(1-rho).")
    print("IC boot: bootstrap entre semillas (n = 8, B = 10000, semilla 20261213) sobre pendientes por semilla.")
    print("IC t8: t de Student sobre pendientes por semilla (gl = 7), como referencia.")
    print("Nivel final = media entre semillas de acc100 en ciclo 1500.\n")

    R = {}
    for nivel in NIVELES:
        for br in BRAZOS:
            Y = C[(nivel, br)]
            fin_m = Y[:, FIN].mean()
            for (a, b_) in TRAMOS:
                idx = ciclos[(ciclos >= a) & (ciclos <= b_)]
                x = idx.astype(float)
                ym = Y.mean(axis=0)[idx]
                bm, se_m, rho_m = ols(x, ym)
                n = len(x)
                t_m = stats.t.ppf(0.975, n - 2)
                pend_m = 1e4 * bm
                se_pp = 1e4 * se_m
                lo_t, hi_t = pend_m - t_m * se_pp, pend_m + t_m * se_pp
                infl = np.sqrt((1 + rho_m) / (1 - rho_m))
                lo_ar, hi_ar = pend_m - t_m * se_pp * infl, pend_m + t_m * se_pp * infl

                ps, rhos = [], []
                for i in range(len(seeds)):
                    bs, ses, rs = ols(x, Y[i, idx])
                    ps.append(1e4 * bs)
                    rhos.append(rs)
                ps = np.array(ps)
                rho_seed = float(np.mean(rhos))
                pm_seed = ps.mean()
                sd_seed = ps.std(ddof=1)
                lo_b, hi_b = boot_ci(ps)
                t7 = stats.t.ppf(0.975, len(ps) - 1)
                lo_t8, hi_t8 = pm_seed - t7 * sd_seed / np.sqrt(len(ps)), pm_seed + t7 * sd_seed / np.sqrt(len(ps))
                keep = [i for i, s in enumerate(seeds) if s != SEED_SENS]
                pm_sin47 = ps[keep].mean()

                gain_m = 3 * pend_m
                gain_seed = 3 * pm_seed
                gain_lo, gain_hi = 3 * lo_b, 3 * hi_b
                gain_rel = 100 * gain_seed / (100 * fin_m)
                incl0_b = lo_b <= 0 <= hi_b
                cl = clasifica(lo_b, hi_b, gain_seed)
                R[(nivel, br, (a, b_))] = dict(pend_m=pend_m, lo_t=lo_t, hi_t=hi_t, lo_ar=lo_ar, hi_ar=hi_ar,
                                             rho_m=rho_m, pm_seed=pm_seed, sd_seed=sd_seed, lo_b=lo_b, hi_b=hi_b,
                                             lo_t8=lo_t8, hi_t8=hi_t8, pm_sin47=pm_sin47, gain_seed=gain_seed,
                                             gain_lo=gain_lo, gain_hi=gain_hi, gain_rel=gain_rel,
                                             incl0_b=incl0_b, cl=cl, ps=ps, fin_m=fin_m, rho_seed=rho_seed,
                                             gain_m=gain_m)

                print(f"--- nivel {nivel} %  |  brazo {br}  |  tramo {a}-{b_}  (n = {n} ciclos)")
                print(f"  media de curva : pend {pend_m:+.3f} pp/100c | IC t [{lo_t:+.3f}, {hi_t:+.3f}] | "
                      f"rho1 residuos = {rho_m:.3f} | IC AR [{lo_ar:+.3f}, {hi_ar:+.3f}]")
                print(f"  por semilla    : " + " ".join(f"s{s}={p:+.3f}" for s, p in zip(seeds, ps)))
                print(f"  media semillas : {pm_seed:+.3f} pp/100c (sd {sd_seed:.3f}) | IC boot [{lo_b:+.3f}, {hi_b:+.3f}] "
                      f"| IC t8 [{lo_t8:+.3f}, {hi_t8:+.3f}] | rho1 medio por semilla = {rho_seed:.3f}")
                print(f"  sin s{SEED_SENS}        : media {pm_sin47:+.3f} pp/100c")
                print(f"  (b) IC boot incluye 0: {'SI' if incl0_b else 'NO'} | ganancia 300c = {gain_seed:+.3f} pp "
                      f"[{gain_lo:+.3f}, {gain_hi:+.3f}] = {gain_rel:+.2f} % del nivel final ({100*fin_m:.2f} pp)")
                print(f"  clasificacion  : {cl}\n")

    # ---------- verdict on the claim ----------
    print("=" * 100)
    print("(d) VEREDICTO DE 'MESETA DESDE ~900 CICLOS' (criterio: ver cabecera)")
    print("=" * 100)
    for nivel in NIVELES:
        for br in BRAZOS:
            c1 = R[(nivel, br, TRAMOS[0])]["cl"]
            c2 = R[(nivel, br, TRAMOS[1])]["cl"]
            if c1 == "plana" and c2 == "plana":
                ver = "SOSTENIDA"
            elif c2 == "plana":
                ver = "PARCIAL (plana solo desde 1200)"
            else:
                ver = "NO SOSTENIDA"
            print(f"  nivel {nivel:>2} % {br:<8}: tramo 900-1200 = {c1:<8} | tramo 1200-1500 = {c2:<8} -> {ver}")

    print("\nSensibilidad s47 (ON_full, nivel 90): media de pendientes sin la semilla 47 en 1200-1500 =",
          f"{R[(90, 'ON_full', TRAMOS[1])]['pm_sin47']:+.3f} pp/100c; con ella =",
          f"{R[(90, 'ON_full', TRAMOS[1])]['pm_seed']:+.3f} pp/100c")
    s47 = seeds.index(SEED_SENS)
    for nivel in NIVELES:
        for br in BRAZOS:
            v = C[(nivel, br)][s47, 900:1201]
            print(f"  s{SEED_SENS} {nivel} % {br:<8} media acc100 900-1200 = {v.mean():.4f}, "
                  f"1201-1500 = {C[(nivel, br)][s47, 1201:].mean():.4f}")

    # ---------- (c) recomputation of the 02b table ----------
    print("\n" + "=" * 100)
    print("(c) RECALCULO DE LA TABLA DE MESETA Y DE LA TABLA DE 02b")
    print("=" * 100)
    filas, medias, meseta = parse_nota(NOTA_02B)
    recal = {}
    for nivel in NIVELES:
        for br in BRAZOS:
            for i, s in enumerate(seeds):
                Yrow = C[(nivel, br)][i]
                pre = res[(nivel, br, s)]["pre"]
                fin = Yrow[FIN]
                rec = 100 * fin / pre
                cand = np.where(Yrow >= 0.9 * pre - 1e-12)[0]
                c90 = int(cand[0]) if len(cand) else None
                recal[(nivel, br, s)] = dict(pre=pre, fin=fin, rec=rec, c90=c90)

    n_ok = n_dis = 0
    print("\nTabla por semilla (02b sec. 3) vs recalculo vs resumen_semilla_nivel.csv:")
    print(f"{'niv':>4} {'brazo':<8} {'sem':>4} {'pre':>8} {'fin':>8} {'rec%':>8} {'c90':>6} | "
          f"{'nota':>8} {'res.c90':>8} | estado")
    for nivel in NIVELES:
        for br in BRAZOS:
            for s in seeds:
                r = recal[(nivel, br, s)]
                nota = filas.get((nivel, br, s))
                rr = res[(nivel, br, s)]
                probs = []
                if nota is None:
                    probs.append("falta en nota")
                else:
                    if abs(nota["pre"] - r["pre"]) > 6e-5: probs.append("pre")
                    if abs(nota["fin"] - r["fin"]) > 6e-5: probs.append("fin")
                    if abs(nota["rec"] - r["rec"]) > 0.02: probs.append("rec")
                    if nota["c90"] != r["c90"]: probs.append("c90")
                if rr["c90"] != r["c90"]: probs.append("c90 resumen")
                if abs(rr["rec"] - r["rec"]) > 0.02: probs.append("rec resumen")
                estado = "OK" if not probs else "DISCREPANCIA: " + ",".join(probs)
                n_ok += (estado == "OK")
                n_dis += (estado != "OK")
                c90_txt = "no" if r["c90"] is None else str(r["c90"])
                nc = "-" if nota is None else ("no" if nota["c90"] is None else str(nota["c90"]))
                rc = "no" if rr["c90"] is None else str(rr["c90"])
                print(f"{nivel:>4} {br:<8} {s:>4} {r['pre']:>8.4f} {r['fin']:>8.4f} {r['rec']:>8.2f} {c90_txt:>6} | "
                      f"{nc:>8} {rc:>8} | {estado}")
    print(f"\nFilas por semilla: {n_ok} OK, {n_dis} con discrepancia.")

    print("\nMedias entre semillas (02b sec. 3) vs recalculo:")
    n_ok2 = n_dis2 = 0
    for nivel in NIVELES:
        for br in BRAZOS:
            rec_v = np.array([recal[(nivel, br, s)]["rec"] for s in seeds])
            fin_v = np.array([recal[(nivel, br, s)]["fin"] for s in seeds])
            c_v = np.array([recal[(nivel, br, s)]["c90"] for s in seeds if recal[(nivel, br, s)]["c90"] is not None], float)
            n_alc = len(c_v)
            m = medias.get((nivel, br))
            calc = dict(rec_m=rec_v.mean(), rec_sd=rec_v.std(ddof=1), fin_m=fin_v.mean(),
                        n_alc=n_alc, c_m=c_v.mean(), c_sd=c_v.std(ddof=1) if n_alc > 1 else 0.0)
            probs = []
            if m is None:
                probs.append("falta")
            else:
                if abs(m["rec_m"] - calc["rec_m"]) > 0.05: probs.append("rec_m")
                if abs(m["rec_sd"] - calc["rec_sd"]) > 0.05: probs.append("rec_sd")
                if abs(m["fin_m"] - calc["fin_m"]) > 6e-5: probs.append("fin_m")
                if m["n_alc"] != calc["n_alc"]: probs.append("n_alc")
                if abs(m["c_m"] - calc["c_m"]) > 0.5: probs.append("c_m")
                if abs(m["c_sd"] - calc["c_sd"]) > 0.5: probs.append("c_sd")
            estado = "OK" if not probs else "DISCREPANCIA: " + ",".join(probs)
            n_ok2 += (estado == "OK")
            n_dis2 += (estado != "OK")
            nota_txt = "-" if m is None else (f"{m['rec_m']:.1f} ± {m['rec_sd']:.1f} | {m['fin_m']:.4f} | " f"{m['n_alc']}/8 | {m['c_m']} ± {m['c_sd']}")
            print(f"  {nivel} % {br:<8} recalc: rec {calc['rec_m']:.2f} ± {calc['rec_sd']:.2f} | fin {calc['fin_m']:.4f} | "
                  f"alcanza {calc['n_alc']}/8 | ciclos {calc['c_m']:.0f} ± {calc['c_sd']:.0f} | nota: {nota_txt} -> {estado}")
    print(f"\nMedias: {n_ok2} OK, {n_dis2} con discrepancia.")

    print("\nTabla de meseta (02b sec. 6): media ultimos 300 (1201-1500) vs anteriores 300 (901-1200), signos por semilla:")
    n_ok3 = n_dis3 = 0
    for nivel in NIVELES:
        for br in BRAZOS:
            Y = C[(nivel, br)]
            last_s = Y[:, 1201:FIN + 1].mean(axis=1)
            prev_s = Y[:, 901:1201].mean(axis=1)
            last, prev = last_s.mean(), prev_s.mean()
            diff = last - prev
            sg = [1 if d > 0 else -1 if d < 0 else 0 for d in (last_s - prev_s)]
            nota = meseta.get((nivel, br))
            probs = []
            if nota is None and br == "ON_full" and nivel == 70:
                # the note writes 'identical to ON100' instead of figures: checked against ON100
                nota = meseta.get((70, "ON100"))
                ident = np.array_equal(C[(70, 'ON100')], C[(70, 'ON_full')])
                if not ident:
                    probs.append("no_identico_a_ON100")
            if nota is None:
                probs.append("falta")
            else:
                if abs(nota["last"] - last) > 6e-5: probs.append("last")
                if abs(nota["prev"] - prev) > 6e-5: probs.append("prev")
                if abs(nota["diff"] - diff) > 6e-5: probs.append("diff")
                if nota["signos"] != sg: probs.append("signos")
            estado = "OK" if not probs else "DISCREPANCIA: " + ",".join(probs)
            n_ok3 += (estado == "OK")
            n_dis3 += (estado != "OK")
            sg_txt = " ".join("+" if v > 0 else "-" if v < 0 else "0" for v in sg)
            nota_txt = "-" if nota is None else f"{nota['last']:.4f} / {nota['prev']:.4f} / {nota['diff']:+.4f} / {' '.join('+' if v > 0 else '-' for v in nota['signos'])}"
            print(f"  {nivel} % {br:<8} recalc: {last:.4f} / {prev:.4f} / {diff:+.4f} / {sg_txt} | nota: {nota_txt} -> {estado}")
    print(f"\nMeseta: {n_ok3} OK, {n_dis3} con discrepancia.")

    print("\nBanda estricta: IC boot de la ganancia en 300 ciclos dentro de +-1 pp (ambos extremos):")
    for nivel in NIVELES:
        for br in BRAZOS:
            for tr in TRAMOS:
                r_ = R[(nivel, br, tr)]
                ok = abs(r_["gain_lo"]) <= UMBRAL_PP and abs(r_["gain_hi"]) <= UMBRAL_PP
                print(f"  nivel {nivel:>2} % {br:<8} tramo {tr[0]}-{tr[1]}: IC ganancia [{r_['gain_lo']:+.2f}, {r_['gain_hi']:+.2f}] pp -> {'estrecho' if ok else 'NO concluyente'}")

    # ---------- closing: hashes ----------
    h_fin = {CSV_ACC: sha256(CSV_ACC), CSV_RES: sha256(CSV_RES), NOTA_02B: sha256(NOTA_02B)}
    print("\nSHA256 al terminar:")
    for p, h in h_fin.items():
        print(f"  {h}  {rel(p)}")
    print("Comparacion inicio/fin:", "IGUALES" if h_ini == h_fin else "CAMBIARON (revisar)")


if __name__ == "__main__":
    main()
