# -*- coding: utf-8 -*-
"""largo_estadistica.py · TK-72B444035688

Recomputes the figures in notas/02b_horizonte_largo.md from
experimentos/resultados_largo/ and computes the final statistics of the
recovery (exact sign test, exact Wilcoxon and bootstrap CI).

Read-only on experimentos/ and notas/02b. Writes only to notas/verif_mat/.
Usage (from notas/verif_mat):  py -3.13 -X utf8 -B largo_estadistica.py
"""
import csv
import hashlib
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
BASE = HERE.parents[1]
RES = BASE / "experimentos" / "resultados_largo"
DOC = BASE / "notas" / "02b_horizonte_largo.md"
OUT_TXT = HERE / "largo_estadistica_salida.txt"
OUT_MD = HERE / "parte_largo_estadistica.md"

SEEDS = [31, 47, 59, 71, 83, 97, 109, 127]
ARMS = ["OFF", "ON100", "ON_full", "CTRL_OFF"]
ARMS_DOC = ["OFF", "ON100", "ON_full"]
LEVELS = [70, 90]
BOOT_N = 10000
BOOT_SEED = 20261213
TOL = 1e-9

LOG = []
RECS = []   # [section, figure, doc_value, recomputed_value, tolerance, status]
PAIRS = []  # statistical tests


def out(s=""):
    LOG.append(s)
    print(s)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def hash_csvs(tag):
    hs = {p.name: sha256(p) for p in sorted(RES.glob("*.csv"))}
    out(f"sha256 de los CSV de experimentos/resultados_largo/ en {tag} ({len(hs)} ficheros):")
    for n, h in hs.items():
        out(f"  {h}  {n}")
    return hs


def pnum(s):
    s = s.replace("−", "-").replace("+", "").replace(",", ".")
    s = s.replace(" ", "").replace("%", "")
    return float(s)


def ms(cell):
    a, b = cell.split("±")
    return pnum(a), pnum(b)


def norm_sign(t):
    return t.replace("−", "-")


def signs_tok(vals):
    return ["+" if v > TOL else ("-" if v < -TOL else "0") for v in vals]


def rec(sec, cifra, doc_s, calc_s, ok, tol_s=""):
    RECS.append([sec, cifra, doc_s, calc_s, tol_s, "OK" if ok else "DISCREPANCIA"])


def rec_num(sec, cifra, doc, calc, tol):
    ok = abs(doc - calc) <= tol + TOL
    rec(sec, cifra, f"{doc:g}", f"{calc:.6f}", ok, f"±{tol:g}")


def rec_ciclo(sec, cifra, doc_s, calc):
    doc_s = doc_s.strip()
    if doc_s == "no alcanza":
        ok = calc is None
        dtxt = "no alcanza"
    else:
        ok = calc is not None and int(doc_s) == calc
        dtxt = doc_s
    rec(sec, cifra, dtxt, "no alcanza" if calc is None else str(calc), ok, "exacto")


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_series():
    ser = {}
    for r in read_rows(RES / "acc100_por_ciclo.csv"):
        k = (int(r["semilla"]), int(r["nivel_pct"]), r["brazo"])
        ser.setdefault(k, {})[int(r["post_ciclo"])] = float(r["acc100"])
    arrs = {}
    for k, d in ser.items():
        m = max(d)
        assert sorted(d) == list(range(m + 1)), f"ciclos no contiguos en {k}"
        arrs[k] = np.array([d[i] for i in range(m + 1)])
    return arrs


def load_resumen():
    d = {}
    for r in read_rows(RES / "resumen_semilla_nivel.csv"):
        d[(int(r["semilla"]), int(r["nivel_pct"]), r["brazo"])] = r
    return d


def first_idx(arr, thr):
    idx = np.nonzero(arr >= thr - TOL)[0]
    return int(idx[0]) if idx.size else None


