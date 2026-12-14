# Repair of Sovereign after massive damage

## 1. Objective

The `sovereign` repository includes a repair mechanism (`start_recovery` / `_recovery_step`) that had never been tested: its original README states that no damage was applied and that recovery was not activated. This work tests that mechanism: massive damage is applied to active hidden neurons, repair is activated, and the result is compared with networks that are not repaired and with controls.

Scope: only the repair mechanism is tested. The original repository code has not been modified.

## 2. Method

- **Network:** `ThreeSovereigns` on `TinyMLP`, loaded from `Sovereign_MLP_math_MVP.py` (original repository file).
- **Training:** replica of the `run_one_seed` loop (150 + 150 + 150 task cycles + 150 replay cycles). The replica matches the published JSON exactly for seeds 31, 47 and 59.
- **Seeds:** 31, 47, 59, 71, 83, 97, 109, 127 (n = 8).
- **State before damage:** 12 of 12 neurons active in all seeds (network at maximum capacity). Mean pre-damage accuracy: 0.4537.
- **Damage:** 50%, 70% and 90% of the active hidden neurons (k = 6, 8 and 11), chosen with a dedicated RNG (`seed+55555`). Each chosen neuron and all its W1 and W2 paths are zeroed out.
- **Explicit repair zone:** damaged neurons and all their paths, 6 elements per neuron (queues of 36, 48 and 66 elements).
- **Arms:**
  - `OFF`: no repair; CREATE (CREAR in code) remains active.
  - `ON100`: `start_recovery(duration=100)`.
  - `ON_full`: `duration = 2 · queue_size + 2`, so the queue is completed.
  - `CTRL_OFF`: `OrdinaryControl` with the same damage, no repair. It is a different network and serves only as context.
  - `NODMG` (only with `--control`): same network without damage, same replay.
  - `OFF_noCREAR` (only with `--control`): same damage as OFF, no repair, with CREATE (CREAR in code) disabled.
- **Post-damage replay:** 300 cycles (main experiment), 1500 cycles (long horizon, only 70% and 90%) and 1500 cycles with controls. All arms use the same batches.
- **Metrics:** accuracy over 100 pairs (these include training pairs) and over 20 evaluation pairs; normalized MSE; live neurons and paths.
- **Recovery:** final accuracy / pre-damage accuracy × 100. The recovery table always uses that ratio.

## 3. Results

Sources: `experimentos/resultados/` (300 cycles), `experimentos/resultados_largo/` (1500 cycles) and `experimentos/resultados_control/` (1500 cycles with controls). The figures were recalculated and verified in `notas/03_verificacion_matematica.md` and `notas/03b_verificacion_horizonte_largo.md`.

Convention: "pp" for **recovery** means percentage points of the pre-damage level. "pp" for **accuracy** means points of acc100 on a 0–1 × 100 scale.

### 3.1 Structure

At 300 cycles, with repair (ON) the network returns to 12 active neurons and 24 live W1 paths in all three levels. Without repair (OFF) 8, 6 and 3 active neurons remain at 50, 70 and 90%. This is the clearest structural result at 300 cycles.

At 1500 cycles (70% and 90%, `experimentos/resultados_control/resumen_nivel.csv`), OFF approaches the structure of ON: it ends with 12 active neurons at 70% and 10.6 ± 0.7 at 90%. With a long horizon the structural difference shrinks but does not fully disappear at 90%.

### 3.2 At 300 replay cycles

Final accuracy (100 pairs), mean ± standard deviation:

| Damage | OFF | ON100 | ON_full |
|---|---|---|---|
| 50% | 0.372 ± 0.095 | 0.426 ± 0.075 | 0.426 ± 0.075 |
| 70% | 0.330 ± 0.070 | 0.390 ± 0.126 | 0.390 ± 0.126 |
| 90% | 0.110 ± 0.045 | 0.162 ± 0.062 | 0.220 ± 0.084 |

