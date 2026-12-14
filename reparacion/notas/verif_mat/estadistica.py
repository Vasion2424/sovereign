# -*- coding: utf-8 -*-
"""Statistical verification of notas/02_experimento_reparacion.md (TK-ACF743CD6D41).

Inputs (read-only):
  experimentos/resultados/resumen_semilla_nivel.csv
  experimentos/resultados/pareado_ON_menos_OFF_resumen.csv
  notas/02_experimento_reparacion.md (sections 4 and 5)
Only output:
  notas/verif_mat/parte_estadistica.md

Usage:  py -3.13 -X utf8 -B estadistica.py
"""
import csv
import re
import sys
import warnings
from pathlib import Path

# Silences only the NumPy/SciPy version warning on import (the version discrepancy itself still exists).
warnings.filterwarnings("ignore", message="A NumPy version", category=UserWarning)
import numpy as np
import scipy
from scipy import stats

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]  # notas/verif_mat -> notas -> project
RES = BASE / "experimentos" / "resultados"
DOC = BASE / "notas" / "02_experimento_reparacion.md"
RESUMEN = RES / "resumen_semilla_nivel.csv"
PAREADO = RES / "pareado_ON_menos_OFF_resumen.csv"
OUT = HERE / "parte_estadistica.md"

SEEDS = [31, 47, 59, 71, 83, 97, 109, 127]
NIVELES = [50, 70, 90]
BOOT_SEED = 20261213
N_BOOT = 10000
EPS = 1e-9
MINUS = "−"

# CSV column -> (label, tolerance = last decimal digit shown in the document)
METRICAS = {
    "caida_pp": ("Caída tras daño (pp)", 0.05),
    "acc100_fin": ("Precisión final (100 pares)", 0.0005),
    "acc20_fin": ("Precisión final (20 pares)", 0.0005),
    "recuperacion_pct": ("Recuperación (% del previo)", 0.05),
    "mse_fin": ("MSE final", 0.00005),
    "activas_fin": ("Neuronas activas finales", 0.05),
    "W1_fin": ("Caminos W1 vivos", 0.05),
    "W2_fin": ("Caminos W2 vivos", 0.05),
    "ciclos_hasta_90": ("Ciclos hasta 90 %", 0.05),
}
# metrics of the section 4 summary table (document text -> CSV column, tolerance)
MET_RESUMEN = {
    "precisión final (100 pares)": ("acc100_fin", 0.00005),
    "recuperación (pp)": ("recuperacion_pct", 0.005),
    "MSE final": ("mse_fin", 0.00005),
}


# ---------------------------------------------------------------- utilities
def num(s):
    return float(s.replace(MINUS, "-").replace("+", "").replace(",", ".").strip())


def fval(s):
    s = (s or "").strip()
    return None if s == "" else float(s)


def f2(x, dec):
    return f"{x:.{dec}f}".replace(".", ",")


def celdas(linea):
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def parse_ms(s):
    """'31,0 ± 9,2 (3)' -> (31.0, 9.2, 3); '16' -> (16.0, None, None); 'NA (0)' -> None."""
    s = s.replace(MINUS, "-").strip()
    if s.startswith("NA"):
        return None
    m = re.match(r"^(-?[\d,]+)(?:\s*±\s*([\d,]+))?(?:\s*\((\d+)\))?$", s)
    if not m:
        raise ValueError("No se puede interpretar: " + s)
    media = float(m.group(1).replace(",", "."))
    sd = float(m.group(2).replace(",", ".")) if m.group(2) else None
    n = int(m.group(3)) if m.group(3) else None
    return media, sd, n


def cargar_resumen():
    with open(RESUMEN, encoding="utf-8", newline="") as f:
        return {(int(r["semilla"]), int(r["nivel_pct"]), r["brazo"]): r for r in csv.DictReader(f)}


def pares(datos, nivel, x, y, col):
    """(x, y) values per seed; each seed where either value is missing is skipped."""
    a, b = [], []
    for s in SEEDS:
        va = fval(datos[(s, nivel, x)][col])
        vb = fval(datos[(s, nivel, y)][col])
        if va is None or vb is None:
            continue
        a.append(va)
        b.append(vb)
    return np.array(a, float), np.array(b, float)


