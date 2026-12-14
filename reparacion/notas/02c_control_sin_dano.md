# 02c · Control without damage (NODMG) and OFF_noCREAR, 1500 post-repair cycles

Authorship: programming agent (TK-D2B86E6379EE). Single source of the figures: `experimentos/resultados_control/resumen_semilla_nivel.csv` (and `acc100_por_ciclo.csv` for the cross-check). The figures were recalculated with a verification script that lives outside the project; they were not copied from the LEEME.

Notation: accuracy values are `acc100` (100 pairs), as a fraction 0–1, or in percentage points (pp) when indicated. Decimals use a point. Sample standard deviation (ddof = 1) over 8 seeds.

## Commands

```
py -3.13 -X utf8 experimentos\reparacion_experimento.py --post-cycles 1500 --niveles 70 90 --control --outdir experimentos\resultados_control
py -3.13 -X utf8 verif_02c.py experimentos\resultados_control      # verification script, outside the project
```

Control design: 8 seeds (31, 47, 59, 71, 83, 97, 109, 127), damage levels 70 % and 90 %, 1500 post-repair cycles. NODMG arm: same state at the bifurcation point, no damage, no repair, with the same replay sequence. OFF_noCREAR arm: same damage as OFF, no repair, with CREATE (CREAR in code) disabled.

## 1. How much NODMG rises in 1500 cycles

Rise = `acc100_fin − acc100_pre` of NODMG, in pp. The result is identical at 70 % and at 90 % (it is the same arm; see limitations).

| Seed | acc100 pre | acc100 fin | Rise (pp) |
|---|---|---|---|
| 31 | 0.4267 | 0.4500 | +2.33 |
| 47 | 0.3767 | 0.3667 | −1.00 |
| 59 | 0.3800 | 0.4667 | +8.67 |
| 71 | 0.4767 | 0.5667 | +9.00 |
| 83 | 0.5867 | 0.5633 | −2.33 |
| 97 | 0.4900 | 0.6000 | +11.00 |
| 109 | 0.4167 | 0.4400 | +2.33 |
| 127 | 0.4767 | 0.5167 | +4.00 |
| **Mean ± sd** | | | **+4.25 ± 4.87** |

Sign: +6 seeds positive, −2 negative. Without damage, the 1500-cycle replay alone raises mean accuracy by about 4 pp: part of the "recovery above 100 %" of the other arms comes from here.

## 2. Recovery of OFF, ON100 and ON_full: relative to the previous level and relative to NODMG

Means ± sample standard deviation over 8 seeds. "Previous" = `acc100_fin / acc100_pre`. "NODMG" = `acc100_fin of the arm / acc100_fin of NODMG` in the same seed.

| Level | Arm | % of previous | % of NODMG |
|---|---|---|---|
| 70 % | OFF | 99.43 ± 8.21 | 91.10 ± 7.73 |
| 70 % | ON100 (= ON_full) | 105.00 ± 7.53 | 96.33 ± 9.18 |
| 70 % | NODMG (reference) | 109.62 ± 10.66 | 100.00 |
| 70 % | OFF_noCREAR | 99.57 ± 6.67 | 91.24 ± 6.70 |
| 90 % | OFF | 98.30 ± 15.16 | 90.48 ± 16.92 |
| 90 % | ON100 | 107.61 ± 23.69 | 99.30 ± 26.81 |
| 90 % | ON_full | 122.02 ± 19.25 | 112.61 ± 23.95 |
| 90 % | NODMG (reference) | 109.62 ± 10.66 | 100.00 |
| 90 % | OFF_noCREAR | 32.67 ± 12.69 | 30.20 ± 12.58 |

Per seed (% of previous / % of NODMG):

| Seed | 70 % OFF | 70 % ON_full | 90 % OFF | 90 % ON_full |
|---|---|---|---|---|
| 31 | 102.3 / 97.0 | 103.1 / 97.8 | 113.3 / 107.4 | 146.9 / 139.3 |
| 47 | 101.8 / 104.5 | 106.2 / 109.1 | 114.2 / 117.3 | 154.0 / 158.2 |
| 59 | 112.3 / 91.4 | 109.6 / 89.3 | 75.4 / 61.4 | 114.0 / 92.9 |
| 71 | 107.0 / 90.0 | 107.7 / 90.6 | 104.9 / 88.2 | 120.3 / 101.2 |
| 83 | 85.8 / 89.3 | 90.3 / 94.1 | 76.1 / 79.3 | 95.5 / 99.4 |
| 97 | 94.6 / 77.2 | 104.1 / 85.0 | 106.8 / 87.2 | 110.9 / 90.6 |
| 109 | 95.2 / 90.2 | 116.8 / 110.6 | 99.2 / 93.9 | 120.0 / 113.6 |
| 127 | 96.5 / 89.0 | 102.1 / 94.2 | 96.5 / 89.0 | 114.7 / 105.8 |

## 3. Paired differences per seed, with sign (pp of final acc100)

**Level 70 %**

| Seed | ON_full − NODMG | OFF − NODMG | ON_full − OFF |
|---|---|---|---|
| 31 | −1.00 | −1.33 | +0.33 |
| 47 | +3.33 | +1.67 | +1.67 |
| 59 | −5.00 | −4.00 | −1.00 |
| 71 | −5.33 | −5.67 | +0.33 |
| 83 | −3.33 | −6.00 | +2.67 |
| 97 | −9.00 | −13.67 | +4.67 |
| 109 | +4.67 | −4.33 | +9.00 |
| 127 | −3.00 | −5.67 | +2.67 |
| **Mean ± sd** | **−2.33 ± 4.55** (+2/−6) | **−4.87 ± 4.41** (+1/−7) | **+2.54 ± 3.15** (+7/−1) |