At 90%, mean recovery is 25.1 ± 11.9% (OFF), 36.5 ± 14.7% (ON100) and **49.0 ± 20.2%** (ON_full). No arm reaches 90% of the pre-damage level with 300 cycles.

Paired difference ON − OFF (final accuracy, 100 pairs):

- 50%: +0.054 ± 0.041; positive in **8/8** seeds; sign-test p ≈ 0.008.
- 70%: +0.060 ± 0.067; positive in 6/8; sign-test p ≈ 0.29.
- 90% ON100: +0.052 ± 0.085; positive in 6/8; bootstrap 95% CI [−0.0004; +0.109], which includes 0.
- 90% ON_full: +0.110 ± 0.110; positive in 6/8.

### 3.3 Long horizon of 1500 cycles (70% and 90%)

Final recovery (% of pre-damage level), mean ± standard deviation:

| Damage | Arm | Final recovery | Reaches 90% | Cycles to 90% |
|---|---|---|---|---|
| 70% | OFF | 99.4 ± 8.2 | 8/8 | 393 ± 218 |
| 70% | ON100 = ON_full | 105.0 ± 7.5 | 8/8 | 305 ± 211 |
| 90% | OFF | 98.3 ± 15.2 | 7/8 | 849 ± 160 (n = 7) |
| 90% | ON100 | 107.6 ± 23.7 | 8/8 | 608 ± 190 |
| 90% | ON_full | 122.0 ± 19.2 | 8/8 | 479 ± 118 |

Paired difference ON − OFF in final recovery (pp of recovery):

- 70%: +5.57 ± 7.45; positive in 7/8 (sign-test p 0.07; Wilcoxon 0.039).
- 90% ON100: +9.30 ± 16.43; positive in 6/8; bootstrap CI [−1.24; +19.95], which includes 0. Inconclusive.
- 90% ON_full: **+23.72 ± 12.49**; positive in **8/8**; sign-test p = 0.0078; bootstrap CI [+15.57; +31.74].

At 90%, ON100 does not complete the queue: it completes 50 of 66 steps. That is why ON_full recovers more than ON100.

**Plateau.** Accuracy levels off from about 900 cycles only at 70% with ON100 and ON_full. At 90% with ON100 and ON_full the curve drops between 900 and 1200 and rises between 1200 and 1500. That rise is not statistically clear (the bootstrap CI across seeds includes 0). It cannot be stated that all arms have reached a plateau.

### 3.4 Controls without damage (1500 cycles)

- Without damage, replay alone raises accuracy on average by **+4.25 ± 4.87 pp** (6 seeds up, 2 down). Part of the recovery above 100% is continued training.
- **ON_full vs NODMG (no damage):** +4.92 ± 9.73 pp at 90% (+5/−3), not significant (t ≈ 1.43). At 70%: −2.33 ± 4.55 pp. ON_full stays close to the undamaged trajectory, but no superiority is demonstrated.
- **ON_full vs OFF (final accuracy):** +10.25 ± 4.50 pp at 90%, positive in 8/8 seeds. At 70%: +2.54 ± 3.15 pp, positive in 7/8.
- **OFF vs NODMG:** −5.33 pp at 90% and −4.87 pp at 70%.

### 3.5 Dependence on CREATE (CREAR in code)

Without CREATE (`OFF_noCREAR`), with the same damage and no repair:

- **70%:** final accuracy 0.4487 vs 0.4475 for OFF (difference +0.12 ± 1.44 pp). The network ends with 4 active neurons instead of 12, but accuracy does not change.
- **90%:** final accuracy 0.147 ± 0.057 vs 0.443 for OFF (difference −29.6 ± 9.5 pp; negative in 8/8). Without CREATE, the network does not recover at 90%. OFF's recovery at 90% depends on CREATE.

## 4. Limitations