def serie(datos, nivel, brazo, col):
    v = [fval(datos[(s, nivel, brazo)][col]) for s in SEEDS]
    return np.array([x for x in v if x is not None], float)


def comparar(rep, vals, tol):
    """rep = (mean, sd or None, n or None). Returns (mean, sd1, sd0, ddof_label, ok)."""
    media_r, sd_r, _ = rep
    mc = float(vals.mean())
    s1 = float(vals.std(ddof=1)) if vals.size > 1 else float("nan")
    s0 = float(vals.std(ddof=0))
    ok_m = abs(media_r - mc) <= tol + EPS
    if sd_r is None:
        lab, ok_s = "sin desv.", True
    else:
        m1 = abs(sd_r - s1) <= tol + EPS
        m0 = abs(sd_r - s0) <= tol + EPS
        if m1 and m0:
            lab = "ambos"
        elif m1:
            lab = "ddof=1"
        elif m0:
            lab = "ddof=0"
        else:
            lab = "ninguno"
        ok_s = m1 or m0
    return mc, s1, s0, lab, (ok_m and ok_s)


def signos(d):
    return int((d > 0).sum()), int((d < 0).sum()), int((d == 0).sum())


def p_signo(npos, nneg):
    n = npos + nneg
    if n == 0:
        return float("nan")
    return float(stats.binomtest(npos, n, 0.5, alternative="two-sided").pvalue)


def hay_empates(d):
    nz = np.abs(d[d != 0])
    return len(np.unique(nz)) < nz.size


def p_wilcox_exacto(d):
    """Exact enumeration of the 2^n signs with average ranks for ties; zeros removed."""
    d = d[d != 0]
    n = d.size
    if n == 0:
        return float("nan")
    rangos = stats.rankdata(np.abs(d))
    mu = n * (n + 1) / 4.0
    obs = abs(rangos[d > 0].sum() - mu)
    cuenta = 0
    for mascara in range(2 ** n):
        w = 0.0
        for i in range(n):
            if (mascara >> i) & 1:
                w += rangos[i]
        if abs(w - mu) >= obs - 1e-12:
            cuenta += 1
    return cuenta / 2 ** n


def p_wilcox_scipy(d):
    d = d[d != 0]
    if d.size == 0:
        return float("nan")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(stats.wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)


def bootstrap_ic(d):
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, d.size, size=(N_BOOT, d.size))
    medias = d[idx].mean(axis=1)
    lo, hi = np.percentile(medias, [2.5, 97.5])
    return float(d.mean()), float(lo), float(hi)


# ---------------------------------------------------------------- reading the document
def secciones_doc():
    txt = DOC.read_text(encoding="utf-8")
    i4 = txt.index("## 4. ")
    i5 = txt.index("## 5. ")
    i6 = txt.index("## 6. ")
    return txt[i4:i5], txt[i5:i6]


def filas_semillas(sec4):
    nivel, out = None, []
    for linea in sec4.splitlines():
        m = re.match(r"### Daño (\d+) %", linea)
        if m:
            nivel = int(m.group(1))
            continue
        if linea.startswith("|") and nivel is not None:
            c = celdas(linea)
            if c and c[0].isdigit():
                out.append((nivel, int(c[0]), [num(x) for x in c[1:]]))
    return out


def filas_resumen(sec4):
    return [celdas(l) for l in sec4.splitlines() if re.match(r"^\|\s*(50|70|90) %\s*\|", l)]


def filas_sec5(sec5):
    return [celdas(l) for l in sec5.splitlines() if re.match(r"^\|\s*(50|70|90) %\s*\|", l)]


