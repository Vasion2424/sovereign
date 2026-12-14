# README · controls of the repair experiment (programming agent 1, TK-5CFB2F26926F)

## Commands (from the project folder, always with `py -3.13 -X utf8`)

```
py -3.13 -X utf8 experimentos\reparacion_experimento.py --control          # controls, output experimentos\resultados_control\
py -3.13 -X utf8 experimentos\reparacion_experimento.py                    # normal run, output experimentos\resultados\
py -3.13 -X utf8 experimentos\reparacion_experimento.py --post-cycles 1500 --niveles 70 90 --outdir experimentos\resultados_largo
py -3.13 -X utf8 experimentos\reparacion_experimento.py --outdir experimentos\otra_salida   # only inside the project
```

`--control` sets 8 seeds, levels 70 and 90, 1500 post-repair cycles, and adds two arms. It takes about 6.5 min.
The output must stay inside the project folder and outside `sovereign_original\`; otherwise the script ends with an error.

## Control arms

- **NODMG**: same trained state at the bifurcation point (fork), no damage, no repair, and the same 1500-cycle replay sequence. It serves as a reference: what the network does after the replay with no damage at all. It is run once per level as a check; its results are identical at 70 % and 90 % in the 8 seeds.
- **OFF_noCREAR**: same damage as OFF (same neurons, same paths), no repair, and CREATE (CREAR in code) disabled.

### How CREATE (CREAR in code) is disabled (without touching `sovereign_original/`)

CREATE runs in `ThreeSovereigns.record_and_tick` every 50 cycles, through `self._create_tick(...)`. On the arm's instance, that method is replaced by a function that does nothing and counts each call it would have served (`disable_create`). Neither the class nor the original is modified. Each arm records in `repair_results.json` (`control_crear`) the real CREATE attempts (`intentos_crear_replay`) and the blocked calls (`crear_bloqueado_llamadas`). OFF_noCREAR: 0 attempts and 30 blocked calls per run (1500 cycles / 50).

## Verification

- The OFF, ON100 and ON_full arms of the control are identical to `resultados_largo/` (rows and columns) in the series, the per-cycle acc100, the per-seed and per-level summaries, and the paired ON−OFF. See `LOG_regresion_import.txt`.
- The 6 full control CSVs are not identical to `resultados_largo/` because they include the NODMG and OFF_noCREAR rows; this is expected.

## Findings (mean ± SD across 8 seeds; 100-pair accuracy after 1500 cycles)

| Level | Arm | Final accuracy | Recovery (% of previous) | Final active neurons |
|---|---|---|---|---|
| 70 % | OFF | 0.448 ± 0.046 | 99.4 | 12.0 |
| 70 % | ON100 | 0.473 ± 0.048 | 105.0 | 12.0 |
| 70 % | ON_full | 0.473 ± 0.048 | 105.0 | 12.0 |
| 70 % | OFF_noCREAR | 0.449 ± 0.048 | 99.6 | 4.0 |
| 70 % | NODMG | 0.496 ± 0.079 | 109.6 | 12.0 |
| 90 % | OFF | 0.443 ± 0.073 | 98.3 | 10.6 |
| 90 % | ON100 | 0.477 ± 0.066 | 107.6 | 12.0 |
| 90 % | ON_full | 0.545 ± 0.058 | 122.0 | 12.0 |
| 90 % | OFF_noCREAR | 0.147 ± 0.057 | 32.7 | 1.0 |
| 90 % | NODMG | 0.496 ± 0.079 | 109.6 | 12.0 |

Paired differences per seed (sign: number of seeds with a positive / negative difference):

- **70 %**: ON−OFF = +2.5 pp (mean; SD 3.2; +7/−1). OFF_noCREAR−OFF = +0.1 pp (+4/−4): without CREATE the structure stays at 4 neurons (versus 12), but the final accuracy does not change.
- **90 %**: ON100−OFF = +3.4 pp (+6/−2). ON_full−OFF = +10.3 pp (SD 4.5; +8/−0). OFF_noCREAR−OFF = −29.6 pp (+0/−8).
- **90 % time to 90 %**: ON_full−OFF = −366 cycles (+0/−7; OFF reaches the threshold in 7 seeds, ON_full in 8).
- **Relative to NODMG** (no damage, same replay): at 70 %, ON−NODMG = −2.3 pp (+2/−6) and OFF−NODMG = −4.9 pp (+1/−7). At 90 %, ON_full−NODMG = +4.9 pp (+5/−3; SD 9.7) and OFF−NODMG = −5.3 pp (+2/−6). With 8 seeds, the effect of ON_full versus NODMG at 90 % is not conclusive.

Reading: at 70 % the repair gives a small but consistent improvement over OFF (7 of 8 seeds). At 90 % the full repair (ON_full) clearly beats OFF (8 of 8). In OFF, the natural recovery at 90 % depends almost entirely on CREATE: without CREATE the network collapses to a level similar to that of the ordinary damaged control (CTRL_OFF, 0.135).

## Anomalies and limitations

1. **`ciclos_hasta_90` does not apply to NODMG**: that network starts above the threshold, so its value is 0 in all seeds. In OFF_noCREAR at 90 % no seed reaches 90 % (n = 0).
2. **Recovery above 100 %**: ON_full at 90 % (122 %) and NODMG (110 %) exceed the pre-damage level. Part of that rise comes from the replay itself, not from the repair. That is why the useful comparison is the paired one with NODMG, not the percentage relative to the previous level.
3. **CREATE attempts**: in ON100 and ON_full there are 28–29 attempts versus 30 in OFF. CREATE does not run while the repair is active, according to the design of `record_and_tick`. This is not a fault.
4. **Local copy `experimentos/Sovereign_MLP_math_MVP.py`**: the script no longer imports it. It is identical to the original (cmp). It has not been deleted; it can be removed.
5. The finding about the default zone of `start_recovery` and the residual life in inactive neurons, described in `LEEME_bec1.md`, still stands. They have not been re-tested here.
6. There are only 8 seeds. The sign differences at 90 % between ON_full and NODMG are not conclusive.