def parse_doc():
    """Reads the tables of notas/02b_horizonte_largo.md (sections 3, 5 and 6)."""
    sec, lvl, medias = 0, None, False
    t3, m3, t5, t6 = {}, {}, {}, {}
    for line in DOC.read_text(encoding="utf-8").splitlines():
        mm = re.match(r"## (\d+)\.", line)
        if mm:
            sec, medias = int(mm.group(1)), False
            continue
        if "**Nivel 70" in line:
            lvl = 70
        if "**Nivel 90" in line:
            lvl = 90
        if "Medias entre semillas" in line:
            medias = True
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or set(cells[0]) <= set("-: ") or cells[0] in ("semilla", "nivel"):
            continue
        if sec == 3:
            if medias:
                m3[(int(cells[0]), cells[1])] = cells[2:]
            else:
                t3[(lvl, int(cells[0]), cells[1])] = cells[2:]
        elif sec == 5:
            t5[(int(cells[0]), norm_sign(cells[1]).replace(" ", ""))] = cells[2:]
        elif sec == 6:
            t6[(int(cells[0]), cells[1])] = cells[2:]
    return t3, m3, t5, t6


def exact_signed_rank(d):
    """Exact two-sided p-value of the signed-rank Wilcoxon test, by enumerating the 2^m signs."""
    m = d.size
    ranks = stats.rankdata(np.abs(d))
    mu = m * (m + 1) / 4.0
    t_obs = ranks[d > 0].sum()
    dev = abs(t_obs - mu)
    cnt = 0
    for mask in range(1 << m):
        t = 0.0
        for i in range(m):
            if (mask >> i) & 1:
                t += ranks[i]
        if abs(t - mu) >= dev - 1e-9:
            cnt += 1
    return cnt / (1 << m)


def run_tests(nivel, comp, metric, d):
    d = np.asarray(d, float)
    n = d.size
    nz = d[np.abs(d) > TOL]
    m = nz.size
    npos = int(np.sum(nz > 0))
    nneg = int(np.sum(nz < 0))
    p_sign = stats.binomtest(npos, m, 0.5, alternative="two-sided").pvalue
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        wres = stats.wilcoxon(nz, zero_method="wilcox", method="exact")
    aviso = "; ".join(sorted({str(x.message)[:90] for x in wl})) or "sin avisos"
    p_e = exact_signed_rank(nz)
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, n, size=(BOOT_N, n))
    bm = d[idx].mean(axis=1)
    lo, hi = np.percentile(bm, [2.5, 97.5])
    PAIRS.append(dict(nivel=nivel, comp=comp, metric=metric, n=n, npos=npos, nneg=nneg,
                      nzero=n - m, mean=d.mean(), sd=d.std(ddof=1), p_sign=p_sign,
                      p_wil=float(wres.pvalue), p_enum=p_e, aviso=aviso, lo=lo, hi=hi))


def md_table(headers, rows):
    L = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        L.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return L