# ---------------------------------------------------------------- main program
def main():
    datos = cargar_resumen()
    sec4, sec5 = secciones_doc()
    disc = []  # consolidated discrepancies
    L = []
    A = L.append

    A("# Parte estadística · verificación del experimento de reparación")
    A("")
    A("Task TK-ACF743CD6D41 · generated by `notas/verif_mat/estadistica.py`.")
    A("")
    A("Entradas (solo lectura): `experimentos/resultados/resumen_semilla_nivel.csv`, "
      "`experimentos/resultados/pareado_ON_menos_OFF_resumen.csv`, `notas/02_experimento_reparacion.md` (secciones 4 y 5).")
    A("")
    A(f"Versiones: Python {sys.version.split()[0]} · numpy {np.__version__} · scipy {scipy.__version__}. "
      f"Semillas {SEEDS} (n = 8 por nivel). Bootstrap: {N_BOOT} remuestreos, semilla {BOOT_SEED}, percentil 2,5 y 97,5.")
    A("")
    A("Convenciones: diferencia pareada = brazo − OFF (con signo). Desviación = muestral (ddof=1) y poblacional (ddof=0); "
      "cada desviación del documento se compara con las dos. Tolerancia = última cifra decimal que muestra el documento.")
    A("")

    # ---- 1. means ± standard deviation of section 5
    A("## 1. Medias ± desviación por nivel y brazo (sección 5) — reportado vs recalculado")
    A("")
    A("| Daño | Brazo | Métrica | Reportado | Recalc. media | Recalc. desv ddof=1 | Recalc. desv ddof=0 | Desv. coincide con | Veredicto |")
    A("|---|---|---|---|---|---|---|---|---|")
    conteo = {"ddof=1": 0, "ddof=0": 0, "ambos": 0, "ninguno": 0, "sin desv.": 0}
    n_ok1 = 0
    n_tot1 = 0
    for c in filas_sec5(sec5):
        nivel = int(c[0].split()[0])
        brazo = c[1]
        campos = [
            ("caida_pp", parse_ms(c[2])),
            ("acc100_fin", parse_ms(c[3])),
            ("acc20_fin", parse_ms(c[4])),
            ("recuperacion_pct", parse_ms(c[5])),
            ("mse_fin", parse_ms(c[6])),
            ("activas_fin", parse_ms(c[7])),
            ("W1_fin", parse_ms(c[8].split("/")[0])),
            ("W2_fin", parse_ms(c[8].split("/")[1])),
            ("ciclos_hasta_90", parse_ms(c[9])),
        ]
        for col, rep in campos:
            etiqueta, tol = METRICAS[col]
            vals = serie(datos, nivel, brazo, col)
            n_tot1 += 1
            if rep is None:
                ok = vals.size == 0
                if not ok:
                    disc.append(f"Sección 5, {c[0]} {brazo}, {etiqueta}: el documento dice NA y hay {vals.size} valores.")
                A(f"| {c[0]} | {brazo} | {etiqueta} | NA | {vals.size} valores | — | — | — | "
                  f"{'OK' if ok else 'DISCREPANCIA'} |")
                n_ok1 += ok
                continue
            dec = 4 if col in ("acc100_fin", "acc20_fin", "mse_fin") else 2
            mc, s1, s0, lab, ok = comparar(rep, vals, tol)
            n_r = rep[2]
            if col == "ciclos_hasta_90" and n_r != vals.size:
                ok = False
            conteo[lab] += 1
            txt_rep = f"{f2(rep[0], dec)}" + (f" ± {f2(rep[1], dec)}" if rep[1] is not None else "")
            if n_r is not None:
                txt_rep += f" (n={n_r})"
            if not ok:
                disc.append(f"Sección 5, {c[0]} {brazo}, {etiqueta}: reportado {txt_rep}; "
                            f"recalculado {f2(mc, dec)} ± {f2(s1, dec)} (ddof=1) / {f2(s0, dec)} (ddof=0).")
            A(f"| {c[0]} | {brazo} | {etiqueta} | {txt_rep} | {f2(mc, dec)} | "
              f"{'—' if np.isnan(s1) else f2(s1, dec)} | {f2(s0, dec)} | {lab} | {'OK' if ok else 'DISCREPANCIA'} |")
            n_ok1 += ok
    A("")
    A(f"Resultado: {n_ok1} de {n_tot1} filas de la sección 5 coinciden (media y desviación dentro de tolerancia).")
    A("")
    d1, d0 = conteo["ddof=1"], conteo["ddof=0"]
    amb, nin, sin = conteo["ambos"], conteo["ninguno"], conteo["sin desv."]
    A(f"Conteo de la desviación (filas con desviación reportada): solo ddof=1: {d1}; solo ddof=0: {d0}; "
      f"ambas dentro de tolerancia: {amb}; ninguna: {nin}; sin desviación en el documento: {sin}.")
    A("")
    if nin == 0 and d0 == 0:
        A("**Coherencia:** todas las desviaciones del documento son **ddof=1 (muestral)**. Las filas marcadas "
          "como «ambos» tienen desviación ≈ 0 o lo bastante pequeña para que ddof=0 entre en tolerancia.")
    elif nin == 0 and d1 == 0:
        A("**Coherencia:** todas las desviaciones del documento son **ddof=0 (poblacional)**.")
    else:
        A("**Coherencia:** mezcla de ddof o desviaciones que no coinciden con ninguno de los dos; ver tabla.")
    A("")

    # ---- 2. per seed (section 4)
    A("## 2. Tablas por semilla (sección 4) — valores del documento vs CSV")
    A("")
    n_chk = 0
    n_chk_ok = 0
    for nivel, seed, v in filas_semillas(sec4):
        prev, offf, on100f, on100d, onfullf, onfulld, caida = v
        off = datos[(seed, nivel, "OFF")]
        on = datos[(seed, nivel, "ON100")]
        onf = datos[(seed, nivel, "ON_full")]
        a_off = fval(off["acc100_fin"])
        a_on = fval(on["acc100_fin"])
        a_onf = fval(onf["acc100_fin"])
        checks = [
            ("acc100 previo", prev, fval(on["acc100_pre"]), 5e-5),
            ("OFF final", offf, a_off, 5e-5),
            ("ON100 final", on100f, a_on, 5e-5),
            ("ON100−OFF", on100d, a_on - a_off, 1e-4),
            ("ON_full final", onfullf, a_onf, 5e-5),
            ("ON_full−OFF", onfulld, a_onf - a_off, 1e-4),
            ("caída (pp)", caida, fval(on["caida_pp"]), 0.005),
        ]
        for nombre, doc_v, csv_v, tol in checks:
            n_chk += 1
            if abs(doc_v - csv_v) <= tol + EPS:
                n_chk_ok += 1
            else:
                disc.append(f"Sección 4, daño {nivel} %, semilla {seed}, {nombre}: documento {doc_v:.4f} "
                            f"vs CSV {csv_v:.6f} (diferencia {doc_v - csv_v:+.6f}, tolerancia {tol}).")
    A(f"Cifras comprobadas: {n_chk}. Coinciden dentro de tolerancia: {n_chk_ok}. "
      f"Tolerancias: 0,00005 para precisiones individuales y MSE; 0,0001 para diferencias (dos valores redondeados); "
      f"0,005 pp para la caída.")
    A("")

    # ---- 3. sign summary of section 4
    A("## 3. Resumen pareado de la sección 4 — media ± desv. de la diferencia y signos")
    A("")
    A("| Daño | Comparación | Métrica | Reportado | Recalc. media | Recalc. desv ddof=1 | Recalc. desv ddof=0 | Desv. coincide con | Signos (+/−/0) rep. | Signos recalc. | Veredicto |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    n_r3 = n_ok3 = 0
    for c in filas_resumen(sec4):
        nivel = int(c[0].split()[0])
        if c[2] not in MET_RESUMEN:
            continue
        col, tol = MET_RESUMEN[c[2]]
        x, y = re.split(r"\s*[−-]\s*", c[1])
        a, b = pares(datos, nivel, x, y, col)
        d = a - b
        mm = c[3].split("±")
        rep = (num(mm[0]), num(mm[1]), None)
        mc, s1, s0, lab, ok = comparar(rep, d, tol)
        signos_rep = [int(t) for t in c[4].split("/")]
        signos_c = list(signos(d))
        ok_sig = signos_rep == signos_c
        ok_tot = ok and ok_sig
        n_r3 += 1
        n_ok3 += ok_tot
        if not ok_tot:
            disc.append(f"Sección 4 resumen, daño {nivel} %, {c[1]}, {c[2]}: reportado {c[3]} / {c[4]}; "
                         f"recalculado {f2(mc, 4)} ± {f2(s1, 4)} / signos {signos_c}.")
        A(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {f2(mc, 4)} | {f2(s1, 4)} | {f2(s0, 4)} | {lab} | "
          f"{c[4]} | {' / '.join(map(str, signos_c))} | {'OK' if ok_tot else 'DISCREPANCIA'} |")
    A("")
    A(f"Resultado: {n_ok3} de {n_r3} filas del resumen coinciden. Las filas con «Desv. coincide con» ≠ ddof=1 "
      "se leen en la columna correspondiente.")
    A("")

    # ---- 4. paired CSV
    A("## 4. Verificación de `pareado_ON_menos_OFF_resumen.csv`")
    A("")
    n_p = n_p_ok = 0
    with open(PAREADO, encoding="utf-8", newline="") as f:
        filas_p = list(csv.DictReader(f))
    lab_ddof_p = {"ddof=1": 0, "ddof=0": 0, "ambos": 0, "ninguno": 0}
    for r in filas_p:
        x, y = r["comparacion"].split("-")
        nivel = int(r["nivel_pct"])
        col = r["metrica"]
        a, b = pares(datos, nivel, x, y, col)
        d = a - b
        n_p += 1
        ok = int(r["n"]) == d.size
        if d.size == 0:
            if not ok:
                disc.append(f"Pareado CSV, {nivel} %, {r['comparacion']}, {col}: n={r['n']} vs {d.size}.")
            n_p_ok += ok
            continue
        dm = float(r["dif_media"])
        ds = float(r["dif_desv"])
        s1 = float(d.std(ddof=1)) if d.size > 1 else float("nan")
        s0 = float(d.std(ddof=0))
        ok_m = abs(dm - d.mean()) <= 1e-9 * max(1.0, abs(dm))
        m1 = abs(ds - s1) <= 1e-9 * max(1.0, abs(ds))
        m0 = abs(ds - s0) <= 1e-9 * max(1.0, abs(ds))
        if m1 and m0:
            lab = "ambos"
        elif m1:
            lab = "ddof=1"
        elif m0:
            lab = "ddof=0"
        else:
            lab = "ninguno"
        lab_ddof_p[lab] += 1
        sg = [int(r["n_positivas"]), int(r["n_negativas"]), int(r["n_cero"])]
        ok_s = sg == list(signos(d))
        ok = ok and ok_m and (m1 or m0) and ok_s
        if not ok:
            disc.append(f"Pareado CSV, {nivel} %, {r['comparacion']}, {col}: fila no reproducida "
                         f"(media {dm} vs {d.mean():.10g}; desv {ds} vs {s1:.10g}/{s0:.10g}; signos {sg} vs {signos(d)}).")
        n_p_ok += ok
    A(f"Filas del CSV: {n_p}. Reproducidas con precisión de coma flotante (1e-9): {n_p_ok}. "
      f"Desviación del CSV: solo ddof=1 {lab_ddof_p['ddof=1']}; solo ddof=0 {lab_ddof_p['ddof=0']}; "
      f"ambas {lab_ddof_p['ambos']}; ninguna {lab_ddof_p['ninguno']}.")
    A("")

    # ---- 5. tests
    A("## 5. Tests pareados por nivel: signos, Wilcoxon (con signo) y pareado de ON − OFF / ON_full − OFF")
    A("")
    A("Test de signos: binomial exacto bilateral (p = 0,5) sobre los signos no nulos (la columna n es el número de pares; si hay ceros, el test usa n − ceros). "
      "Wilcoxon: `p_exacto` = enumeración de los 2⁸ = 256 patrones de signo con rangos promedio en empates "
      "(método exacto, zeros eliminados = `zero_method='wilcox'`); `p_scipy` = `scipy.stats.wilcoxon(..., alternative='two-sided')` "
      "con método por defecto (`auto`).")
    A("")
    A("| Daño | Comparación | Métrica | n | +/−/0 | p signos | p Wilcoxon exacto | p Wilcoxon scipy | ¿Empates en |d|? |")
    A("|---|---|---|---|---|---|---|---|---|")
    tests = {}
    for nivel in NIVELES:
        for comp in ("ON100", "ON_full"):
            for col in ("acc100_fin", "acc20_fin", "recuperacion_pct", "mse_fin"):
                a, b = pares(datos, nivel, comp, "OFF", col)
                d = a - b
                npos, nneg, n0 = signos(d)
                ps = p_signo(npos, nneg)
                pe = p_wilcox_exacto(d)
                pc = p_wilcox_scipy(d)
                tests[(nivel, comp, col)] = (npos, nneg, n0, ps, pe, pc, hay_empates(d))
                A(f"| {nivel} % | {comp} − OFF | {METRICAS[col][0]} | {d.size} | {npos}/{nneg}/{n0} | "
                  f"{ps:.4f} | {pe:.4f} | {pc:.4f} | {'sí' if hay_empates(d) else 'no'} |")
    A("")
    A("Valores de la sección 4 del documento (línea «Valor p»): 8/8 → p ≈ 0,008; 6/8 → p ≈ 0,29; 0/8 → p ≈ 0,008. "
      "Con la tabla anterior: 8/8 → "
      f"{tests[(50, 'ON100', 'acc100_fin')][3]:.4f}; 6/8 (70 %, ON100, precisión) → "
      f"{tests[(70, 'ON100', 'acc100_fin')][3]:.4f}; 0/8 (90 %, ON100, MSE) → {tests[(90, 'ON100', 'mse_fin')][3]:.4f}.")
    A("")

    # ---- 6. bootstrap
    A(f"## 6. IC 95 % bootstrap (percentil, {N_BOOT} remuestreos, semilla {BOOT_SEED}) de la diferencia pareada")
    A("")
    A("Mismo generador y semilla para cada comparación (los índices de remuestreo son iguales entre filas). "
      "Con n = 8 el intervalo es orientativo.")
    A("")
    A("| Daño | Comparación | Métrica | Media de la diferencia | IC 95 % inferior | IC 95 % superior | ¿Incluye 0? |")
    A("|---|---|---|---|---|---|---|")
    for nivel in NIVELES:
        for comp in ("ON100", "ON_full"):
            for col in ("acc100_fin", "acc20_fin", "recuperacion_pct"):
                a, b = pares(datos, nivel, comp, "OFF", col)
                d = a - b
                m, lo, hi = bootstrap_ic(d)
                dec = 4 if col != "recuperacion_pct" else 2
                incl = "sí" if lo <= 0 <= hi else "no"
                A(f"| {nivel} % | {comp} − OFF | {METRICAS[col][0]} | {f2(m, dec)} | {f2(lo, dec)} | "
                  f"{f2(hi, dec)} | {incl} |")
    A("")

    # ---- 7. discrepancies
    A("## 7. Discrepancias encontradas")
    A("")
    if disc:
        for t in disc:
            A(f"- {t}")
    else:
        A("Ninguna.")
    A("")
    A("## 8. Límites")
    A("")
    A("- Con n = 8 el test de signos solo alcanza p < 0,05 con 8/8 o 0/8; Wilcoxon exacto con n = 8 tiene el mismo límite.")
    A("- Los IC bootstrap de n = 8 subestiman la incertidumbre real; son orientativos, como advierte el propio documento.")
    A("- Las diferencias no se ajustan por comparaciones múltiples: 48 p-valores en la sección 5 y 18 IC en la sección 6.")
    A("- Los conteos de la sección 5 de «ciclos hasta 90 %» usan solo las semillas que alcanzan el umbral; no son comparables con tamaño n = 8.")
    A("")

    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")

    # console summary
    print(f"Sección 5: {n_ok1}/{n_tot1} filas OK. ddof=1: {d1}, ddof=0: {d0}, ambos: {amb}, ninguno: {nin}.")
    print(f"Sección 4 por semilla: {n_chk_ok}/{n_chk} cifras OK.")
    print(f"Sección 4 resumen: {n_ok3}/{n_r3} filas OK.")
    print(f"Pareado CSV: {n_p_ok}/{n_p} filas OK.")
    print(f"Discrepancias: {len(disc)}")
    for t in disc:
        print("  -", t)
    print("Escrito:", OUT)


if __name__ == "__main__":
    main()
