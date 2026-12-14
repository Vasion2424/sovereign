# 02 · Sovereign repair experiment after massive damage

Date: 2026-12-13 · Workflow task: TK-E26ED27C703A
All figures in this document were taken from the CSV and JSON files in `experimentos/resultados/` (and recalculated from `resumen_semilla_nivel.csv`). Nothing was copied from `LEEME.md` without checking it.

## 1. Hypotheses

- **H0:** after massive damage to active neurons, repair (`start_recovery`) does not improve accuracy compared with leaving the network unrepaired (arm OFF).
- **H1:** repair recovers structure (neurons and paths) and accuracy compared with OFF.
- **H2 (recovery success criterion):** at least one repair arm reaches 90% of the accuracy before the damage.

## 2. Exact design

| Element | Value |
|---|---|
| Script | `experimentos/reparacion_experimento.py` (unmodified) |
| Network | `ThreeSovereigns` over `TinyMLP`, loaded with importlib from the original `sovereign_original/Sovereign_MLP_math_MVP.py` (sha256 `00a6ae52c82de6a5728ab794f1f3eba98da269681065f075979a8fc4a75f9515`). If `sovereign_original/` does not exist, the script locates it in the root of the published repo, where the original will be |
| Seeds | 31, 47, 59, 71, 83, 97, 109, 127 (8) |
| Training | replica of `run_one_seed`: 3 tasks × 150 cycles + 150 replay cycles = fork at cycle **600** |
| State before damage | 12 of 12 active neurons in all 8 seeds |
| Learning rate | 0.025 |
| Damage | k = floor(level · n_active + 0.5) active neurons chosen with RNG `seed+55555`; their neurons and **all** their W1 and W2 paths are killed (lifetime 0, mask False) |
| Levels | 50% (k = 6), 70% (k = 8), 90% (k = 11) |
| Repair zone | explicit: damaged neurons + all their W1/W2 paths = 6 elements per neuron → queue of 36, 48 and 66 elements |
| Arms | **OFF**: no `start_recovery`. **ON100**: `start_recovery(duration=100)`. **ON_full**: `duration = 2·queue_size + 2` (74, 98 and 134 cycles). **CTRL_OFF**: `OrdinaryControl` damaged by the same fraction, no repair |
| Post-damage replay | 300 cycles, same batches and same RNG state in all arms |
| Metrics | accuracy on 100 pairs (`acc100`, includes training pairs) and on 20 evaluation pairs (`acc20`), normalized MSE (mean over the 3 heads), live neurons and paths, every 10 cycles and at milestones |
| Recovery | `acc100_fin / acc100_previo` × 100 |
| Cycles to 90% | first cycle with `acc100 ≥ 0.9 × acc100_previo` |

Replica validation: the fork point matches the published JSON **exactly** for seeds 31, 47 and 59 (`validacion_publicada`, `coincide = True` for all three).

Accuracy before damage: 0.4537 mean (SD 0.0692) across seeds; it is the same at the three levels, because the damage starts from the same fork point. For CTRL_OFF, the pre-damage accuracy is 0.4633 (different network, see section 6).

## 3. Commands

```
py -3.13 -X utf8 experimentos\reparacion_experimento.py                       # resultados/  (148.0 s)
py -3.13 -X utf8 experimentos\reparacion_experimento.py --outdir experimentos\det_run1   # 183.7 s
py -3.13 -X utf8 experimentos\reparacion_experimento.py --outdir experimentos\det_run2   # 208.2 s
```

The two determinism runs were done in series. Determinism details are in `experimentos/LOG_determinismo.txt`.

## 4. Results by seed and level

Paired difference = arm − OFF in final accuracy (`acc100_fin`), signed. Pre-damage accuracy = the seed's `acc100_pre`.

### Damage 50%

