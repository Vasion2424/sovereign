"""Horizon of level 90 %: maximum of acc100 against the threshold 0,90 * acc100_pre per arm,
and slope over the last cycles of the replay. Read-only on experimentos/resultados/.
Output: py -3.13 -X utf8 -I -B notas\\verif_mat\\serie_horizonte_90.py
"""
import csv
import os
import statistics

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(BASE, "experimentos", "resultados")

with open(os.path.join(RES, "acc100_por_ciclo.csv"), encoding="utf-8", newline="") as f:
    serie_rows = list(csv.DictReader(f))

# acc100_pre: OFF/ON share the pre-damage network; CTRL_OFF has its own.
pre_sov, pre_ctrl = {}, {}
with open(os.path.join(RES, "resumen_semilla_nivel.csv"), encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        if int(r["nivel_pct"]) != 90:
            continue
        if r["brazo"] == "CTRL_OFF":
            pre_ctrl[int(r["semilla"])] = float(r["acc100_pre"])
        elif r["brazo"] == "OFF":
            pre_sov[int(r["semilla"])] = float(r["acc100_pre"])

# Check: acc100_pre is equal in OFF, ON100 and ON_full for each seed
with open(os.path.join(RES, "resumen_semilla_nivel.csv"), encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        if int(r["nivel_pct"]) == 90 and r["brazo"] in ("ON100", "ON_full"):
            assert abs(float(r["acc100_pre"]) - pre_sov[int(r["semilla"])]) < 1e-12

semillas = sorted(pre_sov)


def serie(brazo, s):
    pts = sorted((int(r["post_ciclo"]), float(r["acc100"])) for r in serie_rows
                 if int(r["nivel_pct"]) == 90 and r["brazo"] == brazo and int(r["semilla"]) == s)
    return pts


print("Nivel 90 %: maximo acc100 / acc100_pre (umbral 0,90) por semilla; ciclo del maximo")
for brazo in ("OFF", "ON100", "ON_full", "CTRL_OFF"):
    ref = pre_ctrl if brazo == "CTRL_OFF" else pre_sov
    celdas = []
    for s in semillas:
        pts = serie(brazo, s)
        mx = max(v for _, v in pts)
        cmax = min(c for c, v in pts if v == mx)
        celdas.append(f"s{s}:{mx / ref[s]:.3f}@{cmax}")
    print(f"{brazo:8s} " + "  ".join(celdas))

print("\nCiclos con acc100 >= 0,9*pre en la serie (n puntos):")
for brazo in ("OFF", "ON100", "ON_full", "CTRL_OFF"):
    ref = pre_ctrl if brazo == "CTRL_OFF" else pre_sov
    n_cumple = sum(1 for s in semillas for _, v in serie(brazo, s) if v >= 0.9 * ref[s] - 1e-12)
    print(f"{brazo:8s} {n_cumple}")

print("\nPendiente de acc100 en los ultimos 50 ciclos (regresion lineal, pp por 100 ciclos):")
for brazo in ("OFF", "ON100", "ON_full"):
    pend = []
    for s in semillas:
        pts = [(c, v) for c, v in serie(brazo, s) if c >= 251]
        xs = [c for c, _ in pts]
        ys = [v for _, v in pts]
        mx, my = statistics.mean(xs), statistics.mean(ys)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        pend.append(b * 100 * 100)
    print(f"{brazo:8s} media={statistics.mean(pend):+.2f}  min={min(pend):+.2f}  max={max(pend):+.2f}")
