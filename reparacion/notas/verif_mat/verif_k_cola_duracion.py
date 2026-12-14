# -*- coding: utf-8 -*-
"""TK-A7F6472CA1B4 · Verification of k (damage), tail length, duration and determinism.

Read-only on experimentos/ and on the original of the network. Writes only to notas/verif_mat/.
Works with both project layouts, without absolute paths and without sys.path:
  - reparacion/        : original at sovereign_original/Sovereign_MLP_math_MVP.py
  - github/reparacion/ : original at the repo root (two levels above reparacion/)
The original is located with importlib and validated by sha256 before use.
Usage (from any directory):  py -3.13 -X utf8 -B notas\\verif_mat\\verif_k_cola_duracion.py

Point 3 (duration): simulates the exact end-of-repair cycle with the real ThreeSovereigns class
calling record_and_tick and end_recovery_if_due in the same order as run_arm
(reparacion_experimento.py). Cross-checks the result against the values already saved in
repair_results.json (fin_reparacion_ciclo, pasos_reparacion).
Cross-check with 03: compares k, tail, duration, end and steps of ON100 with the figures of
notas/03_verificacion_matematica.md (section c).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import z3

HERE = Path(__file__).resolve().parent      # <root>/notas/verif_mat
PROJ = HERE.parents[1]                      # reparacion/ or github/reparacion/
NOMBRE_ORIG = "Sovereign_MLP_math_MVP.py"
CANDIDATOS_ORIG = (
    PROJ / "sovereign_original" / NOMBRE_ORIG,   # reparacion/ layout
    HERE.parents[2] / NOMBRE_ORIG,               # github/ layout: repo root, two levels above reparacion/
)
EXP = PROJ / "experimentos"
OUT_MD = HERE / "parte_k_determinismo.md"
ORIG_SHA256 = "00a6ae52c82de6a5728ab794f1f3eba98da269681065f075979a8fc4a75f9515"   # sha256 of Sovereign_MLP_math_MVP.py


def ruta_rel(p: Path) -> str:
    """Path relative to the script (never absolute), to show in the output."""
    return Path(os.path.relpath(p, HERE)).as_posix()


def localizar_original() -> Path:
    for c in CANDIDATOS_ORIG:
        if c.is_file():
            return c
    raise SystemExit("no encuentro " + NOMBRE_ORIG + " en: " + ", ".join(ruta_rel(c) for c in CANDIDATOS_ORIG))


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cargar_original(path: Path):
    """Loads the original by path (no sys.path or local copy) after validating its sha256."""
    import importlib.util
    h = sha256(path)
    if h != ORIG_SHA256:
        raise SystemExit(f"hash inesperado en {ruta_rel(path)}: {h} (esperado {ORIG_SHA256})")
    spec = importlib.util.spec_from_file_location("Sovereign_MLP_math_MVP", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ORIG = localizar_original()
if not EXP.is_dir():
    raise SystemExit("no encuentro experimentos/ en " + ruta_rel(EXP))
sov = cargar_original(ORIG)
N_ACT = 12                   # active before the damage (checked against zonas[].activas_antes)
NIVELES = [(50, 0.50), (70, 0.70), (90, 0.90)]   # (pct, literal float from LEVELS)
F = 600                      # branch cycle: 3*150 + 150 (verified below with fin_reparacion_ciclo)
STEPS_IN_100 = 50
# Reference figures from notas/03_verificacion_matematica.md (section c) and salida_consolidacion_03.txt
CIFRAS_03 = {
    50: dict(k=6,  cola=36, dur=74,  fin_full=672, pasos100=36, fin100=672, completa100=True),
    70: dict(k=8,  cola=48, dur=98,  fin_full=696, pasos100=48, fin100=696, completa100=True),
    90: dict(k=11, cola=66, dur=134, fin_full=732, pasos100=50, fin100=700, completa100=False),
}
LINES = []


def out(s=""):
    LINES.append(s)
    print(s)


# ------------------------------------------------------------------ 1. k
def k_exacto(pct: int, n: int) -> int:
    return max(1, math.floor(Fraction(pct, 100) * n + Fraction(1, 2)))


def k_float(level: float, n: int) -> int:          # literal copy of pick_killed
    return max(1, int(math.floor(level * n + 0.5)))


def z3_k(pct: int, n: int, k_ok: int):
    k = z3.Int("k")
    x = z3.Q(pct, 100) * n + z3.RealVal(1) / 2
    base = [k >= 0, z3.ToReal(k) <= x, x < z3.ToReal(k) + 1]   # k = floor(x)
    s1 = z3.Solver(); s1.add(base); s1.add(k == k_ok)
    s2 = z3.Solver(); s2.add(base); s2.add(k != k_ok)
    return str(s1.check()), str(s2.check())   # expected: sat, unsat


# sweep: float versus Fraction for every n in 1..12 and levels 1 %..100 %
discrep_float = []
for n in range(1, 13):
    for pct in range(1, 101):
        if k_float(pct / 100, n) != k_exacto(pct, n):
            discrep_float.append((n, pct, k_float(pct / 100, n), k_exacto(pct, n)))

R = json.loads((EXP / "resultados" / "repair_results.json").read_text(encoding="utf-8"))
zonas = R["zonas"]
diag = {(d["semilla"], d["nivel_pct"]): d for d in R["diagnostico_zona_por_defecto"]}
resumen = R["resumen_semilla_nivel"]

tabla_k = []
for pct, lvl in NIVELES:
    kx, kf = k_exacto(pct, N_ACT), k_float(lvl, N_ACT)
    z = z3_k(pct, N_ACT, kx)
    esperado = {50: 6, 70: 8, 90: 11}[pct]
    tabla_k.append((pct, lvl, N_ACT, kx, kf, z[0], z[1], esperado))
ok_k = all(r[3] == r[4] == r[7] and r[5] == "sat" and r[6] == "unsat" for r in tabla_k)

# consistency with the real JSON
json_k_ok = True
filas_zona = []
for z in zonas:
    pct = z["nivel_pct"]; seed = z["semilla"]
    dg = diag[(seed, pct)]
    k_json = z["neuronas_danadas"]
    cond = (z["activas_antes"] == N_ACT
            and k_json == k_exacto(pct, z["activas_antes"]) == k_float(pct / 100, z["activas_antes"])
            and len(dg["neuronas_danadas"]) == k_json
            and z["zona_tamano"] == 6 * k_json
            and z["ON_full_duracion"] == 2 * z["zona_tamano"] + 2
            and z["cola_incompleta_con_100_ciclos"] == (z["zona_tamano"] > STEPS_IN_100))
    json_k_ok &= cond
    filas_zona.append((seed, pct, k_json, z["zona_tamano"], z["ON_full_duracion"], cond))


# ------------------------------------------------------------------ 2 and 3. tail and duration (real simulation)
def zone_lists(killed):           # literal copy of reparacion_experimento.zone_lists (line 206)
    nodes = [int(h) for h in killed]
    w1 = [(i, int(h)) for h in killed for i in range(sov.INPUT_DIM)]
    w2 = [(int(h), j) for h in killed for j in range(sov.OUTPUT_DIM)]
    return nodes, w1, w2


def simular(seed: int, killed, arm: str):
    base = sov.TinyMLP(seed + 101)
    net = base.clone()
    sv = sov.ThreeSovereigns(net, seed, prune_probability=sov.WEAK_PRUNE_PROB)
    for h in killed:                                  # copy of damage_sovereign
        net.active[h] = False
        net.W1_mask[:, h] = False
        net.W2_mask[h, :] = False
        sv.neuron_life[h] = 0.0
        sv.W1_life[:, h] = 0.0
        sv.W2_life[h, :] = 0.0
    nodes, w1, w2 = zone_lists(killed)
    L = len(nodes) + len(w1) + len(w2)
    dur = 100 if arm == "ON100" else 2 * L + 2
    sv.start_recovery(F, affected_hidden=nodes, affected_W1_paths=w1, affected_W2_paths=w2, duration=dur)
    queue_len = len(sv.recovery_queue)
    rng = np.random.default_rng(seed)
    fin = None
    prev = sv.recovery_active
    for cycle in range(F + 1, F + 301):               # same loop as run_arm
        pares = rng.integers(0, 10, size=(16, 2))
        x = sov.encode_x(pares)
        h, _ = net.forward(x)
        sv.record_and_tick(cycle, x, h, 0)
        sv.end_recovery_if_due(cycle)
        if prev and not sv.recovery_active and fin is None:
            fin = cycle
        prev = sv.recovery_active
    ticks = [e["cycle"] for e in sv.events if e["event"].startswith("recovery_repair")]
    ended = [e for e in sv.events if e["event"] == "recovery_ended"]
    completa = bool(ended[0]["queue_completed"]) if ended else None
    espacio_ok = all(c % 2 == 0 for c in ticks) and all(b - a == 2 for a, b in zip(ticks, ticks[1:]))
    return {"L": L, "queue_len": queue_len, "dur": dur, "pasos": int(sv.recovery_cursor),
            "fin": fin, "completa": completa, "primer_tick": ticks[0] if ticks else None,
            "espacio_ok": espacio_ok}


# Row by row (24 cases = 8 seeds x 3 levels)
sim_rows = []
for z in zonas:
    seed, pct = z["semilla"], z["nivel_pct"]
    killed = diag[(seed, pct)]["neuronas_danadas"]
    k = len(killed)
    j_on100 = next(r for r in resumen if r["semilla"] == seed and r["nivel_pct"] == pct and r["brazo"] == "ON100")
    j_full = next(r for r in resumen if r["semilla"] == seed and r["nivel_pct"] == pct and r["brazo"] == "ON_full")
    s100 = simular(seed, killed, "ON100")
    sfull = simular(seed, killed, "ON_full")
    # analytical expectation
    L = 6 * k
    exp_full = dict(fin=F + 2 * L, pasos=L, completa=True)
    if 2 * L <= 100:
        exp_100 = dict(fin=F + 2 * L, pasos=L, completa=True)
    else:
        exp_100 = dict(fin=F + 100, pasos=100 // 2, completa=False)
    ok_sim = (sfull["L"] == L and sfull["queue_len"] == L and sfull["dur"] == 2 * L + 2
              and sfull["fin"] == exp_full["fin"] and sfull["pasos"] == exp_full["pasos"]
              and sfull["completa"] is True and sfull["espacio_ok"]
              and s100["L"] == L and s100["fin"] == exp_100["fin"] and s100["pasos"] == exp_100["pasos"]
              and s100["completa"] == exp_100["completa"] and s100["espacio_ok"])
    # cross-check with the real JSON (experiment run)
    ok_json = (j_full["fin_reparacion_ciclo"] == sfull["fin"] and j_full["pasos_reparacion"] == sfull["pasos"]
               and j_full["cola_completa"] is True
               and j_on100["fin_reparacion_ciclo"] == s100["fin"] and j_on100["pasos_reparacion"] == s100["pasos"]
               and j_on100["cola_completa"] == s100["completa"])
    sim_rows.append(dict(seed=seed, pct=pct, k=k, L=L, s100=s100, sfull=sfull, ok_sim=ok_sim,
                         ok_json=ok_json, j100=(j_on100["fin_reparacion_ciclo"], j_on100["pasos_reparacion"], j_on100["cola_completa"]),
                         jfull=(j_full["fin_reparacion_ciclo"], j_full["pasos_reparacion"], j_full["cola_completa"])))

ok_cola = all(r["sfull"]["L"] == r["L"] == 6 * r["k"] for r in sim_rows)
ok_dur = all(r["sfull"]["dur"] == 2 * r["L"] + 2 and r["sfull"]["completa"] and r["sfull"]["fin"] <= F + r["sfull"]["dur"] for r in sim_rows)
ok_sim_all = all(r["ok_sim"] for r in sim_rows)
ok_json_all = all(r["ok_json"] for r in sim_rows)

# ------------------------------------------------------------------ 4. determinism
# det_run1/det_run2 are neither regenerated nor used here. The comparison is against the hashes
# recorded in experimentos/LOG_determinismo.txt (resultados/ column = reference).
RES = EXP / "resultados"
LOG_DET = EXP / "LOG_determinismo.txt"
PAT_FILA = re.compile(r"^(\S+\.(?:csv|json))\s+([0-9a-f]{64})\s+([0-9a-f]{64})\s+([0-9a-f]{64})\s*$")
CSVS = sorted(p.name for p in RES.glob("*.csv"))
log_filas = {}
for linea in LOG_DET.read_text(encoding="utf-8").splitlines():
    m = PAT_FILA.match(linea)
    if m:
        log_filas[m.group(1)] = (m.group(2), m.group(3), m.group(4))   # (resultados, det_run1, det_run2)
log_csv = {n: v for n, v in log_filas.items() if n.endswith(".csv")}
LOG_OK = len(CSVS) == 6 and set(log_csv) == set(CSVS)
hash_res = {n: sha256(RES / n) for n in CSVS}
csv_ok = LOG_OK and all(hash_res[n] == log_csv[n][0] for n in CSVS)
det_presentes = {d: (EXP / d).is_dir() for d in ("det_run1", "det_run2")}
hash_json_res = sha256(RES / "repair_results.json")
json_ok = "repair_results.json" in log_filas and hash_json_res == log_filas["repair_results.json"][0]
json_det_ok = json_ok


# ------------------------------------------------------------------ 5. cross-check with the figures of 03
filas_03 = []
ok_03 = True
for r in sim_rows:
    ref = CIFRAS_03[r["pct"]]
    cond = (r["k"] == ref["k"] and r["L"] == ref["cola"] == r["sfull"]["L"]
            and r["sfull"]["dur"] == ref["dur"] and r["sfull"]["fin"] == ref["fin_full"]
            and r["sfull"]["pasos"] == ref["cola"]
            and r["s100"]["fin"] == ref["fin100"] and r["s100"]["pasos"] == ref["pasos100"]
            and r["s100"]["completa"] == ref["completa100"])
    ok_03 &= cond
    filas_03.append((r["seed"], r["pct"], r["k"], r["L"], r["sfull"]["dur"], r["sfull"]["fin"],
                     r["s100"]["pasos"], r["s100"]["fin"], cond))


# ------------------------------------------------------------------ report
out("# Parte k, cola, duracion y determinismo · verificacion (TK-A7F6472CA1B4)")
out()
out("Script: `notas/verif_mat/verif_k_cola_duracion.py` (salida reproducible con `py -3.13 -X utf8 -B`).")
out(f"Red usada: `{ruta_rel(ORIG)}` (SHA-256 `{sha256(ORIG)}`), cargada por importlib tras validar el hash.")
out()
out("## 1. Numero de neuronas danadas k")
out()
out("Formula del experimento: `k = max(1, floor(nivel*n_activas + 0,5))` (`experimentos/reparacion_experimento.py:184`), con n_activas = 12. Comprobacion exacta con `Fraction`, con flotantes como en el codigo, y con Z3 (`k = floor(x)` con `x` real exacto; `sat` para el k esperado y `unsat` para cualquier otro k).")
out()
out("| Nivel | nivel (float) | n_activas | x = nivel·n+0,5 (exacto) | k Fraction | k float | Z3 k correcto | Z3 otro k | k esperado | Veredicto |")
out("|---|---|---|---|---|---|---|---|---|---|")
for pct, lvl, n, kx, kf, zs, zu, esp in tabla_k:
    x = Fraction(pct, 100) * n + Fraction(1, 2)
    v = "OK" if (kx == kf == esp and zs == "sat" and zu == "unsat") else "DISCREPANCIA"
    out(f"| {pct} % | {lvl} | {n} | {float(x)} | {kx} | {kf} | {zs} | {zu} | {esp} | {v} |")
out()
out(f"Barrido float frente a Fraction (n = 1..12, niveles 1 %..100 %): {len(discrep_float)} discrepancias" +
    ("" if not discrep_float else f": {discrep_float[:10]}"))
out()
out(f"Coherencia con `repair_results.json` (zonas y diagnostico, 24 casos): **{'OK' if json_k_ok else 'DISCREPANCIA'}**. "
    "Cada caso tiene activas_antes = 12, k del JSON = formula, lista de neuronas danadas de longitud k, zona = 6k y duracion = 2·zona + 2.")
out()
out("| Semilla | Nivel | k | zona (6k) | duracion ON_full | cumple |")
out("|---|---|---|---|---|---|")
for seed, pct, k, zt, dur, cond in filas_zona:
    out(f"| {seed} | {pct} % | {k} | {zt} | {dur} | {'si' if cond else 'NO'} |")
out()
out(f"**Veredicto punto 1 (k):** {'OK' if (ok_k and json_k_ok and not discrep_float) else 'DISCREPANCIA'} para 6, 8 y 11 con 50 %, 70 % y 90 %. El barrido float frente a Fraction ({'sin' if not discrep_float else 'con'} discrepancias en n=1..12) no afecta a estos tres niveles.")
out()
out("## 2. Longitud de cola")
out()
out("Codigo: `start_recovery` construye la cola como neuronas + caminos W1 + caminos W2 (`sovereign_original/Sovereign_MLP_math_MVP.py:427-467`, cola en 458-460; en la estructura github/ el mismo archivo esta en la raiz del repo). La zona de `experimentos/reparacion_experimento.py:206-210` da 1 neurona + INPUT_DIM=2 caminos W1 + OUTPUT_DIM=3 caminos W2 = 6 por neurona. Se ha llamado a la clase real con las 24 zonas dañadas reales (listas de `diagnostico_zona_por_defecto`).")
out()
out("| Semilla | Nivel | k | Cola esperada 6k | Cola real | zona_tamano JSON | Veredicto |")
out("|---|---|---|---|---|---|---|")
for r in sim_rows:
    zt = next(z["zona_tamano"] for z in zonas if z["semilla"] == r["seed"] and z["nivel_pct"] == r["pct"])
    ok = r["sfull"]["L"] == 6 * r["k"] == zt
    out(f"| {r['seed']} | {r['pct']} % | {r['k']} | {6*r['k']} | {r['sfull']['L']} | {zt} | {'OK' if ok else 'DISCREPANCIA'} |")
out()
out(f"**Veredicto punto 2 (cola):** {'OK' if ok_cola else 'DISCREPANCIA'}. Cola de 36, 48 y 66 elementos para k = 6, 8 y 11.")
out()
out("## 3. Duracion frente al ciclo de termino")
out()
out("Mecanismo (leido en el codigo):")
out("- `start_recovery` fija `recovery_until = ciclo + max(2, int(duracion))` (`Sovereign_MLP_math_MVP.py:463`).")
out("- `record_and_tick` llama a `_recovery_step` solo en ciclos pares, `if cycle % 2 == 0` (`Sovereign_MLP_math_MVP.py:310-313`): un elemento de cola por tick.")
out("- `_recovery_step` termina la reparacion cuando `cycle >= recovery_until` o cuando la cola se agota (`Sovereign_MLP_math_MVP.py:495-497`). `end_recovery_if_due` (linea 499) corta en `cycle > recovery_until`.")
out("- Con F = 600 (par), los ticks caen en F+2, F+4, ...: el paso m-esimo ocurre en F+2m, y la cola de L elementos se completa en F+2L.")
out("- Con duracion 2L+2 quedan L+1 ticks disponibles: sobra exactamente 1 tick.")
out("- Con duracion 100 quedan 50 ticks; la cola de L > 50 no se completa (`cola_incompleta_con_100_ciclos`).")
out()
out("Simulacion: `ThreeSovereigns` real, 300 ciclos post-dano con `record_and_tick` + `end_recovery_if_due` (mismo orden que `run_arm`). La duracion y el termino no dependen del estado de la red, solo de la cola. Se cruza con `fin_reparacion_ciclo` y `pasos_reparacion` de `repair_results.json`.")
out()
out("| Semilla | k | L | ON_full duracion | ON_full fin sim | ON_full pasos sim | ON100 fin sim | ON100 pasos sim | ON100 completa sim | ON100 fin JSON | ON100 pasos JSON | Veredicto |")
out("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in sim_rows:
    out(f"| {r['seed']} · {r['pct']} % | {r['k']} | {r['L']} | {r['sfull']['dur']} | {r['sfull']['fin']} | {r['sfull']['pasos']} | "
        f"{r['s100']['fin']} | {r['s100']['pasos']} | {r['s100']['completa']} | {r['j100'][0]} | {r['j100'][1]} | "
        f"{'OK' if (r['ok_sim'] and r['ok_json']) else 'DISCREPANCIA'} |")
out()
out(f"**Veredicto punto 3 (duracion):** duracion = 2L+2 {'alcanza' if ok_dur else 'NO alcanza'} para completar la cola en las 24 zonas: "
    f"la cola termina en F+2L = F+72, F+96 o F+132 segun k, dentro del limite F+74, F+98 o F+134 ({'OK' if ok_sim_all else 'DISCREPANCIA en simulacion'}). "
    f"Cruce con el JSON real: {'OK' if ok_json_all else 'DISCREPANCIA'}. "
    "Con duracion 100 la cola de k = 11 (66 elementos) queda incompleta: termina en F+100 con 50 de 66 pasos; las de k = 6 y k = 8 si se completan (fin F+72 y F+96).")
out()
out("## 4. Determinismo")
out()
out("Las carpetas `experimentos/det_run1/` y `experimentos/det_run2/` no estan presentes en el momento de esta verificacion "
    f"(det_run1: {'si' if det_presentes['det_run1'] else 'no'}; det_run2: {'si' if det_presentes['det_run2'] else 'no'}). "
    "No se regeneran ni se usan aqui. Los hashes de esas corridas constan en `experimentos/LOG_determinismo.txt`, que es la fuente de comparacion.")
out()
out("SHA-256 de los CSV de `experimentos/resultados/` frente a los registrados en el LOG (parseado de `LOG_determinismo.txt`):")
out()
out("| Archivo | resultados/ (calculado ahora) | resultados/ (LOG) | det_run1 (LOG) | det_run2 (LOG) | Veredicto |")
out("|---|---|---|---|---|---|")
for n in CSVS:
    lg = log_csv.get(n, ("-", "-", "-"))
    out(f"| {n} | `{hash_res[n][:16]}…` | `{lg[0][:16]}…` | `{lg[1][:16]}…` | `{lg[2][:16]}…` | {'IGUAL' if hash_res[n] == lg[0] else 'DIFIERE'} |")
out()
out(f"Log parseado de forma fiable (6 CSV presentes en el log): **{'si' if LOG_OK else 'no'}**. "
    f"Veredicto CSV: **{'OK' if csv_ok else 'DISCREPANCIA'}**.")
out()
lg_json = log_filas.get("repair_results.json", ("-",))[0]
out(f"SHA-256 de `repair_results.json` en `resultados/`: `{hash_json_res[:16]}…`; referencia en el LOG: `{lg_json[:16]}…`. "
    f"{'Coincide' if json_ok else 'NO coincide'} con el LOG. Las diferencias entre corridas del JSON (solo `tiempo_s`, segun el LOG) no se recomprueban aqui.")
out()
out(f"**Veredicto punto 4 (determinismo):** CSV {'OK' if csv_ok else 'DISCREPANCIA'}; JSON {'OK: coincide con la referencia del LOG' if json_det_ok else 'DISCREPANCIA con el LOG'}.")
out()
out("## 5. Cruce con las cifras de 03")
out()
out("Referencia (`notas/03_verificacion_matematica.md` §c, `notas/verif_mat/salida_consolidacion_03.txt`): k = 6/8/11; cola = 36/48/66; duracion = 74/98/134; fin ON_full = 672/696/732; ON100 completa 36 y 48 pasos (fin 672 y 696) y a 90 % completa 50 de 66 (fin 700).")
out()
out("| Semilla | Nivel | k | L | duracion ON_full | fin ON_full | ON100 pasos | ON100 fin | Veredicto |")
out("|---|---|---|---|---|---|---|---|---|")
for seed, pct, k, L, dur, fin, p100, f100, cond in filas_03:
    out(f"| {seed} | {pct} % | {k} | {L} | {dur} | {fin} | {p100} | {f100} | {'OK' if cond else 'DISCREPANCIA'} |")
out()
out(f"**Veredicto cruce con 03:** {'OK' if ok_03 else 'DISCREPANCIA'} en las 24 filas.")
out()
out("## 6. Higiene de rutas y codigo")
out()
out("Busqueda de rutas absolutas de usuario, de correo personal e importacion manual de rutas en el propio script y en esta salida.")
out()
# the file itself is scanned without writing the searched strings literally
PROHIBIDOS = ("C:" + "\\" + "Users", "@" + "gmail", "sys" + ".path" + ".insert")
fuente = Path(__file__).read_text(encoding="utf-8")
texto_informe = "\n".join(LINES)
hits_fuente = [p for p in PROHIBIDOS if p in fuente]
hits_informe = [p for p in PROHIBIDOS if p in texto_informe]
rutas_abs = re.findall(r"(?<![A-Za-z])[A-Za-z]:[\\/]", texto_informe) + re.findall(r"(?<![A-Za-z])[A-Za-z]:[\\/]", fuente)
ok_higiene = not (hits_fuente or hits_informe or rutas_abs)
out(f"- Script: {'sin hits' if not hits_fuente else 'HITS: ' + str(hits_fuente)}.")
out(f"- Salida: {'sin hits' if not hits_informe else 'HITS: ' + str(hits_informe)}.")
out(f"- Rutas absolutas (letra de unidad) en script o salida: {'ninguna' if not rutas_abs else 'HITS: ' + str(rutas_abs[:5])}.")
out(f"- Originales localizados en: `{ruta_rel(ORIG)}`.")
out()
out(f"**Veredicto higiene:** {'OK' if ok_higiene else 'DISCREPANCIA'}.")
out()
out("## Resumen de veredictos")
out()
out("| Punto | Veredicto |")
out("|---|---|")
out(f"| 1. k = floor(nivel·12+0,5) = 6, 8, 11 | {'OK' if (ok_k and json_k_ok and not discrep_float) else 'DISCREPANCIA'} |")
out(f"| 2. Cola 6 por neurona (36, 48, 66) | {'OK' if ok_cola else 'DISCREPANCIA'} |")
out(f"| 3. Duracion 2·cola+2 alcanza para completar la cola | {'OK' if (ok_dur and ok_sim_all and ok_json_all) else 'DISCREPANCIA'} |")
out(f"| 4. Determinismo: CSV de resultados/ = LOG y JSON = referencia del LOG | {'OK' if (csv_ok and json_det_ok) else 'DISCREPANCIA'} |")
out(f"| 5. Cifras de 03 (k, cola, duracion, fin, ON100 50/66) | {'OK' if ok_03 else 'DISCREPANCIA'} |")
out(f"| 6. Sin rutas absolutas ni patrones prohibidos (ver seccion 6) | {'OK' if ok_higiene else 'DISCREPANCIA'} |")

todo_ok = (ok_k and json_k_ok and not discrep_float and ok_cola and ok_dur and ok_sim_all and ok_json_all
           and csv_ok and json_det_ok and ok_03 and ok_higiene)
OUT_MD.write_text("\n".join(LINES) + "\n", encoding="utf-8")
print(f"\nEscrito: {ruta_rel(OUT_MD)}")
print(f"Veredicto global: {'OK' if todo_ok else 'DISCREPANCIA'}")
sys.exit(0 if todo_ok else 1)