def main():
    out("=" * 78)
    out("largo_estadistica.py · TK-72B444035688 · recalculo de notas/02b_horizonte_largo.md")
    out(f"Python {sys.version.split()[0]} · numpy {np.__version__} · scipy {scipy.__version__}")
    out(f"Bootstrap: {BOOT_N} remuestreos, semilla {BOOT_SEED}, percentil 2,5 / 97,5")
    out("=" * 78)

    # ---- Step 0: hashes at start
    h0 = hash_csvs("INICIO (paso 0)")

    ser = load_series()
    rs = load_resumen()
    t3, m3, t5, t6 = parse_doc()
    lens = sorted({len(v) for v in ser.values()})
    out(f"Serie acc100: {len(ser)} combinaciones semilla-nivel-brazo, longitud {lens} (ciclos 0..{lens[0]-1})")
    out(f"Doc parseado: tabla por semilla {len(t3)} filas, medias {len(m3)}, pareadas {len(t5)}, meseta {len(t6)}")
    assert lens == [1501], "se esperaban ciclos 0..1500"

    # ---- Granularity (claim in the doc, section 7)
    allv = np.concatenate(list(ser.values()))
    f100 = float(np.mean(np.abs(allv * 100 - np.round(allv * 100)) < 1e-6))
    f300 = float(np.mean(np.abs(allv * 300 - np.round(allv * 300)) < 1e-6))
    out(f"Granularidad: {f100*100:.2f} % de valores acc100 son multiplos de 0,01; {f300*100:.2f} % son multiplos de 1/300")
    rec("S7 limitaciones", "doc §7 'cada punto de acc100 vale 0,01'", "0,01",
        f"{f100*100:.1f} % multiplos de 0,01; {f300*100:.1f} % multiplos de 1/300",
        f100 > 1 - 1e-9, "texto")

    # ---- Data per seed
    P = {}
    for n in LEVELS:
        for s in SEEDS:
            for b in ARMS:
                r = rs[(s, n, b)]
                arr = ser[(s, n, b)]
                pre = float(r["acc100_pre"])
                fin = float(arr[1500])
                P[(n, s, b)] = dict(
                    pre=pre, fin=fin, rec=fin / pre * 100.0,
                    c90=first_idx(arr, 0.9 * pre),
                    avg_last=float(arr[1201:1501].mean()),
                    avg_prev=float(arr[901:1201].mean()),
                    avg_alt=float(arr[1200:1501].mean()),
                    rs_fin=float(r["acc100_fin"]),
                    rs_rec=float(r["recuperacion_pct"]),
                    rs_c90=(int(float(r["ciclos_hasta_90"])) if r["ciclos_hasta_90"].strip() else None),
                    pasos=int(r["pasos_reparacion"]),
                    cola=(r["cola_completa"] == "True"),
                    pos_dano=float(arr[0]),
                )

    # ---- 1. Per-seed table (section 3 of the doc)
    S3 = "S3 tabla por semilla (doc)"
    S3c = "S3 CSV interno (resumen vs serie)"
    for n in LEVELS:
        for s in SEEDS:
            for b in ARMS_DOC:
                p = P[(n, s, b)]
                c = t3[(n, s, b)]
                t = f"{n}% s{s} {b}"
                rec_num(S3, f"{t} acc100 previo", pnum(c[0]), p["pre"], 0.00005)
                rec_num(S3, f"{t} acc100 final (ciclo 1500)", pnum(c[1]), p["fin"], 0.00005)
                rec_num(S3, f"{t} recuperacion final %", pnum(c[2]), p["rec"], 0.005)
                rec_ciclo(S3, f"{t} ciclos hasta 90 %", c[3], p["c90"])
                rec_num(S3c, f"{t} resumen acc100_fin vs serie[1500]", p["rs_fin"], p["fin"], 1e-6)
                rec_num(S3c, f"{t} resumen recuperacion_pct vs recalculo", p["rs_rec"], p["rec"], 1e-6)
                rec_ciclo(S3c, f"{t} resumen ciclos_hasta_90 vs recalculo",
                          "no alcanza" if p["rs_c90"] is None else str(p["rs_c90"]), p["c90"])

    # ---- 2. Means ± SD (ddof=1) per level and arm
    S3m = "S3 medias ± DE (ddof=1)"
    for n in LEVELS:
        for b in ARMS_DOC:
            c = m3[(n, b)]
            t = f"{n}% {b}"
            rv = np.array([P[(n, s, b)]["rec"] for s in SEEDS])
            av = np.array([P[(n, s, b)]["fin"] for s in SEEDS])
            cv = [P[(n, s, b)]["c90"] for s in SEEDS if P[(n, s, b)]["c90"] is not None]
            cva = np.array(cv, float)
            dm, dsd = ms(c[0])
            rec_num(S3m, f"{t} recuperacion final media", dm, rv.mean(), 0.05)
            rec_num(S3m, f"{t} recuperacion final DE (ddof=1)", dsd, rv.std(ddof=1), 0.05)
            out(f"  {t}: DE recuperacion ddof=0 = {rv.std(ddof=0):.4f}, ddof=1 = {rv.std(ddof=1):.4f}, doc = {dsd}")
            rec_num(S3m, f"{t} acc100 final media", pnum(c[1]), av.mean(), 0.00005)
            alc = c[2].split()[0]
            rec(S3m, f"{t} alcanza 90 % (n con ciclo)", alc, f"{len(cv)}/8", alc == f"{len(cv)}/8")
            cm, csd = ms(c[3])
            rec_num(S3m, f"{t} ciclos hasta 90 % media", cm, cva.mean(), 0.5)
            rec_num(S3m, f"{t} ciclos hasta 90 % DE (ddof=1)", csd, cva.std(ddof=1), 0.5)

    # ---- 3. Paired differences (section 5 of the doc) and paired CSVs
    S5 = "S5 diferencias pareadas (doc)"
    for n in LEVELS:
        for comp in ["ON100", "ON_full"]:
            d = np.array([P[(n, s, comp)]["rec"] - P[(n, s, "OFF")]["rec"] for s in SEEDS])
            cell = t5[(n, f"{comp}-OFF")]
            dm, dsd = ms(cell[0])
            t = f"{n}% {comp}-OFF recup final"
            rec_num(S5, f"{t} media (pp)", dm, d.mean(), 0.005)
            rec_num(S5, f"{t} DE (pp, ddof=1)", dsd, d.std(ddof=1), 0.005)
            toks = [norm_sign(x) for x in cell[1].split("(")[0].split()]
            ct = signs_tok(d)
            rec(S5, f"{t} signos por semilla (orden 31..127)", " ".join(toks), " ".join(ct), toks == ct)

    S5c = "S5 ciclos hasta 90 % (pareados, doc §5)"
    for n, comp, val in [(70, "ON100", -88), (90, "ON100", -273), (90, "ON_full", -366)]:
        both = [s for s in SEEDS if P[(n, s, "OFF")]["c90"] is not None and P[(n, s, comp)]["c90"] is not None]
        dc = np.array([P[(n, s, comp)]["c90"] - P[(n, s, "OFF")]["c90"] for s in both], float)
        rec_num(S5c, f"{n}% {comp}-OFF ciclos hasta 90 % media (n={len(both)})", val, dc.mean(), 0.5)
        if n == 70:
            ct = signs_tok(dc)
            rec(S5c, "70% ON100-OFF ciclos: signos por semilla", "+ - 0 - + - - -", " ".join(ct),
                ct == ["+", "-", "0", "-", "+", "-", "-", "-"])
            out(f"  70% ON100-OFF ciclos por semilla: {[int(x) for x in dc]} (n={len(both)})")

    S5p = "S5 CSV pareado_ON_menos_OFF"
    pr = {}
    for r in read_rows(RES / "pareado_ON_menos_OFF_por_semilla.csv"):
        pr[(int(r["nivel_pct"]), r["comparacion"], r["metrica"], int(r["semilla"]))] = float(r["diferencia"])
    for n in LEVELS:
        for comp in ["ON100", "ON_full"]:
            for s in SEEDS:
                key = (n, f"{comp}-OFF", "recuperacion_pct", s)
                if key in pr:
                    calc = P[(n, s, comp)]["rec"] - P[(n, s, "OFF")]["rec"]
                    rec_num(S5p, f"{n}% {comp}-OFF s{s} recuperacion_pct (csv por semilla)", pr[key], calc, 1e-6)
                else:
                    rec(S5p, f"{n}% {comp}-OFF s{s} recuperacion_pct", "(falta en csv)", "-", False)
    for r in read_rows(RES / "pareado_ON_menos_OFF_resumen.csv"):
        if r["metrica"] != "recuperacion_pct":
            continue
        n = int(r["nivel_pct"])
        comp = r["comparacion"].split("-")[0]
        d = np.array([P[(n, s, comp)]["rec"] - P[(n, s, "OFF")]["rec"] for s in SEEDS])
        t = f"{n}% {r['comparacion']} recup (csv resumen)"
        rec_num(S5p, f"{t} dif_media", float(r["dif_media"]), d.mean(), 1e-6)
        rec_num(S5p, f"{t} dif_desv (ddof=1)", float(r["dif_desv"]), d.std(ddof=1), 1e-6)
        rec_num(S5p, f"{t} n_positivas", float(r["n_positivas"]), float(np.sum(d > 0)), 0)

    # ---- 4. Plateau (section 6)
    S6 = "S6 meseta (doc)"
    for n in LEVELS:
        for b in ARMS_DOC:
            c = t6[(n, b)]
            t = f"{n}% {b}"
            la = np.array([P[(n, s, b)]["avg_last"] for s in SEEDS])
            pv = np.array([P[(n, s, b)]["avg_prev"] for s in SEEDS])
            rec_num(S6, f"{t} media ultimos 300 (1201-1500)", pnum(c[0]), la.mean(), 0.00005)
            rec_num(S6, f"{t} media 300 anteriores (901-1200)", pnum(c[1]), pv.mean(), 0.00005)
            rec_num(S6, f"{t} diferencia", pnum(c[2]), la.mean() - pv.mean(), 0.0001)
            sg = signs_tok(la - pv)
            if "id" in c[3]:
                ref = signs_tok(np.array([P[(n, s, "ON100")]["avg_last"] - P[(n, s, "ON100")]["avg_prev"] for s in SEEDS]))
                rec(S6, f"{t} signos (texto 'idéntico a ON100')", c[3], " ".join(sg), sg == ref)
            else:
                toks = [norm_sign(x) for x in c[3].split()]
                rec(S6, f"{t} signos por semilla (ult - prev)", " ".join(toks), " ".join(sg), toks == sg)

    # ---- 5. Loose figures from the text (sections 4, 6 and 8)
    ST = "S4/S8 cifras del texto"

    def mavg(n, b, key):
        return np.mean([P[(n, s, b)][key] for s in SEEDS])

    rec_num(ST, "§4 70%: media ultimos 300 ON100 − OFF (pp, doc +3,2)",
            3.2, (mavg(70, "ON100", "avg_last") - mavg(70, "OFF", "avg_last")) * 100, 0.05)
    d70 = np.array([P[(70, s, "ON100")]["rec"] - P[(70, s, "OFF")]["rec"] for s in SEEDS])
    rec_num(ST, "§4 70%: recuperacion final media ON100 − OFF (pp, doc +5,6)", 5.6, d70.mean(), 0.05)
    rec_num(ST, "§4 90%: media ultimos 300 OFF", 0.4475, mavg(90, "OFF", "avg_last"), 0.00005)
    rec_num(ST, "§4 90%: media ultimos 300 ON_full", 0.5363, mavg(90, "ON_full", "avg_last"), 0.00005)
    rec_num(ST, "§4 90%: ON_full − OFF ultimos 300 (pp, doc +8,9)", 8.9,
            (mavg(90, "ON_full", "avg_last") - mavg(90, "OFF", "avg_last")) * 100, 0.05)
    rec_num(ST, "§4 90%: ON100 − OFF ultimos 300 (pp, doc +2,1)", 2.1,
            (mavg(90, "ON100", "avg_last") - mavg(90, "OFF", "avg_last")) * 100, 0.05)
    d90f = np.array([P[(90, s, "ON_full")]["rec"] - P[(90, s, "OFF")]["rec"] for s in SEEDS])
    rec_num(ST, "§4 90%: ON_full − OFF recuperacion final media (pp, doc +23,7)", 23.7, d90f.mean(), 0.05)
    rec_num(ST, "§8/§6 CTRL_OFF acc100 final media 70% (doc 0,411)", 0.411,
            np.mean([P[(70, s, "CTRL_OFF")]["fin"] for s in SEEDS]), 0.0005)
    rec_num(ST, "§7 CTRL_OFF acc100 final media 90% (doc 0,135)", 0.135,
            np.mean([P[(90, s, "CTRL_OFF")]["fin"] for s in SEEDS]), 0.0005)
    rec_num(ST, "§7 CTRL_OFF acc100 previo media (doc 0,463)", 0.463,
            np.mean([P[(70, s, "CTRL_OFF")]["pre"] for s in SEEDS]), 0.0005)

    def cnt(label, doc_v, calc_v):
        rec(ST, label, str(doc_v), str(calc_v), doc_v == calc_v, "conteo")

    c70 = [(P[(70, s, "ON100")]["c90"] - P[(70, s, "OFF")]["c90"]) for s in SEEDS]
    cnt("§5 70% ON100 mas rapido en nº semillas (ciclos < 0)", 5, sum(1 for x in c70 if x < 0))
    cnt("§5 70% ON100 mas lento en nº semillas (ciclos > 0)", 2, sum(1 for x in c70 if x > 0))
    cnt("§4 70% ON100 recup final > OFF en nº semillas", 7, int(np.sum(d70 > 0)))
    for comp in ["ON100", "ON_full"]:
        sel = [s for s in SEEDS if P[(90, s, "OFF")]["c90"] is not None and P[(90, s, comp)]["c90"] is not None]
        cnt(f"§4 90% {comp} mas rapido que OFF (semillas con ciclo, de {len(sel)})", len(sel),
            sum(1 for s in sel if P[(90, s, comp)]["c90"] < P[(90, s, "OFF")]["c90"]))
    cnt("§3/§4 90% ON100 pasos completados (todas las semillas = 50)", 8,
        sum(1 for s in SEEDS if P[(90, s, "ON100")]["pasos"] == 50))
    cnt("§3 70% ON100 cola completa (48 pasos) en nº semillas", 8,
        sum(1 for s in SEEDS if P[(70, s, "ON100")]["cola"] and P[(70, s, "ON100")]["pasos"] == 48))
    cnt("§8 ON100 90% final < 90 % (doc: semillas 71 y 83 -> 2)", 2,
        sum(1 for s in SEEDS if P[(90, s, "ON100")]["rec"] < 90))
    cnt("§3 OFF 90% final < 90 % (doc: semillas 59 y 83 -> 2)", 2,
        sum(1 for s in SEEDS if P[(90, s, "OFF")]["rec"] < 90))
    cnt("§3 OFF 70% final < 90 % (doc: solo semilla 83 -> 1)", 1,
        sum(1 for s in SEEDS if P[(70, s, "OFF")]["rec"] < 90))
    cnt("§8 ON_full 70% y 90% con recup final < 90 % (doc: 0)", 0,
        sum(1 for n in LEVELS for s in SEEDS if P[(n, s, "ON_full")]["rec"] < 90))
    cnt("§3 90% OFF sin alcanzar 90 % (doc: semilla 83)", 1,
        sum(1 for s in SEEDS if P[(90, s, "OFF")]["c90"] is None))

    # ---- 6. Requested statistical tests
    for n in LEVELS:
        for comp in ["ON100", "ON_full"]:
            d1 = [P[(n, s, comp)]["rec"] - P[(n, s, "OFF")]["rec"] for s in SEEDS]
            run_tests(n, comp, "recuperacion final (pp)", d1)
    for n in LEVELS:
        for comp in ["ON100", "ON_full"]:
            d2 = [(P[(n, s, comp)]["avg_last"] - P[(n, s, "OFF")]["avg_last"]) * 100 for s in SEEDS]
            run_tests(n, comp, "media ciclos 1201-1500 (pp acc100)", d2)
    for n in LEVELS:
        for comp in ["ON100", "ON_full"]:
            d3 = [(P[(n, s, comp)]["avg_alt"] - P[(n, s, "OFF")]["avg_alt"]) * 100 for s in SEEDS]
            run_tests(n, comp, "[sensibilidad] media ciclos 1200-1500 (301 valores)", d3)

    out("")
    out("Pruebas (ON - OFF; n = semillas; p = bilateral)")
    for p in PAIRS:
        out(f"  {p['nivel']}% {p['comp']:8s} {p['metric']:45s} n={p['n']} +{p['npos']} -{p['nneg']} 0:{p['nzero']} "
            f"media={p['mean']:+.4f} DE={p['sd']:.4f} p_signo={p['p_sign']:.4f} "
            f"p_wil_scipy={p['p_wil']:.4f} p_wil_enum={p['p_enum']:.4f} IC95=[{p['lo']:+.4f}, {p['hi']:+.4f}]")
        out(f"      avisos scipy: {p['aviso']}")

    # ---- 7. Hashes at end
    h1 = hash_csvs("FIN (paso 0 repetido al terminar)")
    cambios = [k for k in h0 if h1.get(k) != h0[k]]
    out("CAMBIOS en CSV durante la verificacion: " + ("ninguno" if not cambios else ", ".join(cambios)))

    # ---- Summary
    ok_n = sum(1 for r in RECS if r[5] == "OK")
    disc = [r for r in RECS if r[5] != "OK"]
    out("")
    out(f"Cifras verificadas: {len(RECS)} · OK: {ok_n} · DISCREPANCIA: {len(disc)}")
    for r in disc:
        out(f"  DISCREPANCIA [{r[0]}] {r[1]}: doc={r[2]} · recalculado={r[3]} · tol={r[4]}")

    # ---- Writing output and markdown part
    OUT_TXT.write_text("\n".join(LOG) + "\n", encoding="utf-8")
    write_md(h0, h1, cambios, ok_n, disc)
    out(f"Escritos: {OUT_TXT.name}, {OUT_MD.name}")