**Level 90 %**

| Seed | ON_full − NODMG | OFF − NODMG | ON_full − OFF |
|---|---|---|---|
| 31 | +17.67 | +3.33 | +14.33 |
| 47 | +21.33 | +6.33 | +15.00 |
| 59 | −3.33 | −18.00 | +14.67 |
| 71 | +0.67 | −6.67 | +7.33 |
| 83 | −0.33 | −11.67 | +11.33 |
| 97 | −5.67 | −7.67 | +2.00 |
| 109 | +6.00 | −2.67 | +8.67 |
| 127 | +3.00 | −5.67 | +8.67 |
| **Mean ± sd** | **+4.92 ± 9.73** (+5/−3) | **−5.33 ± 7.80** (+2/−6) | **+10.25 ± 4.50** (+8/−0) |

## 4. OFF_noCREAR versus OFF

| Level | Arm | Final acc100 (mean) | Final active neurons | Paired OFF_noCREAR − OFF (pp) |
|---|---|---|---|---|
| 70 % | OFF | 0.4475 ± 0.0458 | 12 in all 8 seeds | — |
| 70 % | OFF_noCREAR | 0.4487 ± 0.0478 | 4 in all 8 seeds | +0.12 ± 1.44 (+4/−4) |
| 90 % | OFF | 0.4429 ± 0.0728 | 9–11 | — |
| 90 % | OFF_noCREAR | 0.1471 ± 0.0567 | 1 in all 8 seeds | −29.58 ± 9.51 (+0/−8) |

By seed, at 90 %, the difference OFF_noCREAR − OFF is −27.0; −35.0; −14.67; −40.33; −23.67; −39.0; −20.33; −36.67 pp. At 70 %, the differences range from −2.00 to +2.33 pp: without CREATE the network keeps 4 neurons instead of 12, but accuracy does not change.

Reading: without CREATE, at 90 % the network does not recover (30 % of the NODMG level); the recovery of OFF at 90 % depends on CREATE. At 70 % there is no appreciable effect on accuracy.

## 5. Explicit conclusion: does ON's advantage at 90 % over NODMG survive?

**Not conclusively.** The ON_full − NODMG difference at 90 % is +4.92 pp (mean of the paired differences), with sd 9.73 and sign +5/−3. With n = 8, the standard error is 3.44 and t ≈ 1.43 (df = 7), with no significance. The median is +1.83 pp. Seeds 31 and 47 contribute almost all of the average: without them, the mean of the remaining 6 is ≈ +0.06 pp.

What does hold:

- ON_full versus OFF at 90 %: +10.25 pp, 8 of 8 seeds positive. That is, the repair outperforms the unrepaired arm.
- Versus NODMG, ON_full is **approximately at parity** with the undamaged control (+4.9 pp mean, −2.3 pp at 70 %), while OFF is below NODMG at both levels (−5.3 pp at 90 %, −4.9 pp at 70 %).

ON's advantage at 90 % is therefore "return to the undamaged trajectory" and not a demonstrably higher ceiling than the one the undamaged network would have. This result depends on 8 seeds and does not allow claiming superiority.

## Limitations

1. **Only 8 seeds.** The deviations are large (up to 23.9 pp in % of NODMG at 90 %). The sign differences at 90 % versus NODMG are not conclusive.
2. **NODMG is not an independent arm per level.** Its results are identical at 70 % and at 90 % in all seeds (same state, no damage). It contributes 8 samples, not 16, and its +4.25 pp rise is the same at both levels.
3. **Recovery > 100 % of the previous.** NODMG already rises +4.25 pp without damage, so the percentage relative to the previous overstates the repair. The useful comparison is the paired one with NODMG.
4. **`ciclos_hasta_90` does not apply to NODMG.** The network starts above the threshold, so the value is 0 in all 8 seeds by construction; it is not a result. In OFF_noCREAR at 90 %, no seed reaches the threshold (no value).
5. **CREATE does not run during repair.** In ON100 and ON_full there are 28–29 CREATE attempts versus 30 in OFF: the repair blocks CREATE while it is active, according to the design of `record_and_tick`. This is not a fault of the experiment, but it means CREATE does not act during the repair phase in any repaired arm.
6. **CREATE deactivation mechanism.** The method is replaced on the arm's instance, without touching the class or `sovereign_original/`. The counters (0 real attempts and 30 blocked calls in OFF_noCREAR) confirm that the block is effective.
7. **ON100 and ON_full are identical at 70 %**, because the repair queue completes within the 100 cycles (complete queue in all seeds). At 90 % they differ.
8. **Previous findings not re-tested here** (see `02_experimento_reparacion.md` and `LEEME_bec1.md`): the default zone of `start_recovery` and residual life in inactive neurons.
9. Local copy `experimentos/Sovereign_MLP_math_MVP.py`: the script no longer imports it; it is kept unchanged.

## Verification

- The 8 seeds × 2 levels × 6 arms of the CSV are read without unexpected gaps; the blanks in `ciclos_hasta_90` correspond to the seeds that do not reach 90 % (OFF at 70 % and 90 %, OFF_noCREAR at 70 % and 90 %).
- The NODMG figures (mean final accuracy 0.496 at both levels; recovery 109.62 % of the previous) and the paired ON_full − OFF differences match the LEEME.
- The paired ON_full − NODMG at 90 % (+4.92 pp, +5/−3) and OFF − NODMG at 70 % and 90 % match the LEEME, except for rounding.
