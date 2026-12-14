# README · Repair experiment for Sovereign after massive damage (programming agent 1)

Task: TK-BAC9FB6BBB1B · Script: `experimentos/reparacion_experimento.py` (imports the local copy `experimentos/Sovereign_MLP_math_MVP.py`; `sovereign_original/` has not been modified, `git status` clean).

Runs (all with `py -3.13 -X utf8`):

| Mode | Command | Output | Duration |
|---|---|---|---|
| Smoke | `... reparacion_experimento.py --quick` | `experimentos/resultados_quick/` | ~36 s |
| Full | `... reparacion_experimento.py` | `experimentos/resultados/` (log: `resultados_log_completo.txt`) | 148 s |

Output files: `series_ciclo.csv` (metrics every 10 cycles and at milestones), `acc100_por_ciclo.csv` (100-pair accuracy at each cycle), `resumen_semilla_nivel.csv`, `resumen_nivel.csv` (mean ± SD across seeds), `pareado_ON_menos_OFF_por_semilla.csv` (signed difference per seed), `pareado_ON_menos_OFF_resumen.csv`, `repair_results.json`, and the figures `fig_curvas_ON_vs_OFF_dano{50,70,90}.png` and `fig_estructura_viva_dano{50,70,90}.png`.

## Design (summary)

- 8 seeds (31…127). Training identical to `run_one_seed` (150 + 150 cycles). Bifurcation point at cycle 600 (deepcopy of the network, sovereign, control and RNG state).
- Validation: the replica of the bifurcation point matches **exactly** the published JSON for seeds 31, 47 and 59 (accuracy with 20 and 100 pairs).
- Damage: `k = floor(nivel · n_activas + 0.5)` active neurons chosen with RNG `seed+55555`; their neurons are killed and **all** their W1 and W2 paths (life 0, mask False, active False). Levels 50/70/90 %. Same damaged state (identical copy) for all arms.
- Arms over 300 replay cycles with the same batches and RNG: `OFF` (no repair), `ON100` (`start_recovery(duration=100)`), `ON_full` (`duration = 2·tamaño_cola + 2`), `CTRL_OFF` (OrdinaryControl damaged in the same way, no repair).
- Repair zone passed **explicitly** (damaged neurons + incident paths = 6 elements per neuron). Reason: the default zone of `start_recovery` (see finding 1).
- Cycles to 90 %: first cycle, computed at every cycle, at which the 100-pair accuracy reaches 0.9 × the pre-damage accuracy.
- MSE: mean of the three heads over the 100 pairs, on the normalized training scale.

## Results (full, 8 seeds, mean ± SD across seeds)

Pre-damage accuracy (100 pairs): 0.454 mean at the three levels (fork at 600 cycles; 12 active neurons in all 8 seeds).

| Damage | Arm | Drop after damage (pp) | Final accuracy (100 pairs) | Final recovery (% of previous) | Final active neurons | Live W1 / W2 paths |
|---|---|---|---|---|---|---|
| 50 % | OFF | 31.0 | 0.372 ± 0.095 | 82.2 % | 8.0 | 16.0 / 22.1 |
| 50 % | ON100 | 31.0 | 0.426 ± 0.075 | 94.8 % | 12.0 | 24.0 / 30.0 |
| 50 % | ON_full | 31.0 | 0.426 ± 0.075 | 94.8 % | 12.0 | 24.0 / 30.0 |
| 50 % | CTRL_OFF | 30.0 | 0.410 ± 0.089 | 89.9 % | 4.0 | 8.0 / 12.0 |
| 70 % | OFF | 35.0 | 0.330 ± 0.070 | 74.5 % | 6.0 | 12.0 / 17.4 |
| 70 % | ON100 | 35.0 | 0.390 ± 0.126 | 88.9 % | 12.0 | 24.0 / 29.1 |
| 70 % | ON_full | 35.0 | 0.390 ± 0.126 | 88.9 % | 12.0 | 24.0 / 29.1 |
| 70 % | CTRL_OFF | 37.3 | 0.169 ± 0.059 | 36.8 % | 2.0 | 4.0 / 6.0 |
| 90 % | OFF | 37.5 | 0.110 ± 0.045 | 25.1 % | 3.0 | 5.6 / 7.8 |
| 90 % | ON100 | 37.5 | 0.162 ± 0.062 | 36.5 % | 12.0 | 24.0 / 16.8 |
| 90 % | ON_full | 37.5 | 0.220 ± 0.084 | 49.0 % | 12.0 | 24.0 / 29.4 |
| 90 % | CTRL_OFF | 38.4 | 0.101 ± 0.028 | 22.8 % | 1.0 | 2.0 / 3.0 |

Paired differences per seed (ON − OFF; sign = number of seeds with a positive / negative difference):

