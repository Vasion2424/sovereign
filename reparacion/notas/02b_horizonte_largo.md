# 02b · Long horizon: 1500 cycles post-repair

Date: 2026-12-13 · Workflow task: TK-883844CDA8AF
All figures come from `experimentos/resultados_largo/` and were recalculated with a read-only verification script from `acc100_por_ciclo.csv` (one value per cycle) and `resumen_semilla_nivel.csv`. The script found no discrepancy with the CSV files.

## 1. Reason and commands

Reason: the 02 experiment (300 post-damage cycles) did not show whether the arms reached a plateau. The horizon was extended to 1500 post-damage cycles, only at levels 70% and 90%, to see whether 90% of the pre-damage level is reached and whether the curve flattens.

Command for the long run (as recorded in `repair_results.json`: `post_cycles = 1500`, `niveles = [0.7, 0.9]`, 8 seeds, full mode; time 320.7 s):

```
py -3.13 -X utf8 experimentos/reparacion_experimento.py --post-cycles 1500 --niveles 70 90 --outdir experimentos/resultados_largo
```

Note: the `--post-cycles` argument was added to the script for this run. The rest of the design (seeds, damage with `seed+55555`, arms OFF / ON100 / ON_full, duration 100 and full queue) is that of 02. `notas/02c_control_sin_dano.md` also changes the import and adds the undamaged control.

## 2. sha256 regression with 300 cycles

The log `experimentos/LOG_regresion_post_cycles.txt` records that a run with the default value (`post = 300`) produces 6/6 CSV files with sha256 identical to `experimentos/resultados/`. The folder of that second run (`det_run_check`) no longer exists, so it cannot be compared again. What was verified is that the six hashes in the log match the current files in `experimentos/resultados/` (`acc100_por_ciclo`, `pareado_*`, `resumen_nivel`, `resumen_semilla_nivel`, `series_ciclo`). Conclusion: the `--post-cycles` change does not alter the default run.

## 3. Table by seed and level

Final recovery = `acc100` at cycle 1500 / pre-damage `acc100` × 100. Cycles to 90% = first post-damage cycle (0 = immediately after damage) with `acc100 ≥ 0.9 × acc100 previo`, computed over the full cycle series (not sampled).

**Level 70%**

| seed | arm | acc100 pre | acc100 final | final recovery % | cycles to 90% |
|---|---|---|---|---|---|
| 31 | OFF | 0.4267 | 0.4367 | 102.34 | 561 |
| 31 | ON100 | 0.4267 | 0.4400 | 103.13 | 583 |
| 31 | ON_full | 0.4267 | 0.4400 | 103.13 | 583 |
| 47 | OFF | 0.3767 | 0.3833 | 101.77 | 277 |
| 47 | ON100 | 0.3767 | 0.4000 | 106.19 | 183 |
| 47 | ON_full | 0.3767 | 0.4000 | 106.19 | 183 |
| 59 | OFF | 0.3800 | 0.4267 | 112.28 | 33 |
| 59 | ON100 | 0.3800 | 0.4167 | 109.65 | 33 |
| 59 | ON_full | 0.3800 | 0.4167 | 109.65 | 33 |
| 71 | OFF | 0.4767 | 0.5100 | 106.99 | 254 |
| 71 | ON100 | 0.4767 | 0.5133 | 107.69 | 240 |
| 71 | ON_full | 0.4767 | 0.5133 | 107.69 | 240 |
| 83 | OFF | 0.5867 | 0.5033 | 85.80 | 520 |
| 83 | ON100 | 0.5867 | 0.5300 | 90.34 | 640 |
| 83 | ON_full | 0.5867 | 0.5300 | 90.34 | 640 |
| 97 | OFF | 0.4900 | 0.4633 | 94.56 | 584 |
| 97 | ON100 | 0.4900 | 0.5100 | 104.08 | 371 |
| 97 | ON_full | 0.4900 | 0.5100 | 104.08 | 371 |
| 109 | OFF | 0.4167 | 0.3967 | 95.20 | 259 |
| 109 | ON100 | 0.4167 | 0.4867 | 116.80 | 183 |
| 109 | ON_full | 0.4167 | 0.4867 | 116.80 | 183 |
| 127 | OFF | 0.4767 | 0.4600 | 96.50 | 659 |
| 127 | ON100 | 0.4767 | 0.4867 | 102.10 | 207 |
| 127 | ON_full | 0.4767 | 0.4867 | 102.10 | 207 |

