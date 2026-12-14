# -*- coding: utf-8 -*-
"""Sovereign repair experiment after massive damage: ON (start_recovery) vs OFF vs control.

Usage (always with the py -3.13 launcher and UTF-8):
  py -3.13 -X utf8 experimentos\\reparacion_experimento.py --quick
  py -3.13 -X utf8 experimentos\\reparacion_experimento.py
  py -3.13 -X utf8 experimentos\\reparacion_experimento.py --outdir experimentos\\otra_ejecucion

Design (see task TK-BAC9FB6BBB1B):
  1. For each seed, ThreeSovereigns is trained with the published configuration (150 + 150 cycles)
     and the branch point is saved (deepcopy of model, sovereign, control and RNG state).
  2. Deterministic massive damage (own RNG seed+55555) on a fraction of the active hidden neurons
     and on all their W1/W2 paths (life 0, mask False, active False). Levels 50 %, 70 %, 90 %.
  3. From identical copies of the damaged state, training continues with replay (same batches and RNG):
       OFF      : no start_recovery; CREAR keeps its normal cycle.
       ON100    : start_recovery right after the damage with duration=100.
       ON_full  : duration = 2*queue_size + 2 (one element every 2 cycles).
       CTRL_OFF : OrdinaryControl damaged the same way, without repair (contrast network without repair).
  4. Metrics every 10 cycles and at milestones (antes_dano, justo_despues, fin_reparacion, final).
  5. Statistics per level: mean +- standard deviation across seeds and paired difference ON - OFF per seed, with sign.

This script does NOT modify the repair mechanism: it only invokes (start_recovery) and measures it.
The original is loaded from sovereign_original/Sovereign_MLP_math_MVP.py with importlib (no local copy and
without sys.path). No __pycache__ is written (sys.dont_write_bytecode) and the original writes nothing on import
(its .npz files are only generated in run_one_seed, which is not called). Outputs are validated to stay inside the project folder.
"""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True  # no dejar __pycache__ dentro de sovereign_original/

import argparse
import copy
import csv
import importlib.util
import json
import math
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent  # carpeta reparacion/ (en el diseno actual y en el del repo publicado)


def _fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(2)


def _resolve_orig_path(explicit):
    """Search for the original. With --orig-path only that path is used (no silent fallback to another).
    Without it: (b) PROJECT/sovereign_original/Sovereign_MLP_math_MVP.py; (c) repo root, HERE.parent.parent."""
    if explicit:
        p = Path(explicit).resolve()
        if not p.is_file():
            _fail(f"--orig-path no es un archivo existente: {explicit}")
        return p, "--orig-path"
    candidatos = [
        (PROJECT / "sovereign_original" / "Sovereign_MLP_math_MVP.py", "sovereign_original/"),
        (HERE.parent.parent / "Sovereign_MLP_math_MVP.py", "raiz del repo"),
    ]
    for p, etiqueta in candidatos:
        if p.is_file():
            return p.resolve(), etiqueta
    _fail("no se encuentra Sovereign_MLP_math_MVP.py. Buscado en: sovereign_original/ (carpeta del proyecto) "
          "y en la raiz del repo (dos niveles por encima de experimentos/). "
          "Coloque el original en una de esas rutas o indique --orig-path RUTA.")


_pre = argparse.ArgumentParser(add_help=False)
_pre.add_argument("--orig-path", default=None)
_ORIG_EXPLICIT = _pre.parse_known_args(sys.argv[1:])[0].orig_path
ORIG_PATH, ORIG_ORIGEN = _resolve_orig_path(_ORIG_EXPLICIT)
ORIG_DIR = ORIG_PATH.parent


def _outdir_valido(outdir):
    """Output must stay inside PROJECT (reparacion/) and never on or inside the directory of the original."""
    out = outdir.resolve()
    proj, od, orig = PROJECT.resolve(), ORIG_DIR.resolve(), ORIG_PATH.resolve()
    if not out.is_relative_to(proj):
        return False
    if out == od:                                  # on the directory of the original
        return False
    if od.is_relative_to(proj) and out.is_relative_to(od):   # inside sovereign_original/
        return False
    if orig.is_relative_to(out):                   # the output would contain the original itself
        return False
    return True