| Damage | Metric | ON100 − OFF | ON_full − OFF |
|---|---|---|---|
| 50 % | final accuracy 100 pairs | +0.054 (8 +, 0 −) | +0.054 (8 +, 0 −) |
| 50 % | final recovery (pp) | +12.6 (8 +, 0 −) | +12.6 (8 +, 0 −) |
| 70 % | final accuracy 100 pairs | +0.060 (6 +, 2 −) | +0.060 (6 +, 2 −) |
| 70 % | final recovery (pp) | +14.4 (6 +, 2 −) | +14.4 (6 +, 2 −) |
| 90 % | final accuracy 100 pairs | +0.052 (6 +, 2 −) | +0.110 (6 +, 2 −) |
| 90 % | final recovery (pp) | +11.4 (6 +, 2 −) | +23.9 (6 +, 2 −) |
| 90 % | final MSE | −0.056 (0 +, 8 −) | −0.079 (0 +, 8 −) |
| 90 % | final active neurons | +9.0 (8 +, 0 −) | +9.0 (8 +, 0 −) |

Cycles to 90 % of the previous level: no arm reaches 90 % at 90 % damage (n = 0 in all). At 50 % and 70 % the ON arms reach it (5 of 8 seeds at 50 % and at 70 %) and so does OFF (3 and 4 seeds). Since OFF also reaches it, this metric cannot be used to attribute the recovery to the repair.

Repair queue: at 50 % and 70 % the complete queue (36 and 48 elements, fewer than 50) ends within 100 cycles. At 90 % the queue has 66 elements: `ON100` is **incomplete in 8 of 8 seeds** (50 steps of 66); `ON_full` completes it (66/66, around cycle 732).

## Reading

1. With the ON arms, the network recovers its structure (neurons and paths) almost completely. With OFF it does not: at 90 % only 3 active neurons remain after 300 cycles (at 1500 cycles, 10.6 ± 0.7; see `notas/02b_horizonte_largo.md`).
2. Accuracy improves relative to OFF at all levels and in most seeds, and the MSE drops at 90 %. However, no arm recovers 90 % of the previous level at 90 % damage. With 8 seeds and no formal statistical test, the difference should be taken as indicative.
3. ON_full recovers somewhat more than ON100 at 90 % (0.220 versus 0.162), because the incomplete queue of ON100 leaves 16 elements unrepaired.
4. The damaged control without repair (CTRL_OFF) is below OFF at 70 % and 90 %, and above OFF at 50 % (its previous accuracy is somewhat higher).

## Findings and possible errors (not corrected; the mechanism has not been touched)

1. **Default zone of `start_recovery`.** With `affected_* = None`, the queue includes all the inactive neurons, including the reserve neurons that were never created, and all the dead paths across the full capacity. In the smoke test (9 active neurons at the bifurcation point) the repair reactivated reserve neurons 9, 10 and 11 without any damage. In the full experiment this does not happen (0 of 24 cases): in all 8 seeds the network reaches the bifurcation point with 12 of 12 neurons active, so there is no reserve. Effect: under other training conditions, the default zone would activate neurons that were not damaged. That is why the explicit zone was passed. Also, in seed 59 at 90 % the default queue has 67 elements versus 66 for the damaged zone: it includes a dead path outside the damage.
2. **CREATE (CREAR in code) is suspended during repair** (`_create_tick` only runs with `elif`, line 314). The ON arms do not create neurons while they are being repaired.
3. **OFF is not "without regeneration".** CREATE keeps its cycle and can re-create the damaged neurons, because they remain inactive and in reserve. Even so, OFF regenerates little at 300 cycles: 8.0 / 6.0 / 3.0 final active neurons at 50 / 70 / 90 %. At 1500 cycles OFF reaches 12.0 at 70 % and 10.6 ± 0.7 at 90 %.
4. **Neuron 0 is not protected from the damage.** The code only protects it from pruning (`h >= 1`, line 300). The damage killed it in 17 of 24 cases. No protection was added because the assignment leaves it to the discretion of the code.
5. **Residual life in inactive neurons.** `_recovery_step` adds life to paths whose target is still inactive (lines 482-483, without checking `active`). In the sample, every 10 cycles there is at most 1 case (only in OFF) and 0 in the ON arms. It has low impact but has not been fully verified.
6. **Capacity saturation.** All 8 seeds reach the bifurcation point with 12 of 12 neurons active. The damage levels kill 6, 8 or 11 neurons. The results are those of a network at maximum capacity.

## Limitations

- 8 seeds, 300 replay cycles. Accuracy over 100 pairs (includes training pairs) and over 20 evaluation pairs.
- The full run has not been repeated to check bit-for-bit determinism. The replica of the bifurcation point does match the published JSON.
- The smoke test uses 40/40 cycles and 2 seeds; its figures are not comparable with those of the full run.