At 70%, ON100 and ON_full are identical: the 48-element queue completes in both (48 steps).

**Level 90%**

| seed | arm | acc100 pre | acc100 final | final recovery % | cycles to 90% |
|---|---|---|---|---|---|
| 31 | OFF | 0.4267 | 0.4833 | 113.28 | 671 |
| 31 | ON100 | 0.4267 | 0.5433 | 127.34 | 586 |
| 31 | ON_full | 0.4267 | 0.6267 | 146.88 | 477 |
| 47 | OFF | 0.3767 | 0.4300 | 114.16 | 701 |
| 47 | ON100 | 0.3767 | 0.5500 | 146.02 | 365 |
| 47 | ON_full | 0.3767 | 0.5800 | 153.98 | 301 |
| 59 | OFF | 0.3800 | 0.2867 | 75.44 | 1110 |
| 59 | ON100 | 0.3800 | 0.3800 | 100.00 | 583 |
| 59 | ON_full | 0.3800 | 0.4333 | 114.04 | 535 |
| 71 | OFF | 0.4767 | 0.5000 | 104.90 | 844 |
| 71 | ON100 | 0.4767 | 0.4233 | 88.81 | 486 |
| 71 | ON_full | 0.4767 | 0.5733 | 120.28 | 418 |
| 83 | OFF | 0.5867 | 0.4467 | 76.14 | not reached |
| 83 | ON100 | 0.5867 | 0.4133 | 70.45 | 828 |
| 83 | ON_full | 0.5867 | 0.5600 | 95.45 | 453 |
| 97 | OFF | 0.4900 | 0.5233 | 106.80 | 737 |
| 97 | ON100 | 0.4900 | 0.5367 | 109.52 | 403 |
| 97 | ON_full | 0.4900 | 0.5433 | 110.88 | 387 |
| 109 | OFF | 0.4167 | 0.4133 | 99.20 | 902 |
| 109 | ON100 | 0.4167 | 0.5033 | 120.80 | 745 |
| 109 | ON_full | 0.4167 | 0.5000 | 120.00 | 672 |
| 127 | OFF | 0.4767 | 0.4600 | 96.50 | 979 |
| 127 | ON100 | 0.4767 | 0.4667 | 97.90 | 868 |
| 127 | ON_full | 0.4767 | 0.5467 | 114.69 | 591 |

Means across seeds (mean ± sample SD, n = 8 unless noted):

| level | arm | final recovery % | acc100 final | reaches 90% | cycles to 90% |
|---|---|---|---|---|---|
| 70 | OFF | 99.4 ± 8.2 | 0.4475 | 8/8 | 393 ± 218 |
| 70 | ON100 | 105.0 ± 7.5 | 0.4729 | 8/8 | 305 ± 211 |
| 70 | ON_full | 105.0 ± 7.5 | 0.4729 | 8/8 | 305 ± 211 |
| 90 | OFF | 98.3 ± 15.2 | 0.4429 | 7/8 (n = 7 for cycles) | 849 ± 160 |
| 90 | ON100 | 107.6 ± 23.7 | 0.4771 | 8/8 | 608 ± 190 |
| 90 | ON_full | 122.0 ± 19.2 | 0.5454 | 8/8 | 479 ± 118 |

## 4. Explicit answers

**Does any arm reach 90% of the pre-damage level with 1500 cycles?**
Yes. At 70% all three arms reach it in 8/8 seeds (OFF included). At 90%, ON100 and ON_full reach it in 8/8 and OFF in 7/8 (seed 83 never reaches it). At the end of the horizon (cycle 1500) recovery is ≥ 90% in all ON_full seeds (both levels) and in OFF at 70% except seed 83 (85.8%). At 90%, OFF ends below 90% in seeds 59 and 83, and ON100 in seeds 71 and 83.

