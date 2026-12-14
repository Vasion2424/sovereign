"""Consolidation verification (TK-2CEA5C72145A).
Read-only on experimentos/. Output to stdout; saved with:
  py -3.13 -X utf8 -I -B notas\\verif_mat\\verif_consolidacion_03.py > notas\\verif_mat\\salida_consolidacion_03.txt
"""
import csv
import hashlib
import itertools
import math
import os
import statistics
import sys

import warnings
warnings.filterwarnings("ignore", message="A NumPy version")  # numpy/scipy version warning
import numpy as np
from scipy import stats

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXP = os.path.join(BASE, "experimentos")
RES = os.path.join(EXP, "resultados")
SEED = 20261213
NBOOT = 10000


def leer(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fila(rows, nivel, brazo, semilla=None):
    out = [r for r in rows if int(r["nivel_pct"]) == nivel and r["brazo"] == brazo]
    if semilla is not None:
        out = [r for r in out if int(r["semilla"]) == semilla]
    return out


def col(rows, c):
    return [float(r[c]) if r[c] not in ("", "NA") else None for r in rows]


def sign_test_p(d):
    pos = sum(1 for x in d if x > 0)
    neg = sum(1 for x in d if x < 0)
    n = pos + neg
    if n == 0:
        return 1.0, pos, neg
    k = min(pos, neg)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n * 2
    return min(1.0, p), pos, neg


def wilcoxon_exact_p(d):
    """Exact two-sided enumeration, zeros removed, average ranks for ties."""
    d = [x for x in d if x != 0]
    n = len(d)
    if n == 0:
        return 1.0
    absd = np.abs(np.array(d))
    order = np.argsort(absd, kind="mergesort")
    ranks = np.empty(n)
    i = 0
    sorted_abs = absd[order]
    while i < n:
        j = i
        while j + 1 < n and sorted_abs[j + 1] == sorted_abs[i]:
            j += 1
        r = (i + j) / 2 + 1
        for t in range(i, j + 1):
            ranks[order[t]] = r
        i = j + 1
    w_obs = min(sum(ranks[k] for k in range(n) if d[k] > 0),
                sum(ranks[k] for k in range(n) if d[k] < 0))
    total = sum(ranks)
    count = 0
    for signs in itertools.product([0, 1], repeat=n):
        wplus = sum(ranks[k] for k in range(n) if signs[k])
        w = min(wplus, total - wplus)
        if w <= w_obs + 1e-12:
            count += 1
    # count already includes both tails (min(W+, W-) <= w_obs), do not multiply by 2
    return min(1.0, count / 2 ** n)


def bootstrap_ic(d, seed=SEED, nboot=NBOOT):
    rng = np.random.default_rng(seed)
    d = np.asarray(d, dtype=float)
    n = len(d)
    idx = rng.integers(0, n, size=(nboot, n))
    medias = d[idx].mean(axis=1)
    lo, hi = np.percentile(medias, [2.5, 97.5])
    return d.mean(), lo, hi


def main():
    print("=== 0. Entorno ===")
    import scipy
    print("python", sys.version.split()[0], "| numpy", np.__version__, "| scipy", scipy.__version__)

    print("\n=== 1. Hashes SHA-256 de los 6 CSV y del JSON (3 carpetas) ===")
    nombres = ["acc100_por_ciclo.csv", "pareado_ON_menos_OFF_por_semilla.csv",
               "pareado_ON_menos_OFF_resumen.csv", "resumen_nivel.csv",
               "resumen_semilla_nivel.csv", "series_ciclo.csv", "repair_results.json"]
    carpetas = {"resultados": RES}
    for nombre_det in ("det_run1", "det_run2"):
        ruta_det = os.path.join(EXP, nombre_det)
        if os.path.isdir(ruta_det):
            carpetas[nombre_det] = ruta_det
        else:
            print(f"aviso: {nombre_det}/ no existe (carpeta borrada tras comparar hashes; ver LOG_determinismo.txt H14); se omite")
    for nom in nombres:
        hs = {k: sha256(os.path.join(v, nom)) for k, v in carpetas.items()}
        iguales = len(set(hs.values())) == 1
        print(f"{nom}: " + " | ".join(f"{k}={h[:16]}…" for k, h in hs.items())
              + f" | iguales={iguales}")
    if "det_run1" not in carpetas:
        print("(la comparacion de 3 carpetas queda en 1: solo resultados/)")
    print("sovereign_original vs experimentos copia:",
          sha256(os.path.join(BASE, "sovereign_original", "Sovereign_MLP_math_MVP.py")) ==
          sha256(os.path.join(EXP, "Sovereign_MLP_math_MVP.py")))

    sem = leer(os.path.join(RES, "resumen_semilla_nivel.csv"))

    print("\n=== 2. Discrepancia 90 % OFF precision final (20 pares) ===")
    x = col(fila(sem, 90, "OFF"), "acc20_fin")
    m = statistics.mean(x)
    s1 = statistics.stdev(x)
    s0 = statistics.pstdev(x)
    print(f"valores: {[round(v, 6) for v in x]}")
    print(f"media={m:.10f} | desv ddof=1={s1:.10f} | desv ddof=0={s0:.10f}")
    print(f"ddof=1 redondeado 3 dec = {s1:.3f} (doc: 0,056) ; a 4 dec = {s1:.4f}")
    print(f"ddof=0 redondeado 3 dec = {s0:.3f}")

    print("\n=== 3. Recalculo de medias y desviaciones (acc100_fin, acc20_fin, recuperacion) ===")
    for nivel in (50, 70, 90):
        for brazo in ("OFF", "ON100", "ON_full", "CTRL_OFF"):
            f = fila(sem, nivel, brazo)
            if not f:
                continue
            for c in ("acc100_fin", "acc20_fin", "recuperacion_pct"):
                v = col(f, c)
                print(f"{nivel} {brazo:8s} {c:17s} media={statistics.mean(v):.4f} "
                      f"d1={statistics.stdev(v):.4f} d0={statistics.pstdev(v):.4f}")

    print("\n=== 4. Pareados ON-OFF y ON_full-OFF por nivel (n=8) ===")
    semillas = sorted({int(r["semilla"]) for r in sem})
    print("semillas:", semillas)
    for nivel in (50, 70, 90):
        off = {int(r["semilla"]): r for r in fila(sem, nivel, "OFF")}
        for brazo in ("ON100", "ON_full"):
            on = {int(r["semilla"]): r for r in fila(sem, nivel, brazo)}
            for metrica in ("acc100_fin", "acc20_fin", "recuperacion_pct", "mse_fin"):
                d = [float(on[s][metrica]) - float(off[s][metrica]) for s in semillas]
                p_s, pos, neg = sign_test_p(d)
                p_w = wilcoxon_exact_p(d)
                p_scipy = stats.wilcoxon(d, alternative="two-sided").pvalue if any(x != 0 for x in d) else 1.0
                mean, lo, hi = bootstrap_ic(d)
                print(f"{nivel} {brazo}-OFF {metrica:17s} media={mean:+.4f} "
                      f"IC95[{lo:+.4f},{hi:+.4f}] ({'incluye 0' if lo <= 0 <= hi else 'no incluye 0'}) "
                      f"signos +{pos}/-{neg} p_signos={p_s:.4f} p_wilcox_exacto={p_w:.4f} p_wilcox_scipy={p_scipy:.4f}")

    print("\n=== 5. Cola de reparacion y duracion (resumen por semilla) ===")
    for nivel in (50, 70, 90):
        for brazo in ("ON100", "ON_full"):
            for r in fila(sem, nivel, brazo):
                print(f"{nivel} {brazo:8s} sem {r['semilla']:>3s} k={r['neuronas_danadas']} "
                      f"zona={r['zona_tamano']} cola={r['cola_longitud']} pasos={r['pasos_reparacion']} "
                      f"completa={r['cola_completa']} incompleta_100={r['cola_incompleta_en_100']} "
                      f"duracion={r['duracion']} fin={r['fin_reparacion_ciclo']}")

    print("\n=== 6. Ciclos hasta 90 % y conteo de semillas que alcanzan el umbral ===")
    for nivel in (50, 70, 90):
        for brazo in ("OFF", "ON100", "ON_full", "CTRL_OFF"):
            f = fila(sem, nivel, brazo)
            vals = [r["ciclos_hasta_90"] for r in f]
            alc = [v for v in vals if v not in ("", "NA")]
            print(f"{nivel} {brazo:8s} alcanzan 90 %: {len(alc)}/{len(f)} "
                  f"{'media=' + format(statistics.mean(float(v) for v in alc), '.1f') if alc else ''}")

    print("\n=== 7. Activas y caminos finales (ON vs OFF) ===")
    for nivel in (50, 70, 90):
        for brazo in ("OFF", "ON100", "ON_full"):
            f = fila(sem, nivel, brazo)
            act = sorted({int(float(r["activas_fin"])) for r in f})
            w1 = sorted({int(float(r["W1_fin"])) for r in f})
            print(f"{nivel} {brazo:8s} activas_fin={act} W1_fin={w1}")


if __name__ == "__main__":
    main()