- **Small sample:** n = 8 seeds per level. The p-values are nominal. No accuracy test at 70% or 90% survives a Bonferroni correction.
- **No correction for multiple comparisons** in the results tables.
- **Accuracy on training pairs:** acc100 includes training pairs. acc20 (evaluation pairs) gives the same direction of results with more noise.
- **One bifurcation point per seed** and a single replay seed.
- **One damage type:** complete active neurons with their paths. Only three levels.
- **Network at maximum capacity** (12 of 12 neurons) before damage: there are no spare neurons.
- **Default zone of `start_recovery`** (`affected_* = None`): in the smoke test it reactivated undamaged neurons. For that reason the experiment uses the explicit zone. Calling the function without an explicit zone may produce different behavior.
- **CREATE (CREAR in code) does not run during repair.** In the repaired arms there are 28–29 CREATE attempts vs 30 in OFF.
- **Neuron 0 is not protected from damage** (only from pruning). Damage zeroed it in 17 of 24 cases.
- **Residual life in inactive neurons:** appears only in OFF (48 rows, value 1). Low impact; the check is not exhaustive.
- **CTRL_OFF is a different network** (`OrdinaryControl`) with a different pre-damage accuracy (0.4633). It is not a direct baseline.
- **Long horizon and script version:** `reparacion_experimento.py` was modified after `resultados_largo/` was generated (adding `--post-cycles`, `--niveles` and the control). **Verified:** Regression 4 (`experimentos/LOG_regresion_import.txt`, log section `Regresion 4`, long horizon with final script) re-ran 1500 cycles with the final script and gave 6/6 identical sha256 values against `resultados_largo/`.
- **Granularity:** acc100 is the mean of three operations over 100 pairs; the minimum step is 1/300 ≈ 0.0033, not 0.01.
- **Notes with wording errors:** verification found incorrect sentences in notes 02 and 02b, now corrected (see notes 03 and 03b). This README uses the corrected figures, which match the CSV files.

## 5. How to reproduce

**Requirements:**

- Python 3.13 (the tests used 3.13.3).
- `numpy` (2.5.2 in the tests) and `matplotlib`. These are the two dependencies imported by `reparacion_experimento.py`; `matplotlib` is used for the figures. `torch` is not used.
- The file `Sovereign_MLP_math_MVP.py` from the `sovereign` repository. The script looks for it in the repository root (two levels above `experimentos/`, which is where this folder sits when used inside the repository). If it is elsewhere, specify it with `--orig-path PATH`.

From this README's folder:

```
py -3.13 -X utf8 experimentos\reparacion_experimento.py
```

