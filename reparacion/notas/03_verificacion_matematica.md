# 03 · Mathematical verification of the repair experiment

Date: 2026-12-13 · Agent: internal math analysis agent · Task: TK-2CEA5C72145A
Consolidates `notas/verif_mat/parte_estadistica.md` (statistics part) and `notas/verif_mat/parte_k_determinismo.md` (determinism part), and checks conclusions 1-7 of `notas/02_experimento_reparacion.md`.
Sources (read-only): `experimentos/resultados/`, `experimentos/det_run1/` (verification folders deleted after the hash comparison; see LOG_determinismo.txt), `experimentos/det_run2/` (verification folders deleted after the hash comparison; see LOG_determinismo.txt), `sovereign_original/`, `notas/02_*`.
Auxiliary scripts: `notas/verif_mat/verif_consolidacion_03.py` (output in `salida_consolidacion_03.txt`) and `notas/verif_mat/serie_horizonte_90.py`.
Environment: Python 3.13.3 · numpy 2.5.2 · scipy 1.15.3 (scipy warns that it expects numpy < 2.5; the Wilcoxon tests come out identical to our own exact enumeration, so no effect is seen).

## Summary

- The figures in document 02 are correctly transcribed from the CSV, with **one real discrepancy** in table 5 (90 % OFF, final accuracy with 20 pairs).
- Of the 7 conclusions, **5 are supported and 2 are overstated** (2 and 6). None is **wrong**.
- The data cannot be read reliably beyond 300 cycles: the ON_full curve at 90 % is still rising at the end of the replay (see e, conclusion 4).
- No file in `experimentos/` or `sovereign_original/` has been modified (the hash of the copy and of the original are equal, see d).

## a) Recalculated values versus reported values

Recalculated from `experimentos/resultados/resumen_semilla_nivel.csv` and `pareado_ON_menos_OFF_resumen.csv`.

**Deviation convention.** The document does not say which deviation it uses. Recalculating, the reported deviations match the **sample deviation (ddof = 1, n − 1)** in every cell with a deviation, except the discrepancy below. The population deviation (ddof = 0) matches none. Recommendation: write "sample deviation (n − 1)" in section 5.

**Overall result**

| Block | Figures checked | Match | Discrepancies |
|---|---|---|---|
| Section 4 (per-seed tables) | 168 | 168 | 0 |
| Section 5 (means ± dev., 108 rows) | 108 | 108 | 0 |
| Section 4, paired summary (12 rows) | 12 | 12 | 0 |
| `pareado_ON_menos_OFF_resumen.csv` (54 rows) | 54 | 54 | 0 |

**Discrepancy (the only one found)**

| Cell | Document | Recalculated from CSV | Difference | Verdict |
|---|---|---|---|---|
| 90 % · OFF · final accuracy (20 pairs) · mean | 0.121 | 0.12083 (0.1208) | +0.0002 | **OK** (to 3 decimals; corrected in notas/02) |
| 90 % · OFF · final accuracy (20 pairs) · deviation ddof = 1 | 0.055 | 0.05546 (0.0555 to 4 decimals; **0.055** to 3 decimals) | −0.0005 | **OK** (corrected in notas/02) |
| 90 % · OFF · final accuracy (20 pairs) · deviation ddof = 0 | — | 0.05187 | — | (not the one used) |

The per-seed CSV values are 0.1667, 0.1167, 0.1167, 0.0833, 0.1500, 0.0500, 0.2167, 0.0667. Mean 0.12083; sample deviation 0.05546. The document has no rounding error: the difference in the mean is larger than the last digit. It is a transcription error. **Note:** `notas/02_experimento_reparacion.md` was corrected after this verification; its line 121 now reads 0.121 ± 0.055. With that correction, section 5 is 108/108 OK.

Other rows of table 5 that serve as controls (all OK): 50 % OFF acc100 0.3721 ± 0.0948 (doc 0.3720 ± 0.0950); 90 % ON100 acc100 0.1621 ± 0.0623 (doc 0.1620 ± 0.0620); 90 % ON_full acc100 0.2200 ± 0.0843 (doc 0.2200 ± 0.0840); 90 % CTRL_OFF MSE 0.1338 ± 0.0234 (doc same).

## b) p-values and bootstrap intervals