| Seed | acc100 pre | OFF final | ON100 final | ON100−OFF | ON_full final | ON_full−OFF | Drop after damage (pp) |
|---|---|---|---|---|---|---|---|
| 31 | 0.4267 | 0.2767 | 0.3533 | +0.0767 | 0.3533 | +0.0767 | 34.67 |
| 47 | 0.3767 | 0.2933 | 0.3433 | +0.0500 | 0.3433 | +0.0500 | 28.00 |
| 59 | 0.3800 | 0.2933 | 0.4100 | +0.1167 | 0.4100 | +0.1167 | 29.00 |
| 71 | 0.4767 | 0.5733 | 0.5800 | +0.0067 | 0.5800 | +0.0067 | 21.67 |
| 83 | 0.5867 | 0.3867 | 0.4333 | +0.0467 | 0.4333 | +0.0467 | 47.00 |
| 97 | 0.4900 | 0.3733 | 0.4733 | +0.1000 | 0.4733 | +0.1000 | 41.00 |
| 109 | 0.4167 | 0.3900 | 0.4233 | +0.0333 | 0.4233 | +0.0333 | 23.67 |
| 127 | 0.4767 | 0.3900 | 0.3933 | +0.0033 | 0.3933 | +0.0033 | 22.67 |

### Damage 70%

| Seed | acc100 pre | OFF final | ON100 final | ON100−OFF | ON_full final | ON_full−OFF | Drop after damage (pp) |
|---|---|---|---|---|---|---|---|
| 31 | 0.4267 | 0.2267 | 0.2000 | −0.0267 | 0.2000 | −0.0267 | 33.33 |
| 47 | 0.3767 | 0.3333 | 0.4133 | +0.0800 | 0.4133 | +0.0800 | 31.00 |
| 59 | 0.3800 | 0.3200 | 0.4233 | +0.1033 | 0.4233 | +0.1033 | 18.00 |
| 71 | 0.4767 | 0.4367 | 0.4867 | +0.0500 | 0.4867 | +0.0500 | 35.33 |
| 83 | 0.5867 | 0.2500 | 0.2000 | −0.0500 | 0.2000 | −0.0500 | 51.00 |
| 97 | 0.4900 | 0.3267 | 0.4200 | +0.0933 | 0.4200 | +0.0933 | 40.33 |
| 109 | 0.4167 | 0.4033 | 0.5533 | +0.1500 | 0.5533 | +0.1500 | 34.67 |
| 127 | 0.4767 | 0.3467 | 0.4233 | +0.0767 | 0.4233 | +0.0767 | 36.33 |

### Damage 90%

| Seed | acc100 pre | OFF final | ON100 final | ON100−OFF | ON_full final | ON_full−OFF | Drop after damage (pp) |
|---|---|---|---|---|---|---|---|
| 31 | 0.4267 | 0.0933 | 0.1433 | +0.0500 | 0.1733 | +0.0800 | 36.00 |
| 47 | 0.3767 | 0.0800 | 0.2167 | +0.1367 | 0.3367 | +0.2567 | 30.67 |
| 59 | 0.3800 | 0.1400 | 0.1133 | −0.0267 | 0.1333 | −0.0067 | 26.00 |
| 71 | 0.4767 | 0.0733 | 0.1667 | +0.0933 | 0.2500 | +0.1767 | 41.00 |
| 83 | 0.5867 | 0.1167 | 0.1233 | +0.0067 | 0.2700 | +0.1533 | 51.33 |
| 97 | 0.4900 | 0.0867 | 0.2833 | +0.1967 | 0.3133 | +0.2267 | 42.00 |
| 109 | 0.4167 | 0.2067 | 0.1600 | −0.0467 | 0.1733 | −0.0333 | 34.33 |
| 127 | 0.4767 | 0.0867 | 0.0900 | +0.0033 | 0.1100 | +0.0233 | 39.00 |

### Summary of signs and paired differences (n = 8 per level)