By default it runs 8 seeds, levels 50/70/90%, 300 replay cycles and the arms OFF, ON100, ON_full and CTRL_OFF. It writes to `experimentos\resultados\`. It takes about 150 s in the published run. **Warning:** running it again overwrites the output folder.

**Flags** (read from the script's `argparse`):

| Flag | Effect |
|---|---|
| `--quick` | Smoke test: 2 seeds, 40 + 40 cycles, 150 post. Output `resultados_quick`. |
| `--control` | Levels 70 and 90, 1500 cycles, and adds `NODMG` and `OFF_noCREAR`. Output `resultados_control`. Mutually exclusive with `--quick`. |
| `--post-cycles N` | Post-damage cycles. Default 300 (1500 with `--control`). |
| `--niveles 70 90` | Filters damage levels in %. |
| `--outdir PATH` | Output folder; must lie inside the project folder. |
| `--orig-path PATH` | Explicit path to `Sovereign_MLP_math_MVP.py`. |

**Commands of the published runs:**

```
py -3.13 -X utf8 experimentos\reparacion_experimento.py --post-cycles 1500 --niveles 70 90 --outdir experimentos\resultados_largo
py -3.13 -X utf8 experimentos\reparacion_experimento.py --control --outdir experimentos\resultados_control
```

**Determinism:** three runs of the 300-cycle experiment gave the 6 CSV files identical byte for byte (checked by hash). `repair_results.json` differs only in `tiempo_s` (run time). The folders from those three runs are not included in this package. The 1500-cycle horizon was also repeated once: Regression 4 (`experimentos/LOG_regresion_import.txt`) re-ran 1500 cycles with the final script and reproduced the 6 CSV files of `resultados_largo/` byte for byte (identical sha256).

## 6. Folder map

Paths relative to this folder:

- `experimentos/`:
  - `reparacion_experimento.py`: the experiment script.
  - `resultados/`: 300 cycles, 8 seeds.
  - `resultados_largo/`: 1500 cycles, 70 and 90%.
  - `resultados_control/`: 1500 cycles with NODMG and OFF_noCREAR.
  - `LEEME_bec1.md`, `LEEME_control.md`: run logs.
  - `LOG_determinismo.txt`, `LOG_regresion_import.txt`, `LOG_regresion_post_cycles.txt`: determinism and regression logs.
- `notas/`: work and verification notes. `01_*` inventory and environment; `02_*` the experiment; `02b_*` the long horizon; `02c_*` the controls; `03_*` and `03b_*` the verifications; `verif_mat/` contains their scripts and outputs.
- `.gitignore`: git configuration for this folder.

The original script `Sovereign_MLP_math_MVP.py` is not in this folder; it is taken from the repository (see §5).

The 14 PNG figures were checked: they contain only the IHDR, IDAT, pHYs and IEND chunks, with no textual metadata (tEXt, iTXt) and no EXIF.

## 7. Conclusions

1. **Repair restores the structure at 300 cycles.** With ON, the network returns to 12 active neurons and 24 live W1 paths in all three levels. Without repair, at 300 cycles and 90% damage, 3 remain. At 1500 cycles, OFF reaches 10.6 ± 0.7 neurons at 90% and 12 at 70%: the structural difference shrinks with the long horizon.
2. **At 50% repair improves accuracy** in 8 of 8 seeds at 300 cycles (sign-test p ≈ 0.008).
3. **At 90% and 1500 cycles, ON_full beats OFF** in final recovery in 8 of 8 seeds (+23.7 pp of recovery; +10.3 pp of accuracy vs OFF in the 1500-cycle control).
4. **Against the undamaged network (NODMG), no superiority is demonstrated** (+4.9 pp at 90%, not significant).
5. **ON100 does not complete the queue at 90%** (50 of 66 steps), and its advantage over OFF is inconclusive (CI includes 0).
6. **At 70% the advantage is small** (+5.6 pp of recovery, 7 of 8 seeds, without robust significance).
7. **At 300 cycles no arm reaches 90% of the pre-damage level at 90% damage.** At 1500 cycles ON100 and ON_full do, in 8 of 8 seeds, and OFF in 7 of 8.
8. **Recovery at 90% depends on CREATE (CREAR in code).** Without CREATE, the network does not recover.

**Not demonstrated:** that repair improves accuracy compared with not damaging the network; that the effect holds with other seeds, other levels or other architectures.

## 8. Open items: none; see §4 Limitations

No technical open items; see §4 Limitations.

## 9. AI-assisted work statement

This work was prepared with AI assistance through the Matriz multi-agent workflow. The experiment code, the analyses and the texts were generated with that assistance. All figures were checked against the CSV and JSON files, and they were independently verified in notes 03 and 03b.

## Naming note / Glossary

The files and CSV columns keep their original Spanish names so that the reproducibility of the experiment is not broken (paths, flags, arm names and file names are used exactly as they appear in the code and in the results).

| Spanish term | English |
|---|---|
| `dano` | damage |
| `nivel` | level |
| `semilla` | seed |
| `brazo` | arm |
| `resultados` | results |
| `notas` | notes |
| `LEEME` | README |
| `pareado` | paired |
| estructura viva | live structure |

**Note on Spanish-language files.** The generated output files (`*_salida.txt`) and some output strings and reading patterns in `notas/verif_mat/*.py` intentionally remain in Spanish. They are the literal output of the scripts, and other scripts read them, so translating them would break reproducibility.