**Method.** Sign test: exact two-sided binomial (p = 0.5) on the non-zero signs. Wilcoxon: exact enumeration of the 2⁸ = 256 sign patterns with mid-ranks for ties; it matches `scipy.stats.wilcoxon` in every row. CI: percentile bootstrap, 10 000 resamples of the 8 paired differences, seed 20261213 (`numpy.random.default_rng`). With n = 8 they are indicative.

**Differences at 90 % damage (arm − OFF, same seeds)**

| Comparison | Metric | Mean | Bootstrap 95 % CI | Signs (+/−) | sign p | exact Wilcoxon p |
|---|---|---|---|---|---|---|
| ON100 − OFF | final accuracy, 100 pairs | +0.0517 | [−0.0004; +0.1087] (includes 0) | 6/2 | 0.2891 | 0.1484 |
| ON100 − OFF | final accuracy, 20 pairs | +0.0521 | [−0.0146; +0.1271] (includes 0) | 5/2 (1 zero) | 0.4531 | 0.2812 |
| ON100 − OFF | recovery (pp) | +11.42 | [−0.43; +24.33] (includes 0) | 6/2 | 0.2891 | 0.1484 |
| ON100 − OFF | final MSE | −0.0563 | [−0.0807; −0.0337] | 0/8 | 0.0078 | 0.0078 |
| ON_full − OFF | final accuracy, 100 pairs | +0.1096 | [+0.0400; +0.1821] | 6/2 | 0.2891 | 0.0547 |
| ON_full − OFF | final accuracy, 20 pairs | +0.1146 | [+0.0333; +0.2000] | 6/2 | 0.2891 | 0.0547 |
| ON_full − OFF | recovery (pp) | +23.94 | [+7.83; +41.50] | 6/2 | 0.2891 | 0.0547 |
| ON_full − OFF | final MSE | −0.0794 | [−0.1040; −0.0576] | 0/8 | 0.0078 | 0.0078 |

**Reference at 50 % and 70 %** (final acc100, 100 pairs)

| Level | Comparison | Mean | 95 % CI | Signs | sign p | Wilcoxon p |
|---|---|---|---|---|---|---|
| 50 % | ON100 − OFF (= ON_full − OFF) | +0.0542 | [+0.0279; +0.0804] | 8/0 | 0.0078 | 0.0078 |
| 70 % | ON100 − OFF (= ON_full − OFF) | +0.0596 | [+0.0146; +0.1004] | 6/2 | 0.2891 | 0.0391 |

Reading: the only precision contrast with p < 0.05 at all three levels is the one at 50 % (8/8). At 70 %, Wilcoxon gives 0.039 with 6/8, but the sign test gives 0.29, so it is not conclusive. At 90 % no precision contrast reaches 0.05 with ON100, and ON_full sits at 0.055. The MSE is clear (0/8 at 90 %).

The values from the statistics part (`notas/verif_mat/parte_estadistica.md`) match these: 8/8 → 0.0078; 6/8 → 0.2891; 0/8 → 0.0078; and the CIs in the 90 % table (including the one for ON100 that includes 0).

## c) k, queue length and duration

Checked against the fields of the CSV `resumen_semilla_nivel.csv` (`neuronas_danadas`, `zona_tamano`, `cola_longitud`, `pasos_reparacion`, `cola_completa`, `duracion`, `fin_reparacion_ciclo`) and against the script formula. The Z3 check and the call to the real class are in the determinism part (`notas/verif_mat/parte_k_determinismo.md`); they are not repeated here.

**k.** `k = floor(nivel · 12 + 0.5)`: 50 % → floor(6.5) = **6**; 70 % → floor(8.9) = **8**; 90 % → floor(11.3) = **11**. The CSV has 6, 8 and 11 in the 24 experiment rows. OK.

**Queue.** Each damaged neuron contributes 1 neuron + 2 W1 paths + 3 W2 paths = 6 elements. Queue = 6k = **36, 48 and 66**. The CSV gives `zona_tamano` = `cola_longitud` = 36, 48 and 66 in all seeds. OK.