def _load_original():
    name = "sovereign_original_mvp"
    spec = importlib.util.spec_from_file_location(name, ORIG_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # needed for dataclasses with string annotations
    spec.loader.exec_module(mod)  # does not run main() (guarded by __name__)
    return mod


sov = _load_original()

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PUBLISHED_JSON = ORIG_DIR / "Sovereign_MLP_math_MVP_results.json"

LEARNING_RATE = 0.025
FULL_SEEDS = [31, 47, 59, 71, 83, 97, 109, 127]
PUBLISHED_SEEDS = (31, 47, 59)
LEVELS = [0.50, 0.70, 0.90]
ARMS = ["OFF", "ON100", "ON_full"]
CONTROL = "CTRL_OFF"
OPS = sov.OPS
REF_END = 100          # reference repair-end cycle for the OFF arm (= ON100 duration)
STEPS_IN_100 = 50      # with duration=100 and one element every 2 cycles, at most 50 elements
THRESHOLD_FRAC = 0.90  # recovery threshold
NODMG = "NODMG"          # control (only --control): same fork state, no damage and no repair, same replay
NOCREAR = "OFF_noCREAR"  # control (only --control): same damage as OFF, no repair, CREAR disabled
CONTROL_EXTRA = [NODMG, NOCREAR]
REGISTRA_CREAR = False   # True only with --control: counts CREAR attempts (they go to repair_results.json)


def make_config(quick: bool) -> dict:
    if quick:
        return {"modo": "quick", "seeds": [31, 47], "cycles_per_task": 40,
                "replay_cycles": 40, "post_cycles": 150}
    return {"modo": "completo", "seeds": list(FULL_SEEDS), "cycles_per_task": 150,
            "replay_cycles": 150, "post_cycles": 300}


# ---------------------------------------------------------------- training (replica of run_one_seed)
def phase_batch(data_rng, train_pairs, op_idx):
    ids = data_rng.integers(0, len(train_pairs), size=16)
    bp = train_pairs[ids]
    return sov.encode_x(bp), sov.target_for(bp, op_idx)


def replay_batch(data_rng, train_pairs):
    op_idx = int(data_rng.integers(0, 3))  # same order as the run_one_seed replay
    x, t = phase_batch(data_rng, train_pairs, op_idx)
    return op_idx, x, t


def train_to_fork(seed, cpt, rc):
    """Reproduces exactly the training loop of run_one_seed and returns the branch point."""
    train_pairs, test_pairs, all_pairs = sov.make_data(seed)
    base_init = sov.TinyMLP(seed + 101)
    net = base_init.clone()
    base = sov.OrdinaryControl(base_init)
    sv_ = sov.ThreeSovereigns(net, seed, prune_probability=sov.WEAK_PRUNE_PROB)
    data_rng = np.random.default_rng(seed + 9001)
    cycle = 0
    for op_idx in (0, 1, 2):
        for _ in range(cpt):
            cycle += 1
            x, t = phase_batch(data_rng, train_pairs, op_idx)
            base.train_batch(x, t, op_idx, lr=LEARNING_RATE)
            h_before, _ = net.forward(x)
            net.train_batch(x, t, op_idx, lr=LEARNING_RATE)
            sv_.record_and_tick(cycle, x, h_before, op_idx)
            sv_.end_recovery_if_due(cycle)
    for _ in range(rc):
        cycle += 1
        op_idx, x, t = replay_batch(data_rng, train_pairs)
        base.train_batch(x, t, op_idx, lr=LEARNING_RATE)
        h_before, _ = net.forward(x)
        net.train_batch(x, t, op_idx, lr=LEARNING_RATE)
        sv_.record_and_tick(cycle, x, h_before, op_idx)
        sv_.end_recovery_if_due(cycle)
    fork = {"net": net, "sov": sv_, "base": base}
    rng_state = copy.deepcopy(data_rng.bit_generator.state)
    return fork, rng_state, cycle, (train_pairs, test_pairs, all_pairs)


# ---------------------------------------------------------------- metrics
def per_op_acc(model, pairs):
    _, y = model.forward(sov.encode_x(pairs))
    out = {}
    for k, op in enumerate(OPS):
        pred = sov.decode_prediction(y[:, k], k)
        actual = sov.true_result(pairs, k).astype(float)
        out[op] = float(np.mean(np.rint(pred).astype(int) == actual.astype(int)))
    return out


def fast_acc(model, pairs):
    """Equivalent to sov.metrics(...)['mean_rounded_exact_accuracy'] (checked in main)."""
    return float(np.mean(list(per_op_acc(model, pairs).values())))


def mse_norm(model, pairs):
    """MSE on the normalized training scale (target_for), mean over the 3 heads, 100 pairs."""
    _, y = model.forward(sov.encode_x(pairs))
    return float(np.mean([np.mean((y[:, k] - sov.target_for(pairs, k)) ** 2) for k in range(len(OPS))]))


def repair_event_count(sv_):
    if sv_ is None:
        return 0
    return sum(1 for e in sv_.events if str(e["event"]).startswith("recovery_repair"))


def life_in_inactive(model, sv_):
    if sv_ is None:
        return 0
    inact = ~model.active
    return int((sv_.W1_life[:, inact] > 0).sum() + (sv_.W2_life[inact, :] > 0).sum())


def snapshot(model, sv_, cycle_abs, post, hito, data):
    _, test_pairs, all_pairs = data
    op20 = per_op_acc(model, test_pairs)
    op100 = per_op_acc(model, all_pairs)
    st = model.state_metrics()
    row = {
        "post_ciclo": int(post), "ciclo_absoluto": int(cycle_abs), "hito": hito,
        "acc20": float(np.mean(list(op20.values()))), "acc100": float(np.mean(list(op100.values()))),
    }
    for op in OPS:
        row[f"acc20_{op}"] = op20[op]
        row[f"acc100_{op}"] = op100[op]
    row.update({
        "mse_norm": mse_norm(model, all_pairs),
        "active_hidden": int(st["active_hidden"]),
        "live_W1": int(st["live_W1_paths"]),
        "live_W2": int(st["live_W2_paths"]),
        "recovery_active": bool(sv_.recovery_active) if sv_ is not None else False,
        "repair_events": int(repair_event_count(sv_)),
        "vida_en_inactivas": int(life_in_inactive(model, sv_)),
    })
    return row


def cycles_to_threshold(acc_series, acc_pre, frac=THRESHOLD_FRAC):
    thr = frac * acc_pre
    for p, a in enumerate(acc_series):
        if a >= thr - 1e-12:
            return int(p)
    return None


# ---------------------------------------------------------------- damage
def pick_killed(active_idx, level, seed):
    """Deterministic damage: k = round-half-up(level * n_active) neurons, own RNG seed+55555."""
    rng = np.random.default_rng(seed + 55555)
    k = max(1, int(math.floor(level * len(active_idx) + 0.5)))
    killed = np.sort(rng.choice(active_idx, size=k, replace=False)).astype(int)
    return killed, k


def damage_sovereign(net, sv_, killed):
    for h in killed:
        net.active[h] = False
        net.W1_mask[:, h] = False
        net.W2_mask[h, :] = False
        sv_.neuron_life[h] = 0.0
        sv_.W1_life[:, h] = 0.0
        sv_.W2_life[h, :] = 0.0


def damage_control(model, killed):
    for h in killed:
        model.active[h] = False
        model.W1_mask[:, h] = False
        model.W2_mask[h, :] = False


def zone_lists(killed):
    nodes = [int(h) for h in killed]
    w1 = [(i, int(h)) for h in killed for i in range(sov.INPUT_DIM)]
    w2 = [(int(h), j) for h in killed for j in range(sov.OUTPUT_DIM)]
    return nodes, w1, w2


def start_repair(sv_, cycle, killed, duration):
    """Explicit zone = damaged neurons + all their W1/W2 paths (6 elements per neuron)."""
    nodes, w1, w2 = zone_lists(killed)
    sv_.start_recovery(cycle, affected_hidden=nodes, affected_W1_paths=w1,
                       affected_W2_paths=w2, duration=duration)


def diagnose_default_zone(damaged, killed, fork_cycle):
    """Diagnostic: what start_recovery would do with the default zone (affected_* = None)."""
    st = copy.deepcopy(damaged)
    net, sv_ = st["net"], st["sov"]
    killed_set = set(int(h) for h in killed)
    before_active = net.active.copy()
    sv_.start_recovery(fork_cycle, duration=100)
    queue = list(sv_.recovery_queue)
    q_nodes = [h for kind, h, _ in queue if kind == "neuron"]
    c = fork_cycle
    while sv_.recovery_active and c < fork_cycle + 100 + 2:
        c += 1
        if c % 2 == 0:
            sv_._recovery_step(c)
        sv_.end_recovery_if_due(c)
    activated = [int(h) for h in np.where(net.active & ~before_active)[0]]
    return {
        "longitud_cola_defecto": len(queue),
        "neuronas_en_cola": len(q_nodes),
        "neuronas_no_danadas_en_cola": sorted(int(h) for h in q_nodes if h not in killed_set),
        "neuronas_activadas_por_reparacion": activated,
        "neuronas_no_danadas_activadas_por_reparacion": sorted(int(h) for h in activated if h not in killed_set),
    }


# ---------------------------------------------------------------- arms
def disable_create(sv_):
    """CREAR disabled only on this instance: _create_tick is replaced by a function that does nothing
    (the original and the class are not touched). Each call that CREAR would have served is counted."""
    box = {"llamadas_bloqueadas": 0}

    def _bloqueado(cycle, x_batch, hidden_batch, op_idx):
        box["llamadas_bloqueadas"] += 1

    sv_._create_tick = _bloqueado
    return box


def run_arm(damaged, rng_state, fork_cycle, data, arm, zone_size, killed, post_cycles):
    st = copy.deepcopy(damaged)  # identical copy of the damaged state
    net, sv_, base = st.get("net"), st.get("sov"), st.get("base")
    model = base.model if arm == CONTROL else net
    train_pairs, _, all_pairs = data
    data_rng = np.random.default_rng(0)
    data_rng.bit_generator.state = copy.deepcopy(rng_state)
    cycle = fork_cycle
    info = {"duracion": None, "cola_longitud": None}
    crear_box = disable_create(sv_) if (arm == NOCREAR and sv_ is not None) else None
    crear0 = int(sv_.counters["creation_attempts"]) if sv_ is not None else 0
    if arm in ("ON100", "ON_full"):
        duration = 100 if arm == "ON100" else 2 * zone_size + 2
        start_repair(sv_, cycle, killed, duration)
        info = {"duracion": int(duration), "cola_longitud": int(len(sv_.recovery_queue))}
    rows = [snapshot(model, sv_, cycle, 0, "justo_despues", data)]
    acc_series = [fast_acc(model, all_pairs)]
    prev_rec = bool(sv_ is not None and sv_.recovery_active)
    fin_cycle = None
    for post in range(1, post_cycles + 1):
        cycle += 1
        op_idx, x, t = replay_batch(data_rng, train_pairs)
        if arm == CONTROL:
            base.train_batch(x, t, op_idx, lr=LEARNING_RATE)
        else:
            h_before, _ = net.forward(x)
            net.train_batch(x, t, op_idx, lr=LEARNING_RATE)
            sv_.record_and_tick(cycle, x, h_before, op_idx)
            sv_.end_recovery_if_due(cycle)
        acc_series.append(fast_acc(model, all_pairs))
        now_rec = bool(sv_ is not None and sv_.recovery_active)
        if prev_rec and not now_rec:
            fin_cycle = cycle
            rows.append(snapshot(model, sv_, cycle, post, "fin_reparacion", data))
        prev_rec = now_rec
        if arm == "OFF" and post == REF_END:
            rows.append(snapshot(model, sv_, cycle, post, "fin_reparacion_ref", data))
        if post == post_cycles:
            rows.append(snapshot(model, sv_, cycle, post, "final", data))
        elif post % 10 == 0:
            rows.append(snapshot(model, sv_, cycle, post, "serie", data))
    info["fin_reparacion_ciclo_absoluto"] = fin_cycle
    info["cursor_final"] = int(sv_.recovery_cursor) if (sv_ is not None and info["cola_longitud"]) else 0
    if REGISTRA_CREAR and sv_ is not None:
        info["intentos_crear_replay"] = int(sv_.counters["creation_attempts"]) - crear0
        info["crear_bloqueado_llamadas"] = crear_box["llamadas_bloqueadas"] if crear_box else None
    return rows, acc_series, info


def summarize(seed, pct, arm, pre_row, rows, acc_series, info, zone_size, killed_n):
    d0, fin = rows[0], rows[-1]
    acc_pre = pre_row["acc100"]
    s = {
        "semilla": seed, "nivel_pct": pct, "brazo": arm,
        "neuronas_danadas": killed_n, "zona_tamano": zone_size,
        "duracion": info["duracion"], "cola_longitud": info["cola_longitud"],
        "pasos_reparacion": info["cursor_final"],
        "cola_completa": (info["cursor_final"] >= info["cola_longitud"]) if info["cola_longitud"] else None,
        "cola_incompleta_en_100": (info["cursor_final"] < info["cola_longitud"]) if arm == "ON100" else None,
        "fin_reparacion_ciclo": info["fin_reparacion_ciclo_absoluto"],
        "activas_pre": pre_row["active_hidden"], "W1_pre": pre_row["live_W1"], "W2_pre": pre_row["live_W2"],
        "activas_justo_despues": d0["active_hidden"],
        "acc20_pre": pre_row["acc20"], "acc100_pre": acc_pre, "mse_pre": pre_row["mse_norm"],
        "acc20_post0": d0["acc20"], "acc100_post0": d0["acc100"],
        "caida_pp": (acc_pre - d0["acc100"]) * 100.0,
        "ciclos_hasta_90": cycles_to_threshold(acc_series, acc_pre),
        "acc20_fin": fin["acc20"], "acc100_fin": fin["acc100"],
        "recuperacion_pct": (fin["acc100"] / acc_pre * 100.0) if acc_pre > 0 else None,
        "mse_fin": fin["mse_norm"],
        "activas_fin": fin["active_hidden"], "W1_fin": fin["live_W1"], "W2_fin": fin["live_W2"],
        "eventos_reparacion_fin": fin["repair_events"], "recovery_active_fin": fin["recovery_active"],
        "vida_en_inactivas_fin": fin["vida_en_inactivas"],
    }
    for op in OPS:
        s[f"acc100_fin_{op}"] = fin[f"acc100_{op}"]
        s[f"acc20_fin_{op}"] = fin[f"acc20_{op}"]
    return s


# ---------------------------------------------------------------- statistics
def agg(vals):
    v = [float(x) for x in vals if x is not None]
    if not v:
        return {"media": None, "desv": None, "n": 0}
    return {"media": float(np.mean(v)), "desv": (float(np.std(v, ddof=1)) if len(v) > 1 else 0.0), "n": len(v)}


AGG_METRICS = ["acc100_pre", "acc100_post0", "caida_pp", "acc100_fin", "acc20_fin", "recuperacion_pct",
               "ciclos_hasta_90", "mse_fin", "activas_fin", "W1_fin", "W2_fin", "eventos_reparacion_fin",
               "acc100_fin_sum", "acc100_fin_subtract", "acc100_fin_multiply"]
PAIRED_METRICS = ["acc100_fin", "acc20_fin", "recuperacion_pct", "ciclos_hasta_90", "mse_fin",
                  "activas_fin", "W1_fin", "W2_fin", "caida_pp"]


def aggregate(summaries, pcts, seeds, arms=None, comps=("ON100", "ON_full")):
    arms = list(arms) if arms is not None else ARMS + [CONTROL]
    idx = {(s["semilla"], s["nivel_pct"], s["brazo"]): s for s in summaries}
    resumen_nivel, pareado_semilla, pareado_resumen = [], [], []
    for pct in pcts:
        for arm in arms:
            sub = [s for s in summaries if s["nivel_pct"] == pct and s["brazo"] == arm]
            row = {"nivel_pct": pct, "brazo": arm, "n_semillas": len(sub)}
            for m in AGG_METRICS:
                a = agg([s[m] for s in sub])
                row[f"{m}_media"], row[f"{m}_desv"], row[f"{m}_n"] = a["media"], a["desv"], a["n"]
            resumen_nivel.append(row)
        for comp in comps:
            for m in PAIRED_METRICS:
                diffs = []
                for seed in seeds:
                    s_on, s_off = idx.get((seed, pct, comp)), idx.get((seed, pct, "OFF"))
                    if s_on is None or s_off is None or s_on[m] is None or s_off[m] is None:
                        continue
                    d = float(s_on[m]) - float(s_off[m])
                    sign = "+" if d > 0 else ("-" if d < 0 else "0")
                    diffs.append(d)
                    pareado_semilla.append({"nivel_pct": pct, "comparacion": f"{comp}-OFF", "metrica": m,
                                            "semilla": seed, "valor_brazo": float(s_on[m]),
                                            "valor_OFF": float(s_off[m]), "diferencia": d, "signo": sign})
                a = agg(diffs)
                pareado_resumen.append({
                    "nivel_pct": pct, "comparacion": f"{comp}-OFF", "metrica": m, "n": a["n"],
                    "dif_media": a["media"], "dif_desv": a["desv"],
                    "n_positivas": sum(1 for d in diffs if d > 0), "n_negativas": sum(1 for d in diffs if d < 0),
                    "n_cero": sum(1 for d in diffs if d == 0)})
    return resumen_nivel, pareado_semilla, pareado_resumen


# ---------------------------------------------------------------- output
def write_csv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def plot_outputs(series, summaries, pcts, outdir, arms=None):
    arms = list(arms) if arms is not None else ARMS + [CONTROL]
    colors = {"OFF": "tab:gray", "ON100": "tab:blue", "ON_full": "tab:green", CONTROL: "tab:red",
              NODMG: "tab:orange", NOCREAR: "tab:purple"}
    for pct in pcts:
        rows_p = [r for r in series if r["nivel_pct"] == pct and r["hito"] in ("justo_despues", "serie", "final")]
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
        for arm in arms:
            sub = [r for r in rows_p if r["brazo"] == arm]
            posts = sorted(set(r["post_ciclo"] for r in sub))
            for key, ax in (("acc100", axes[0]), ("mse_norm", axes[1])):
                m, s_ = [], []
                for p in posts:
                    v = [r[key] for r in sub if r["post_ciclo"] == p]
                    m.append(np.mean(v)); s_.append(np.std(v, ddof=1) if len(v) > 1 else 0.0)
                m, s_ = np.array(m), np.array(s_)
                ax.plot(posts, m, label=arm, color=colors[arm])
                ax.fill_between(posts, m - s_, m + s_, alpha=0.15, color=colors[arm])
        pre = [s["acc100_pre"] for s in summaries if s["nivel_pct"] == pct and s["brazo"] == "OFF"]
        axes[0].axhline(np.mean(pre), ls="--", color="k", lw=1, label="previo al dano (media)")
        axes[0].axhline(THRESHOLD_FRAC * np.mean(pre), ls=":", color="k", lw=1, label="90 % del previo")
        axes[0].set_title(f"Precision 100 pares, dano {pct} %")
        axes[0].set_xlabel("ciclos tras el dano"); axes[0].set_ylabel("precision (media +- desv.)")
        axes[1].set_title(f"MSE normalizado (100 pares), dano {pct} %")
        axes[1].set_xlabel("ciclos tras el dano"); axes[1].set_ylabel("MSE")
        for ax in axes:
            ax.grid(alpha=0.3); ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(outdir / f"fig_curvas_ON_vs_OFF_dano{pct}.png", dpi=110, metadata={"Software": None})  # no metadata
        plt.close(fig)

        fig, axes = plt.subplots(1, 3, figsize=(13, 4))
        for arm in arms:
            sub = [r for r in rows_p if r["brazo"] == arm]
            posts = sorted(set(r["post_ciclo"] for r in sub))
            for key, ax in (("active_hidden", axes[0]), ("live_W1", axes[1]), ("live_W2", axes[2])):
                m = [np.mean([r[key] for r in sub if r["post_ciclo"] == p]) for p in posts]
                ax.plot(posts, m, label=arm, color=colors[arm])
        for ax, t in zip(axes, ("neuronas activas", "caminos vivos W1", "caminos vivos W2")):
            ax.set_title(f"{t}, dano {pct} %"); ax.set_xlabel("ciclos tras el dano")
            ax.grid(alpha=0.3); ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(outdir / f"fig_estructura_viva_dano{pct}.png", dpi=110, metadata={"Software": None})
        plt.close(fig)


def main():
    global REGISTRA_CREAR
    ap = argparse.ArgumentParser(description="Massive damage and repair of Sovereign: ON vs OFF vs control.")
    ap.add_argument("--quick", action="store_true", help="smoke test: few seeds and cycles")
    ap.add_argument("--control", action="store_true",
                    help="controls: levels 70 and 90, 8 seeds, 1500 cycles, + NODMG and OFF_noCREAR (output resultados_control)")
    ap.add_argument("--outdir", default=None, help="output folder (default experimentos/resultados, resultados_quick or resultados_control)")
    ap.add_argument("--orig-path", default=None, help="explicit path to Sovereign_MLP_math_MVP.py (otherwise searched in sovereign_original/ and at the repo root)")
    ap.add_argument("--post-cycles", type=int, default=None,
                    help="post-repair cycles (default 300 in full mode, 150 in quick, 1500 in control)")
    ap.add_argument("--niveles", type=int, nargs="+", default=None,
                    help="filter of damage levels in %% (e.g. --niveles 70 90; default all, in control 70 90)")
    args = ap.parse_args()
    if args.quick and args.control:
        ap.error("--quick y --control son excluyentes")
    REGISTRA_CREAR = bool(args.control)
    cfg = make_config(args.quick)
    if args.control:
        cfg.update({"modo": "control", "post_cycles": 1500})
    if args.post_cycles is not None:
        cfg["post_cycles"] = args.post_cycles
    niveles = args.niveles if args.niveles is not None else ([70, 90] if args.control else None)
    if niveles is not None:
        LEVELS[:] = [l for l in LEVELS if int(round(l * 100)) in set(niveles)]
        if not LEVELS:
            ap.error("--niveles no coincide con ningun nivel (50, 70, 90)")
    if args.outdir:
        outdir = Path(args.outdir).resolve()
    else:
        outdir = (HERE / ("resultados_control" if args.control else "resultados_quick" if args.quick else "resultados")).resolve()
    # Output validation: inside the reparacion/ folder and never on or inside the directory of the original
    if not _outdir_valido(outdir):
        ap.error("--outdir must be inside the project's reparacion/ folder and never on or inside the original's directory")
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    print(f"[{cfg['modo']}] semillas={cfg['seeds']} ciclos_tarea={cfg['cycles_per_task']} "
          f"replay={cfg['replay_cycles']} post={cfg['post_cycles']} niveles={LEVELS} original={ORIG_ORIGEN} salida={outdir.name}", flush=True)

    series, acc_rows, summaries, validaciones, diagnosticos, zonas = [], [], [], [], [], []
    crear_log = []
    pcts = [int(round(l * 100)) for l in LEVELS]
    arms_all = ARMS + (CONTROL_EXTRA if args.control else []) + [CONTROL]

    for seed in cfg["seeds"]:
        fork, rng_state, fork_cycle, data = train_to_fork(seed, cfg["cycles_per_task"], cfg["replay_cycles"])
        _, test_pairs, all_pairs = data
        fast_ok = abs(fast_acc(fork["net"], all_pairs)
                      - sov.metrics(fork["net"], all_pairs, "chk")["mean_rounded_exact_accuracy"]) < 1e-12
        pre_sov = snapshot(fork["net"], fork["sov"], fork_cycle, 0, "antes_dano", data)
        pre_ctrl = snapshot(fork["base"].model, None, fork_cycle, 0, "antes_dano", data)
        pre_fork_struct = {"create_stage": int(fork["sov"].create_stage),
                           "create_target": None if fork["sov"].create_target is None else int(fork["sov"].create_target)}
        if cfg["cycles_per_task"] == 150 and cfg["replay_cycles"] == 150 and seed in PUBLISHED_SEEDS and PUBLISHED_JSON.exists():
            pub = json.loads(PUBLISHED_JSON.read_text(encoding="utf-8"))
            r = next(x for x in pub["results"] if x["seed"] == seed)
            pub20 = r["phase_evaluations"][-1]["sovereign"]["mean_rounded_exact_accuracy"]
            pub100 = r["final_full_grid"]["sovereign"]["mean_rounded_exact_accuracy"]
            validaciones.append({"semilla": seed, "publicado_acc20": pub20, "replica_acc20": pre_sov["acc20"],
                                 "publicado_acc100": pub100, "replica_acc100": pre_sov["acc100"],
                                 "coincide": bool(abs(pub20 - pre_sov["acc20"]) < 1e-12 and abs(pub100 - pre_sov["acc100"]) < 1e-12)})
        print(f"  semilla {seed}: fork en ciclo {fork_cycle}, acc100={pre_sov['acc100']:.4f}, "
              f"activas={pre_sov['active_hidden']}, fast_acc_ok={fast_ok}", flush=True)

        for pct, level in zip(pcts, LEVELS):
            damaged = copy.deepcopy(fork)
            active_idx = np.where(damaged["net"].active)[0]
            killed, k = pick_killed(active_idx, level, seed)
            damage_sovereign(damaged["net"], damaged["sov"], killed)
            zone_size = 6 * k  # k neurons + 2k W1 + 3k W2
            diagnosticos.append({"semilla": seed, "nivel_pct": pct,
                                 "neuronas_danadas": [int(h) for h in killed],
                                 "neurona_0_danada": bool(0 in set(int(h) for h in killed)),
                                 **diagnose_default_zone(damaged, killed, fork_cycle)})
            zonas.append({"semilla": seed, "nivel_pct": pct, "activas_antes": int(len(active_idx)),
                          "neuronas_danadas": k, "zona_tamano": zone_size,
                          "longitud_cola_ON_full": zone_size, "ON_full_duracion": 2 * zone_size + 2,
                          "cola_incompleta_con_100_ciclos": bool(zone_size > STEPS_IN_100)})
            # control damaged the same way (its own set of active neurons, same damage RNG)
            ctrl_damaged = {"base": copy.deepcopy(fork["base"])}
            c_idx = np.where(ctrl_damaged["base"].model.active)[0]
            c_killed, _ = pick_killed(c_idx, level, seed)
            damage_control(ctrl_damaged["base"].model, c_killed)

            brazos = [(arm, damaged, killed, zone_size, k) for arm in ARMS]
            if args.control:
                # NODMG: fork without damage, same replay (independent of level; repeated per level as a check)
                brazos.append((NODMG, fork, np.array([], dtype=int), 0, 0))
                # OFF_noCREAR: same damage as OFF, no repair and CREAR disabled
                brazos.append((NOCREAR, damaged, killed, zone_size, k))
            for arm, st_, kill_, zs, kn in brazos:
                rows, acc_s, info = run_arm(st_, rng_state, fork_cycle, data, arm, zs, kill_,
                                            cfg["post_cycles"])
                for r in rows:
                    series.append({"semilla": seed, "nivel_pct": pct, "brazo": arm, **r})
                for p, a in enumerate(acc_s):
                    acc_rows.append({"semilla": seed, "nivel_pct": pct, "brazo": arm, "post_ciclo": p, "acc100": a})
                summaries.append(summarize(seed, pct, arm, pre_sov, rows, acc_s, info, zs, kn))
                if REGISTRA_CREAR:
                    crear_log.append({"semilla": seed, "nivel_pct": pct, "brazo": arm,
                                      "intentos_crear_replay": info.get("intentos_crear_replay"),
                                      "crear_bloqueado_llamadas": info.get("crear_bloqueado_llamadas")})
                print(f"    dano {pct}% {arm}: acc100 pre={pre_sov['acc100']:.3f} post0={rows[0]['acc100']:.3f} "
                      f"fin={rows[-1]['acc100']:.3f} cola={info['cola_longitud']} pasos={info['cursor_final']}", flush=True)
            rows, acc_s, info = run_arm(ctrl_damaged, rng_state, fork_cycle, data, CONTROL, None, c_killed,
                                        cfg["post_cycles"])
            for r in rows:
                series.append({"semilla": seed, "nivel_pct": pct, "brazo": CONTROL, **r})
            for p, a in enumerate(acc_s):
                acc_rows.append({"semilla": seed, "nivel_pct": pct, "brazo": CONTROL, "post_ciclo": p, "acc100": a})
            summaries.append(summarize(seed, pct, CONTROL, pre_ctrl, rows, acc_s, info, None, len(c_killed)))
            print(f"    dano {pct}% {CONTROL}: acc100 pre={pre_ctrl['acc100']:.3f} fin={rows[-1]['acc100']:.3f}", flush=True)

    comps = ["ON100", "ON_full"] + ([NOCREAR, NODMG] if args.control else [])
    resumen_nivel, pareado_semilla, pareado_resumen = aggregate(summaries, pcts, cfg["seeds"], arms_all, comps)

    write_csv(outdir / "series_ciclo.csv", series)
    write_csv(outdir / "acc100_por_ciclo.csv", acc_rows)
    write_csv(outdir / "resumen_semilla_nivel.csv", summaries)
    write_csv(outdir / "resumen_nivel.csv", resumen_nivel)
    write_csv(outdir / "pareado_ON_menos_OFF_por_semilla.csv", pareado_semilla)
    write_csv(outdir / "pareado_ON_menos_OFF_resumen.csv", pareado_resumen)
    plot_outputs(series, summaries, pcts, outdir, arms_all)

    result = {
        "titulo": "Reparacion de Sovereign tras dano masivo: ON (start_recovery) vs OFF vs control",
        "config": {**cfg, "niveles": LEVELS, "brazos": arms_all, "umbral_recuperacion": THRESHOLD_FRAC,
                   "learning_rate": LEARNING_RATE, "prune_probability": sov.WEAK_PRUNE_PROB,
                   "dano": "k = floor(nivel*n_activas+0.5) neuronas activas, RNG seed+55555; zona = neuronas + todos sus caminos W1/W2",
                   "mse": "media de las 3 cabezas del error cuadratico sobre 100 pares, escala normalizada target_for",
                   "ciclos_hasta_90": "primer ciclo (calculado cada ciclo) con acc100 >= 0.9 * acc100 previo al dano",
                   "fin_reparacion_ref_OFF": f"ciclo {REF_END} tras el dano (= duracion de ON100), solo referencia"},
        "tiempo_s": round(time.time() - t0, 1),
        "validacion_publicada": validaciones,
        "zonas": zonas,
        "diagnostico_zona_por_defecto": diagnosticos,
        "resumen_semilla_nivel": summaries,
        "resumen_nivel": resumen_nivel,
        "pareado_resumen": pareado_resumen,
        "pareado_por_semilla": pareado_semilla,
    }
    if args.control:
        result["control_crear"] = crear_log  # CREAR attempts per arm (not written to the CSVs so the columns stay unchanged)
    (outdir / "repair_results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"listo en {result['tiempo_s']} s -> {outdir}", flush=True)


if __name__ == "__main__":
    main()