| Damage | Comparison | Metric | Mean ± SD of the difference | Sign (+ / − / 0) |
|---|---|---|---|---|
| 50% | ON100 − OFF | final accuracy (100 pairs) | +0.0542 ± 0.0412 | 8 / 0 / 0 |
| 50% | ON100 − OFF | recovery (pp) | +12.55 ± 10.20 | 8 / 0 / 0 |
| 50% | ON100 − OFF | final MSE | −0.0027 ± 0.0021 | 1 / 7 / 0 |
| 70% | ON100 − OFF | final accuracy (100 pairs) | +0.0596 ± 0.0671 | 6 / 2 / 0 |
| 70% | ON100 − OFF | recovery (pp) | +14.41 ± 15.44 | 6 / 2 / 0 |
| 70% | ON100 − OFF | final MSE | −0.0042 ± 0.0045 | 1 / 7 / 0 |
| 90% | ON100 − OFF | final accuracy (100 pairs) | +0.0517 ± 0.0846 | 6 / 2 / 0 |
| 90% | ON100 − OFF | recovery (pp) | +11.42 ± 19.20 | 6 / 2 / 0 |
| 90% | ON100 − OFF | final MSE | −0.0563 ± 0.0363 | 0 / 8 / 0 |
| 90% | ON_full − OFF | final accuracy (100 pairs) | +0.1096 ± 0.1096 | 6 / 2 / 0 |
| 90% | ON_full − OFF | recovery (pp) | +23.94 ± 25.91 | 6 / 2 / 0 |
| 90% | ON_full − OFF | final MSE | −0.0794 ± 0.0359 | 0 / 8 / 0 |

The `ON_full` values at 50% and 70% equal those of `ON100` because the full queue (36 and 48 elements) finishes within 100 cycles.

p-value (exact two-sided sign test, computed here and not included in the script): 8/8 → p ≈ 0.008; 6/8 → p ≈ 0.29; 0/8 → p ≈ 0.008. With 8 seeds, only 8/8 or 0/8 differences approach conventional significance. The 6/2 ones do not reach it.

## 5. Mean ± SD by level and arm (n = 8 seeds)

| Damage | Arm | Drop after damage (pp) | Final accuracy (100 pairs) | Final accuracy (20 pairs) | Recovery (% of pre) | Final MSE | Final active neurons | Live paths W1 / W2 | Cycles to 90% (n) |
|---|---|---|---|---|---|---|---|---|---|
| 50% | OFF | 31.0 ± 9.2 | 0.372 ± 0.095 | 0.354 ± 0.099 | 82.2 ± 17.8 | 0.0164 ± 0.0057 | 8 | 16 / 22.1 ± 1.5 | 159.7 ± 118.0 (3) |
| 50% | ON100 | 31.0 ± 9.2 | 0.426 ± 0.075 | 0.433 ± 0.080 | 94.8 ± 15.5 | 0.0137 ± 0.0046 | 12 | 24 / 30.0 ± 4.1 | 152.4 ± 84.2 (5) |
| 50% | ON_full | 31.0 ± 9.2 | 0.426 ± 0.075 | 0.433 ± 0.080 | 94.8 ± 15.5 | 0.0137 ± 0.0046 | 12 | 24 / 30.0 ± 4.1 | 152.4 ± 84.2 (5) |
| 50% | CTRL_OFF | 30.0 ± 10.9 | 0.410 ± 0.089 | 0.425 ± 0.101 | 89.9 ± 20.3 | 0.0153 ± 0.0065 | 4 | 8 / 12 | 148.2 ± 93.6 (5) |
| 70% | OFF | 35.0 ± 9.2 | 0.330 ± 0.070 | 0.319 ± 0.081 | 74.5 ± 19.3 | 0.0220 ± 0.0073 | 6 | 12 / 17.4 ± 0.7 | 205.8 ± 115.6 (4) |
| 70% | ON100 | 35.0 ± 9.2 | 0.390 ± 0.126 | 0.383 ± 0.139 | 88.9 ± 33.4 | 0.0178 ± 0.0069 | 12 | 24 / 29.1 ± 3.6 | 169.2 ± 79.6 (5) |
| 70% | ON_full | 35.0 ± 9.2 | 0.390 ± 0.126 | 0.383 ± 0.139 | 88.9 ± 33.4 | 0.0178 ± 0.0069 | 12 | 24 / 29.1 ± 3.6 | 169.2 ± 79.6 (5) |
| 70% | CTRL_OFF | 37.3 ± 10.1 | 0.169 ± 0.059 | 0.167 ± 0.061 | 36.8 ± 13.7 | 0.0681 ± 0.0472 | 2 | 4 / 6 | NA (0) |
| 90% | OFF | 37.5 ± 7.7 | 0.110 ± 0.045 | 0.121 ± 0.055 | 25.1 ± 11.9 | 0.1313 ± 0.0330 | 3 | 5.6 ± 0.5 / 7.8 ± 1.8 | NA (0) |
| 90% | ON100 | 37.5 ± 7.7 | 0.162 ± 0.062 | 0.173 ± 0.084 | 36.5 ± 14.7 | 0.0749 ± 0.0250 | 12 | 24 / 16.8 ± 2.1 | NA (0) |
| 90% | ON_full | 37.5 ± 7.7 | 0.220 ± 0.084 | 0.235 ± 0.111 | 49.0 ± 20.2 | 0.0518 ± 0.0230 | 12 | 24 / 29.4 ± 2.1 | NA (0) |
| 90% | CTRL_OFF | 38.4 ± 8.5 | 0.101 ± 0.028 | 0.108 ± 0.050 | 22.8 ± 9.5 | 0.1338 ± 0.0234 | 1 | 2 / 3 | NA (0) |