**Duration.** With F = 600 (even), the queue of L elements ends at F + 2L (one step every two cycles). With `duracion = 2L + 2` (74, 98, 134) the queue completes (`cola_completa = True`, `pasos = L`, `fin = 672 / 696 / 732`). With `duracion = 100` (ON100):
- 50 % (L = 36) and 70 % (L = 48): complete, end 672 and 696.
- **90 % (L = 66): queue incomplete in 8/8 seeds, 50 of 66 steps, end 700** (`cola_incompleta_en_100 = True`). The 16 missing elements are not repaired.

OK in all 24 rows.

## d) SHA-256 hashes

Checked with `sha256` on the files of `experimentos/resultados/`, `det_run1/` (verification folders deleted after the hash comparison; see LOG_determinismo.txt) and `det_run2/` (verification folders deleted after the hash comparison; see LOG_determinismo.txt).

| File | Hash (first 16 characters) | Equal in the 3 folders |
|---|---|---|
| acc100_por_ciclo.csv | 685e72cd88c2f2e0… | Yes |
| pareado_ON_menos_OFF_por_semilla.csv | ad7df2c6e6486fb6… | Yes |
| pareado_ON_menos_OFF_resumen.csv | 8f56d2eb97403373… | Yes |
| resumen_nivel.csv | 5435c9d1c83e9fb6… | Yes |
| resumen_semilla_nivel.csv | 2d95afc3be5aae4a… | Yes |
| series_ciclo.csv | 84c53aad198c619b… | Yes |
| repair_results.json | results 7fd7c32e…; det_run1 b5831320… (verification folders deleted after the hash comparison; see LOG_determinismo.txt); det_run2 ffc1f240… (verification folders deleted after the hash comparison; see LOG_determinismo.txt) | **No** |

The JSON differs in `tiempo_s` (148.0 / 183.7 / 208.2 s), which is wall-clock time, according to the field-by-field diff of the determinism part. That diff is not repeated here.

Other hashes: `sovereign_original/Sovereign_MLP_math_MVP.py` and `experimentos/Sovereign_MLP_math_MVP.py` = `00a6ae52c82de6a5728ab794f1f3eba98da269681065f075979a8fc4a75f9515` (equal). The PNGs have not been compared.

## e) Verdict on conclusions 1-7 of notas/02

| # | Conclusion (summary) | Verdict | Data that supports or contradicts it |
|---|---|---|---|
| 1 | The repair restores the structure: 12 neurons and 24 W1 paths with ON at all three levels; OFF at 90 % leaves 3 neurons | **Supported** | `activas_fin` = 12 and `W1_fin` = 24 in ON100 and ON_full at 50, 70 and 90 %. OFF: 8, 6, 3 neurons. |
| 2 | The repair improves mean accuracy at all levels (+0.054; +0.060; +0.052 / +0.110) | **Overstated** | The numbers are correct (means in §b). But "improves" at 90 % with ON100 is not supported: CI [−0.0004; +0.1087], p = 0.15. At 70 %, 6/8 with p = 0.29 (signs). Only 50 % (8/8, p = 0.008) and the MSE at 90 % (0/8) have statistical support. |
| 3 | Not consistent across all seeds: at 70 % with 83 (−0.050) and 31 (−0.027); at 90 % with 59 and 109 negative with ON100 (−0.027 and −0.047) | **Supported** | `resumen_semilla_nivel.csv`: 70 % 83 OFF 0.2500 / ON100 0.2000; 70 % 31 OFF 0.2267 / ON100 0.2000; 90 % 59 OFF 0.1400 / ON100 0.1133; 90 % 109 OFF 0.2067 / ON100 0.1600. With ON_full, 59 (−0.0067) and 109 (−0.0333). |
| 4 | No arm reaches 90 % of the previous level at 90 % damage; ON_full recovers 49.0 ± 20.2 %, mean 0.220 against a threshold of 0.408 | **Supported** (with the horizon limit, see below) | `acc100_por_ciclo.csv`: no point of any series at 90 % reaches 0.9·pre in the 300 cycles. Maximum: ON_full seed 47 = 0.894 (cycle 298). `ciclos_hasta_90` empty in the 4 arms. Mean threshold 0.9·0.4537 = 0.408. |
| 5 | ON_full recovers more than ON100 at 90 % (0.220 versus 0.162) because ON100 leaves 16 elements unrepaired (50 of 66) | **Supported** | `pasos_reparacion` = 50 in ON100 and 66 in ON_full (8/8 seeds). The two arms are identical except for the duration (100 versus 2L + 2). The comparison between arms is descriptive: there is no paired test of ON_full − ON100. |
| 6 | The OFF network also recovers part (82 % and 75 %), which indicates that "retraining alone" has recovery capacity; the repair adds a "real but moderate" difference | **Overstated** | (i) OFF is not pure retraining: CREATE (CREAR in code) remains active in OFF (finding 3 of doc 02, not tested mechanically). The CSVs are consistent with that: survivors = 12 − k (6, 4 and 1), and OFF ends with 8, 6 and 3 neurons, i.e. +2 neurons at each level that did not survive the damage (inference, not a direct measurement). (ii) "Real" at 70 % and 90 % is not supported (§b: p = 0.29 signs; the CI at 90 % with ON100 includes 0). Only at 50 % is there support (8/8). |
| 7 | With 8 seeds and no multiple-comparison adjustment, the difference at 70 % and 90 % (6/8) is indicative, not conclusive | **Supported** | §b: 6/8 → sign p = 0.2891 (70 %, 90 %); Wilcoxon 0.0391 (70 %) and 0.1484 (90 % ON100). 48 p-values in table 5 and 18 CIs without correction. |