**Does OFF also converge? Is the advantage of ON one of speed or of ceiling?**
- **Level 70%: OFF also converges; ON's advantage is small in the final stretch.** OFF also converges (8/8 reach 90%, and its curve flattens). ON100 arrives earlier in 5 of 8 seeds (mean −88 cycles in the paired comparison, with 2 seeds against and 1 tie). The ceiling advantage exists but is small: on the mean of the last 300 cycles, 0.4747 vs 0.4427 (+3.2 pp accuracy), and the final recovery is +5.6 pp on average (ON higher in 7/8 seeds).
- **Level 90%: speed and ceiling.** OFF stalls near 0.45 (on the mean of the last 300 cycles: 0.4475, not growing), while ON_full has a mean of 0.5363 over the same stretch. The paired difference ON_full − OFF in that stretch is +8.9 pp; it is not a change over time (ON_full goes from 0.5400 to 0.5363 between 901–1200 and 1201–1500). ON_full's final recovery is +23.7 pp versus OFF, positive in 8/8 seeds. ON100 improves less: its paired difference ON100 − OFF in the final stretch is +2.1 pp, which is also not a change over time (ON100 drops from 0.4904 to 0.4688 between the two stretches). This happens because it does not finish the queue: it completes 50 of 66 steps (the 66-element queue needs 132 cycles with one element every 2 cycles). On speed, when both reach 90%, ON_full and ON100 are faster in 7/7 seeds (mean −366 and −273 cycles).

Caveat: to compare ceilings I use the mean of the last 300 cycles rather than the isolated cycle-1500 value, because a single point is more sensitive to fluctuations (I did not measure that noise separately).

## 5. Paired difference ON − OFF at the end (sign per seed)

Seed order: 31, 47, 59, 71, 83, 97, 109, 127.

| level | comparison | mean final recovery difference (pp) | signs |
|---|---|---|---|
| 70 | ON100 − OFF | +5.57 ± 7.45 | + + − + + + + + (7/8 positive) |
| 70 | ON_full − OFF | +5.57 ± 7.45 | + + − + + + + + (identical to ON100) |
| 90 | ON100 − OFF | +9.30 ± 16.43 | + + + − − + + + (6/8 positive) |
| 90 | ON_full − OFF | +23.72 ± 12.49 | + + + + + + + + (8/8 positive) |

At 90%, the ON100 − OFF difference in final recovery is inconclusive: +9.30 pp with 95% bootstrap CI [−1.24; +19.95], which includes 0 (sign test p 0.29; Wilcoxon 0.20). Only ON_full − OFF at 90% is clear.

Cycles to 90% (only seeds where both arms reach it): 70%, ON100 − OFF = −88 on average (signs per seed in order: + − 0 − + − − −, i.e. 5 faster, 2 slower, 1 tie); 90%, ON100 − OFF = −273 and ON_full − OFF = −366 (n = 7, all negative).

## 6. Is there a plateau?

Comparison of the mean `acc100` over the last 300 cycles (post 1201–1500) with the previous 300 (post 901–1200), over the per-cycle series:

| level | arm | last 300 | previous 300 | difference | signs per seed |
|---|---|---|---|---|---|
| 70 | OFF | 0.4427 | 0.4396 | +0.0031 | + + − − − − + + |
| 70 | ON100 | 0.4747 | 0.4729 | +0.0018 | + + + − + + − − |
| 70 | ON_full | 0.4747 | 0.4729 | +0.0018 | identical to ON100 |
| 90 | OFF | 0.4475 | 0.4495 | −0.0020 | − − + + − + + + |
| 90 | ON100 | 0.4688 | 0.4904 | −0.0216 | − + + − − + + + |
| 90 | ON_full | 0.5363 | 0.5400 | −0.0036 | − − + − − + + − |

Reading: the plateau is not the same across arms. The table's differences are ±0.004 or less except ON100 at 90%, which drops 2.2 pp on average with mixed signs (3 of 8 seeds drop and 5 rise). According to the verification in 03b (§4-5), the plateau from ~900 cycles is only sustained at 70% ON100 and ON_full, classified as flat in both stretches (900–1200 and 1200–1500). At 70% OFF, the slope in 1200–1500 is +0.37 pp per 100 cycles (ambiguous). At 90% OFF the plateau appears only from 1200 cycles. At 90% ON100 and ON_full the curve drops in 900–1200 (−1.64 and −0.75 pp per 100 cycles) and rises in 1200–1500 (+0.75 and +0.71 pp per 100 cycles). The AR CI for that last stretch excludes 0, but the between-seed bootstrap CI includes 0 in all combinations, so the rise cannot be considered established. Therefore, it cannot be said that any arm keeps rising in a sustained way after 900 cycles.