Reading notes for the table:
- "Drop" and "recovery" for CTRL_OFF use its own pre-damage accuracy (0.4633), not Sovereign's.
- Cycles to 90%: at 50% and 70%, 5 of 8 seeds reach it with ON and 3 (50%) or 4 (70%) with OFF. Since OFF also reaches it, this metric does not separate repair from retraining. At 90% no arm reaches it.
- Repair queue in ON100: 36, 48 and 50 of 66 steps (incomplete in 8 of 8 seeds at 90%). ON_full completes the queues (66/66 at 90%).

## 6. Determinism

Three full runs: the reference run (`resultados/`) and two new ones (`det_run1`, `det_run2`), run in series.

- **The 6 CSV files are byte-identical** across the three runs (`acc100_por_ciclo.csv`, `pareado_ON_menos_OFF_por_semilla.csv`, `pareado_ON_menos_OFF_resumen.csv`, `resumen_nivel.csv`, `resumen_semilla_nivel.csv`, `series_ciclo.csv`).
- **`repair_results.json` has a different hash** in all three. A field-by-field comparison shows the only field that differs is `tiempo_s` (148.0 / 183.7 / 208.2 s). It is the wall-clock time the script writes into the JSON; it is not a result.
- Conclusion: the mechanism and the script are deterministic in all analytical results.
- The PNG files were not compared by hash.
- Details and hashes in `experimentos/LOG_determinismo.txt`.

## 7. Bug findings and limitations of the mechanism

The mechanism was not modified. The findings are those listed in `LEEME.md` (it lists six; the sixth, saturation, is not a bug). Each was checked against the data or the code.

1. **Default zone of `start_recovery` (`affected_* = None`).** Verified: in the smoke test (`resultados_quick/`) the default repair reactivates neurons 9, 10 and 11 without damage in 6 of 6 cases. In the full experiment it reactivates no undamaged neuron (0 of 24 cases), but the default queue contains undamaged elements in 4 of 24 cases. Example: seed 59 at 90% has a default queue of 67 elements versus 66 in the damaged zone. For this reason the explicit zone was used.
2. **CREATE (CREAR in code) is suspended during repair.** Verified in `experimentos/Sovereign_MLP_math_MVP.py` (lines 312-315): `if cycle % 2 == 0: self._recovery_step(cycle)` and `elif cycle % CREATE_INTERVAL == 0: self._create_tick(...)`. While repair is active, CREATE does not run.
3. **OFF is not equivalent to "no regeneration".** CREATE stays active in OFF. Consistent with the data: at 300 cycles, OFF ends with 8 / 6 / 3 active neurons at 50 / 70 / 90%, which implies some regeneration. At 1500 cycles (02b), OFF ends with 12 neurons at 70% and 10.6 ± 0.7 at 90%. This has not been tested mechanically.
4. **Neuron 0 is not protected from damage.** It is only protected from pruning (`h >= 1`, line 300). Verified: the damage killed it in 17 of 24 cases. The assignment did not ask to protect it, so it was left untouched.
5. **Residual lifetime in inactive neurons.** Verified in `series_ciclo.csv`: 48 rows with lifetime > 0 in inactive neurons, all in arm OFF, each with value 1 (sampled every 10 cycles). No ON arm has it. Low impact, but the check is not exhaustive.
6. **Capacity saturation.** All 8 seeds reach the fork point with 12 of 12 active neurons. The levels kill 6, 8 or 11. The results correspond to a network at maximum capacity: there are no spare neurons to replace the damaged ones.