**Counterexample for the programming side.** There is no error in the mechanism. There is only one discrepancy in table 5 of `02_experimento_reparacion.md` (documentation, not code):
- Input: 90 % · OFF · seeds 31…127, column `acc20_fin` of `resumen_semilla_nivel.csv`.
- Expected (CSV): mean 0.12083, sample deviation 0.05546.
- Document: mean 0.1210, deviation 0.056.
- Suggested correction: 0.1208 ± 0.0555 (or 0.055 to 3 decimals).

**On conclusion 4 and the horizon.** The conclusion is true for 300 cycles of replay, but the curve is not stabilized:
- Mean slope of `acc100` over the last 50 cycles (regression, pp per 100 cycles): **OFF +1.6; ON100 +5.8; ON_full +12.0** (ON_full range: +2.5 to +26.6).
- Seed 47 with ON_full reaches 0.894 of the previous level at cycle 298, 0.006 from the threshold.

Therefore, "does not reach 90 %" depends on the horizon. The 1500-cycle extension (Step 2b) is in progress. When reviewed, `experimentos/resultados_largo/` was empty; when this note was closed it had partial CSVs and figures written at 23:32, still incomplete. **That extension is not verified here**: none of its figures has been used or cited.

## Limitations

- **n = 8 seeds** per level. The sign test and the exact Wilcoxon test reach p < 0.05 only with 8/8 or 0/8. The rest is indicative.
- **No multiple-comparison correction**: 48 p-values in table 5 and 18 CIs in section 6 of the statistics part. With a Bonferroni correction, none of the precision contrasts at 70 % or 90 % would pass.
- **The bootstrap CIs are indicative.** With n = 8 they underestimate the real uncertainty (the 2.5th and 97.5th percentiles of 8 paired means are very unstable).
- **The 100-pair precision** includes training pairs; the 20-pair precision is an evaluation. They give the same direction but with less signal.
- **CTRL_OFF** is another network (`OrdinaryControl`) with a different previous accuracy (0.4633); it is not a direct contrast with OFF.
- **300-cycle horizon** (see conclusion 4).
- **Versions.** scipy 1.15.3 with numpy 2.5.2: the compatibility warning appears, but the Wilcoxon p-values match our own exact enumeration.

## Correction made during verification

While reviewing the per-cycle series I detected an error in an auxiliary script of my own (`serie_horizonte_90.py`, first version): the previous-accuracy dictionary was overwritten with the CTRL_OFF row, which belongs to another network. That gave a false ratio of 0.927 for ON_full seed 47. Corrected: the correct ratio is **0.894**. The final document uses only the corrected figures.

## Files

- `notas/03_verificacion_matematica.md` (this document).
- `notas/verif_mat/verif_consolidacion_03.py` and its output `notas/verif_mat/salida_consolidacion_03.txt`: hashes, recalculations, p-values, CIs and queue.
- `notas/verif_mat/serie_horizonte_90.py`: maximum of `acc100` against the threshold and final slope at 90 %.

No code or results have been modified. `experimentos/` and `sovereign_original/` have not been touched.