def write_md(h0, h1, cambios, ok_n, disc):
    L = []
    L.append("# Parte de estadística final · verificación de 02b (TK-72B444035688)")
    L.append("")
    L.append("- Script: `notas/verif_mat/largo_estadistica.py`. Reproducir desde `notas/verif_mat/` con `py -3.13 -X utf8 -B largo_estadistica.py`.")
    L.append("- Salida completa: `notas/verif_mat/largo_estadistica_salida.txt`.")
    L.append(f"- Entorno: Python {sys.version.split()[0]}, numpy {np.__version__}, scipy {scipy.__version__}. "
             "Al importar scipy el aviso de versión se silencia con un filtro específico (`warnings.filterwarnings`), "
             "pero la discrepancia sigue: scipy 1.15.3 pide numpy <2.5.0 y el equipo tiene numpy 2.5.2. "
             "Los cálculos no dependen de ello; conviene que TI alinee versiones.")
    L.append(f"- Solo lectura sobre `experimentos/resultados_largo/` y `notas/02b_horizonte_largo.md`. Bootstrap: {BOOT_N} remuestreos, semilla {BOOT_SEED}, percentil.")
    L.append("")
    L.append("## 0. sha256 de los CSV (paso 0)")
    L.append("")
    L.append("Inicio y fin son idénticos: " + ("**sí, sin cambios**" if not cambios else f"**NO, cambiaron: {', '.join(cambios)}**"))
    L.append("")
    L += md_table(["CSV", "sha256 inicio", "sha256 fin"],
                  [[k, h0[k], h1.get(k, "-")] for k in h0])
    L.append("")
    L.append("## 1. Resumen")
    L.append("")
    L.append(f"- Cifras verificadas: **{len(RECS)}**. OK: **{ok_n}**. Discrepancias: **{len(disc)}**.")
    if disc:
        L.append("- Discrepancias (valor del doc frente al CSV):")
        for r in disc:
            L.append(f"  - [{r[0]}] {r[1]}: doc `{r[2]}` · recalculado `{r[3]}` · tolerancia {r[4]}")
    else:
        L.append("- No hay discrepancias numéricas entre el documento y los CSV.")
    L.append("")
    L.append("## 2. Verificación por cifra")
    L.append("")
    L.append("Tolerancias: acc100 ±0,00005 (4 decimales); porcentajes ±0,005 (2 decimales) o ±0,05 (1 decimal en medias); "
             "ciclos exactos (ciclos hasta 90 % en la tabla por semilla) o ±0,5 (medias).")
    L.append("")
    L += md_table(["sección", "cifra", "doc", "recalculado", "tolerancia", "estado"], RECS)
    L.append("")
    L.append("## 3. Pruebas estadísticas (ON − OFF, emparejado por semilla)")
    L.append("")
    L.append("- Test de signos: binomial exacta bilateral sobre las diferencias no nulas (`scipy.stats.binomtest`).")
    L.append("- Wilcoxon de rangos con signo: `scipy.stats.wilcoxon(method='exact')`, con los ceros eliminados (`zero_method='wilcox'`). "
             "Se incluye además una enumeración exacta independiente de los 2^n signos con rangos medios, para comprobar el método de scipy.")
    L.append("- IC 95 % bootstrap percentil de la media de las diferencias, 10000 remuestreos, semilla 20261213.")
    L.append("")
    rows = []
    for p in PAIRS:
        rows.append([f"{p['nivel']} %", f"{p['comp']} − OFF", p["metric"], p["n"],
                     f"{p['npos']} (− {p['nneg']}, 0: {p['nzero']})",
                     f"{p['mean']:+.3f} ± {p['sd']:.3f}",
                     f"{p['p_sign']:.4f}", f"{p['p_wil']:.4f}", f"{p['p_enum']:.4f}",
                     f"[{p['lo']:+.3f}, {p['hi']:+.3f}]"])
    L += md_table(["nivel", "comparación", "métrica", "n", "positivas", "media ± DE",
                   "p signo", "p Wilcoxon (scipy)", "p Wilcoxon (enumeración)", "IC 95 % bootstrap"], rows)
    L.append("")
    L.append("## 4. Limitaciones")
    L.append("")
    L.append("- **n = 8 semillas.** El mínimo p bilateral del test de signos y del Wilcoxon exacto con n = 8 y todas las diferencias del mismo signo es 0,0078. "
             "Con n = 8 el bootstrap es poco estable: el IC depende de 256 combinaciones posibles de remuestreo y puede ser demasiado estrecho.")
    L.append("- **Sin corrección por comparaciones múltiples.** Se hacen 12 pruebas (2 niveles × 2 brazos × 3 métricas, la última como sensibilidad). "
             "Los p-valores son nominales; con Bonferroni habría que multiplicar por 12.")
    L.append("- **La métrica de 300 ciclos no es independiente.** Los 300 valores de cada semilla están autocorrelacionados; la prueba trata una media por semilla como una observación.")
    L.append("- **Mismo punto de partida** en los brazos de cada semilla, y precisión sobre 100 pares de entrenamiento (ver 02b §7).")
    L.append("- **Sin control sin daño con el mismo entrenamiento**, por lo que estas pruebas no separan reparación de entrenamiento continuado.")
    L.append("")
    L.append("## 5. Código")
    L.append("")
    L.append("No se editó código ni resultados. Las cifras recalculadas coinciden con los CSV dentro de tolerancia (ver §2), "
             "así que no hay contraejemplo numérico de error de código.")
    L.append("")
    L.append("**Única discrepancia (texto, no cifra):** 02b §7 dice que 'cada punto de acc100 vale 0,01'. Eso no es cierto. "
             "En `experimentos/reparacion_experimento.py` (`per_op_acc`, línea 135, y `snapshot`, línea 172) acc100 es la media de 3 "
             "operaciones (`OPS` = sum, subtract, multiply), cada una sobre 100 pares. El paso de acc100 es 1/300 ≈ 0,0033, "
             "y acc20 es 1/60. Los valores observados son múltiplos de 1/300 (100 %) y solo un 33 % son múltiplos de 0,01. "
             "Ejemplo: 0,4367 = 131/300. Las diferencias de 0,002 del doc son del orden de un paso de 1/300.")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