Experiment limitations:
- 8 seeds and 300 replay cycles. The sign tests are indicative only.
- The 100-pair accuracy includes training pairs; the 20-pair accuracy is for evaluation. Both give the same direction of results, but with less signal in the 20-pair measure.
- CTRL_OFF is an `OrdinaryControl`, not the same Sovereign network: its pre-damage accuracy (0.4633) and its active neuron count (8 → 4 at 50%) differ. It serves as context, not as a direct contrast with OFF.
- The smoke test uses 40 + 40 cycles and 2 seeds; its figures are not comparable with the full experiment.

## 8. Conclusions

1. **Repair restores the structure.** With ON, the network returns to 12 active neurons and 24 live W1 paths at all three levels. With OFF, at 90% only 3 active neurons remain at 300 cycles; at 1500 cycles 10.6 ± 0.7 remain (see `notas/02b_horizonte_largo.md`).
2. **Repair improves mean accuracy at all levels, but only at 50% is there statistical support.** The difference ON − OFF is positive on average across the 8 seeds at 50% (+0.054), 70% (+0.060) and 90% (+0.052 with ON100; +0.110 with ON_full). At 50% it is consistent in 8 of 8 seeds (sign test p ≈ 0.008). At 70% it is 6 of 8 seeds (p ≈ 0.29). At 90% with ON100 there is no statistical support: 95% bootstrap CI [−0.0004; +0.1087], which includes 0; sign test p 0.29 and Wilcoxon 0.15, according to `03_verificacion_matematica.md`. With ON_full the CI does not include 0, but the exact Wilcoxon gives p = 0.055, and no test has been corrected for multiple comparisons.
3. **Not consistent across all seeds.** At 70%, seed 83 gets worse with repair (−0.050) and seed 31 also (−0.027). At 90%, seeds 59 and 109 get worse with ON100 (−0.027 and −0.047); with ON_full, 59 and 109 get slightly worse (−0.007 and −0.033). Repair does not always help.
4. **No arm reaches 90% of the pre-damage level at 90% damage.** The best arm (ON_full) recovers 49.0 ± 20.2% of the pre-damage accuracy, with mean 0.220 against a threshold of 0.408. No seed with repair reaches 90% at 90% damage. At 50% it does (ON recovers 94.8%); at 70% the mean is 88.9%, but with an SD of 33.4 pp, so not all seeds reach it (seed 83 ends at 34% recovery, and seed 31 at 47%).
5. **ON_full recovers more than ON100 at 90%** (0.220 vs 0.162). The cause is that ON100 leaves 16 queue elements unrepaired (50 of 66 steps).
6. **Repair does not exceed 90% of the pre-damage level, and neither does the unrepaired network.** At 50% and 70% the OFF network also recovers part of the accuracy (82% and 75%), which suggests that retraining has its own recovery capacity. This conclusion does not isolate retraining: CREATE stays active in OFF (finding 3), so OFF is not an arm without regeneration and its recovery cannot be attributed to retraining alone. The accuracy difference contributed by repair is not statistically supported at 70% or at 90% (see conclusion 2); the structural difference is large at 300 cycles (12 vs 3 active neurons at 90%), but at 1500 cycles it shrinks to 12 vs 10.6 ± 0.7.
7. **With 8 seeds and no correction for multiple comparisons**, the accuracy difference at 70% and 90% (6 of 8 seeds in favor) should be taken as indicative, not conclusive.

## 9. Pending for the maintainer

- Decide on `experimentos/det_run1/` and `experimentos/det_run2/`. They have not been deleted because the deletion condition (hashes equal to those of `resultados/`) is not literally met for `repair_results.json`; the only difference is `tiempo_s`. They can be deleted if that explanation is accepted.
- Decide whether to fix findings 1, 2 and 4 (outside the current assignment).

## 10. Follow-up notes

- Long horizon (1500 cycles, levels 70% and 90%): see `notas/02b_horizonte_largo.md`.
- Undamaged control (same training without damage): see `notas/02c_control_sin_dano.md`. Recovery above 100% cannot be attributed to repair alone.