## 7. Limitations

- **Sampling.** `series_ciclo.csv` and the figures use one point every 10 cycles. The numbers in this document (cycles to 90%, plateau, final recovery) do use the per-cycle series from `acc100_por_ciclo.csv`, but the figures and any reading of `series_ciclo.csv` have 10-cycle resolution.
- **Accuracy measured on 100 pairs that include training pairs** (`acc100`). It is not generalization accuracy; `acc20` (20 evaluation pairs) gives the same ordering of results but with more noise.
- **Granularity.** `acc100` is the mean over 3 operations (addition, subtraction, multiplication) of 100 pairs each, i.e. 3 × 100 = 300 cases. The minimum step between two values is 1/300 ≈ 0.0033, not 0.01. The differences of 0.002 that appear in this note are on the order of one 1/300 step and should not be read as real changes.
- **Recovery > 100%.** Several arms exceed 100% of the pre-damage level. The design has no **undamaged** control that keeps training for 1500 cycles with the same replay. OFF also rises substantially without repair, so part of the recovery is continued training and not repair. The `CTRL_OFF` control cannot separate it: it is a different network (`OrdinaryControl`) and does not recover (mean final acc100 0.411 at 70% and 0.135 at 90%, versus a pre-damage 0.463), so it is not a training baseline. An arm "undamaged, same training" is missing.
- **Few seeds.** Only 8 seeds; at 90% one seed (83, OFF) does not reach 90%, and the mean cycles for OFF at 90% is computed over 7.
- **Common pre-damage level.** The pre-damage level (≈0.45 on average) is low; the "90% of pre-damage" criterion refers to a fairly imprecise network.
- **A single fork point per seed.** All arms start from the same state; the replay seed was not varied.
- **Time.** The long run took 320.7 s, and the long-horizon runs were not repeated to check determinism (the determinism of 02 applies to the 300-cycle run).
- **Undamaged control.** See `notas/02c_control_sin_dano.md`: without damage, NODMG rises +4.25 pp over 1500 cycles with the same replay. ON_full returns to the NODMG trajectory (−2.33 pp at 70%, +4.92 pp at 90%, not significant), with no demonstrated superiority over an undamaged control.

## 8. Conclusions

1. With 1500 cycles, ON_full recovers 90% of the pre-damage level in all seeds at 70% and 90%. ON100 also reaches it in all seeds, but at 90% it does not complete the queue and ends below 90% in 2 seeds.
2. At 70%, OFF also converges, and the advantage of repair shows mostly as an accuracy difference in the final stretch: ON exceeds OFF in 1201–1500 by +3.2 pp (8/8 seeds positive). The attribution "mostly speed" is not supported: the difference in cycles to 90% (305 vs 393) is descriptive only and has not been tested.
3. At 90% the advantage is both ceiling and speed: OFF stalls near 0.45 while ON_full reaches ~0.54. Even so, part of the recovery above 100% of the pre-damage level may be continued training (see limitations).
4. The plateau from ~900 cycles is sustained only at 70% ON100 and ON_full. At 70% OFF the slope in 1200–1500 is ambiguous; at 90% OFF the plateau appears only from 1200; at 90% ON100 and ON_full the curve drops in 900–1200 and rises in 1200–1500, without the rise being established (the between-seed bootstrap CI includes 0).
5. Repair helps in this experiment, but the effect has not been separated from training longer: an undamaged control would be needed to claim that it is repair that raises accuracy above the pre-damage level.

## 9. Reference to the undamaged control

Without an undamaged control with the same training, the recovery above 100% for both OFF and ON cannot be attributed to repair alone: part of it is continued training. The undamaged control is in `notas/02c_control_sin_dano.md`, with its own figures (NODMG). The final recovery figures in this note should be read as "repair + continued training".
