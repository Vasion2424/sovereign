# 03b · Verification of the long horizon (1500 post-damage cycles)

- Task: TK-80E64F7898EC · Consolidation agent: internal math agent · Department: math
- Document verified: `notas/02b_horizonte_largo.md` (programming agent, TK-883844CDA8AF)
- Consolidated sources (not recalculated by hand):
  - `notas/verif_mat/largo_estadistica.py` → `notas/verif_mat/largo_estadistica_salida.txt` → `notas/verif_mat/parte_largo_estadistica.md` (statistics agent, TK-72B444035688)
  - `notas/verif_mat/largo_meseta.py` → `notas/verif_mat/largo_meseta_salida.txt` → `notas/verif_mat/parte_largo_meseta.md` (plateau-analysis agent, TK-0B0B385D7FA7)
- Data: `experimentos/resultados_largo/` (64 series: 2 levels × 4 arms × 8 seeds, cycles 0..1500).
- Output environment: Python 3.13.3, numpy 2.5.2, scipy 1.15.3.
- Read-only. No code, results, `experimentos/` or `sovereign_original/` were modified.

---

## 1. Data integrity (sha256)

Both scripts computed the hashes at the start and at the end of their execution. In neither case was there any change.

| file (`experimentos/resultados_largo/`) | sha256 | start = end |
|---|---|---|
| `acc100_por_ciclo.csv` | 28ce87191d53bdad31969a947aabf855be336f98e84a055f9d16bfb757875cae | yes |
| `pareado_ON_menos_OFF_por_semilla.csv` | 3774dc7ff00e4a8f8477d785f3bc28812e9e6a9b6eebcab3ffdf2da07961bc56 | yes |
| `pareado_ON_menos_OFF_resumen.csv` | bc9447796811c6fc942c500dc19b6d54fb300ce6fd7ae45b89f1c5b83b8231e7 | yes |
| `resumen_nivel.csv` | 236fd45178b6dd409393043861d08d86cdc057b4f79568dc1ed86b29d3bd152c | yes |
| `resumen_semilla_nivel.csv` | 2b75fd633ff3c0ff86596f9d390bb8c132bb4d41bdd5177ae0a0eb267a5c17fd | yes |
| `series_ciclo.csv` | 450406c47a9d21e6241efa4d32df0e8431e932e3d09a10f66b3a67e27b6f2b6e | yes |

Check: the hashes match between `largo_estadistica_salida.txt` and the independent run of `largo_meseta_salida.txt` (only for `acc100_por_ciclo.csv` and `resumen_semilla_nivel.csv`). **The CSVs did not change during the verification.**

Warning: the sha256 of the current `notas/02b_horizonte_largo.md` is `6cfb03a5a6caaf42836da1e9887424f4fdbac000bd79e37f924ab0c46f219272` (computed with sha256sum; it matches `largo_meseta_salida.txt`) (02b corrected after this verification; figures unchanged). The log of the plateau-analysis agent recorded `1d15ec4b6b045a40913681bf41b1e3bd4b83b60c0c7205edd453112e4594bd28` for that file; that value does not match the current one.

Provenance note: `experimentos/reparacion_experimento.py` is dated 23:44, later than the results in `resultados_largo/` (23:32). According to 02b §1, the script received changes (`--post-cycles`, `--niveles`, and then the undamaged control). The CSVs have not been reproduced with the current version of the script; see §6.

---

## 2. Table of figures from 02b

Result of the verification (`largo_estadistica_salida.txt`):

- **Figures verified: 479 · OK: 478 · Discrepancies: 1**

Breakdown by block:

| block of 02b (per `parte_largo_estadistica.md` §2) | figures | result |
|---|---|---|
| §3 per-seed table by level (48 rows × acc100 previous, final, recovery, cycles to 90 %) | 192 | 192 OK |
| §3 per-seed table, internal check against `resumen_semilla_nivel.csv` and the series | 144 | 144 OK |
| §3 means across seeds (recovery mean ± SD, final acc100, reaches 90 %, cycles ± SD) | 36 | 36 OK |
| §5 paired ON − OFF (against `pareado_ON_menos_OFF_por_semilla.csv`) | 44 | 44 OK |
| §5 paired differences (means and signs) and paired cycles to 90 % | 12 + 4 | 16 OK |
| §6 plateau table (mean 1201–1500 and 901–1200, difference, signs) | 24 | 24 OK |
| §4/§8 count statements in the text (seeds that do or do not reach 90 %, queue of 50/66 and 48, etc.) | 22 | 22 OK |
| §7 "each acc100 point is worth 0.01" | 1 | **DISCREPANCY** |

Total: 192 + 144 + 36 + 44 + 16 + 24 + 22 + 1 = 479 figures; 478 OK.

**Discrepancy (the only one):** 02b §7 says *"each acc100 point is worth 0.01"*.
- Exact data: acc100 is the mean of 3 operations (`OPS` = sum, subtract, multiply), each over 100 pairs. The step is **1/300 ≈ 0.0033**, not 0.01 (`experimentos/reparacion_experimento.py`, `per_op_acc` line 135 and `snapshot` line 172, per `parte_largo_estadistica.md`).
- Measured: 100.00 % of the acc100 values are multiples of 1/300; only 33.00 % are multiples of 0.01. Example: 0.4367 = 131/300.
- Consequence: the "0.002" differences in 02b are of the order of one step of 1/300, not of a "point" of 0.01.

Tolerances used: acc100 ±0.00005; percentages ±0.005 (or ±0.05 for means); cycles exact.

---

## 3. Tests ON − OFF (paired by seed, n = 8)

Sign test: exact two-sided binomial. Wilcoxon: `scipy.stats.wilcoxon(method='exact')`, verified by exact enumeration (same p-values). 95 % CI: percentile bootstrap of the mean of the differences, 10 000 resamples, seed 20261213.

| level | comparison | metric | n | positive | mean ± SD (pp) | sign p | Wilcoxon p | 95 % bootstrap CI (pp) |
|---|---|---|---|---|---|---|---|---|
| 70 % | ON100 − OFF | final recovery | 8 | 7 of 8 | +5.57 ± 7.45 | 0.0703 | 0.0391 | [+1.39; +10.81] |
| 70 % | ON_full − OFF | final recovery | 8 | 7 of 8 | +5.57 ± 7.45 | 0.0703 | 0.0391 | [+1.39; +10.81] |
| 90 % | ON100 − OFF | final recovery | 8 | 6 of 8 | +9.30 ± 16.43 | 0.2891 | 0.1953 | [−1.24; +19.95] |
| 90 % | ON_full − OFF | final recovery | 8 | 8 of 8 | +23.72 ± 12.49 | 0.0078 | 0.0078 | [+15.57; +31.74] |
| 70 % | ON100 − OFF | mean cycles 1201–1500 (pp acc100) | 8 | 8 of 8 | +3.20 ± 1.99 | 0.0078 | 0.0078 | [+1.93; +4.51] |
| 70 % | ON_full − OFF | mean cycles 1201–1500 (pp acc100) | 8 | 8 of 8 | +3.20 ± 1.99 | 0.0078 | 0.0078 | [+1.93; +4.51] |
| 90 % | ON100 − OFF | mean cycles 1201–1500 (pp acc100) | 8 | 6 of 8 | +2.13 ± 7.12 | 0.2891 | 0.3828 | [−2.66; +6.53] |
| 90 % | ON_full − OFF | mean cycles 1201–1500 (pp acc100) | 8 | 8 of 8 | +8.88 ± 5.07 | 0.0078 | 0.0078 | [+5.48; +11.96] |
| 70 % | ON100 − OFF | sensitivity 1200–1500 (301 values) | 8 | 8 of 8 | +3.21 ± 1.99 | 0.0078 | 0.0078 | [+1.94; +4.52] |
| 70 % | ON_full − OFF | sensitivity 1200–1500 (301 values) | 8 | 8 of 8 | +3.21 ± 1.99 | 0.0078 | 0.0078 | [+1.94; +4.52] |
| 90 % | ON100 − OFF | sensitivity 1200–1500 (301 values) | 8 | 6 of 8 | +2.13 ± 7.12 | 0.2891 | 0.3828 | [−2.66; +6.53] |
| 90 % | ON_full − OFF | sensitivity 1200–1500 (301 values) | 8 | 8 of 8 | +8.88 ± 5.07 | 0.0078 | 0.0078 | [+5.48; +11.96] |

Reading:
- The minimum possible two-sided p with n = 8 is 0.0078. Values of 0.0078 correspond to 8 of 8 signs in the same direction.
- In final recovery only **90 % ON_full − OFF** is clear (8/8). At 70 % the difference is moderate (7/8, sign p 0.07; Wilcoxon 0.039).
- In 1201–1500, the advantage of ON at 70 % (+3.2 pp, 8/8) and of ON_full at 90 % (+8.9 pp, 8/8) is consistent in sign. ON100 at 90 % is not (6/8).
- 70 % ON_full doubles exactly 70 % ON100 (see §6); these rows are not independent tests.

---

## 4. Plateau slopes by segment and CI

Source: `notas/verif_mat/largo_meseta_salida.txt` and `notas/verif_mat/parte_largo_meseta.md`.

Units: slope in pp of acc100 per 100 cycles. Segments 900–1200 and 1200–1500 (301 points each).

Methods:
- **t CI** of the mean curve, df = 299. Optimistic because of autocorrelation.
- **AR CI**: t CI corrected by (1+ρ)/(1−ρ), approximate.
- **Bootstrap CI between seeds** (n = 8, B = 10 000, seed 20261213). It is the honest unit, but low in power.
- **Gain in 300 cycles** = 3 × slope, with bootstrap CI, relative to the final level (mean at cycle 1500).
- Classification criterion (*flat / ambiguous*): defined by the plateau-analysis agent because the assignment did not fix it: *flat* if the bootstrap CI includes 0 and |gain 300c| < 1 pp; *ambiguous* otherwise.

| level | arm | segment | mean slope [t CI] | ρ1 residuals | AR CI | bootstrap CI between seeds | gain 300c [boot CI] | classification |
|---|---|---|---|---|---|---|---|---|
| 70 | OFF | 900–1200 | +0.305 [+0.222; +0.388] | 0.939 | [−0.16; +0.77] | [−1.15; +1.58] | +0.9 pp [−3.5; +4.7] | flat |
| 70 | OFF | 1200–1500 | +0.365 [+0.319; +0.410] | 0.932 | [+0.12; +0.61] | [−1.09; +1.77] | +1.1 pp [−3.3; +5.3] | ambiguous |
| 70 | ON100 | 900–1200 | +0.250 [+0.199; +0.301] | 0.960 | [−0.11; +0.61] | [−0.27; +0.88] | +0.8 pp [−0.8; +2.6] | flat |
| 70 | ON100 | 1200–1500 | −0.022 [−0.057; +0.013] | 0.874 | [−0.16; +0.11] | [−0.17; +0.15] | −0.1 pp [−0.5; +0.4] | flat (narrow) |
| 70 | ON_full | 900–1200 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | flat |
| 70 | ON_full | 1200–1500 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | flat (narrow) |
| 90 | OFF | 900–1200 | +0.830 [+0.699; +0.961] | 0.954 | [−0.02; +1.68] | [−1.29; +2.99] | +2.5 pp [−3.9; +9.0] | ambiguous |
| 90 | OFF | 1200–1500 | −0.035 [−0.118; +0.048] | 0.956 | [−0.59; +0.52] | [−1.63; +1.46] | −0.1 pp [−4.9; +4.4] | flat |
| 90 | ON100 | 900–1200 | −1.639 [−1.843; −1.435] | 0.979 | [−3.60; +0.32] | [−4.40; +0.69] | −4.9 pp [−13.2; +2.1] | ambiguous |
| 90 | ON100 | 1200–1500 | +0.748 [+0.717; +0.778] | 0.878 | [+0.63; +0.87] | [−0.10; +1.67] | +2.2 pp [−0.3; +5.0] | ambiguous |
| 90 | ON_full | 900–1200 | −0.753 [−0.825; −0.681] | 0.956 | [−1.23; −0.28] | [−3.06; +0.54] | −2.3 pp [−9.2; +1.6] | ambiguous |
| 90 | ON_full | 1200–1500 | +0.707 [+0.669; +0.745] | 0.916 | [+0.53; +0.89] | [−0.34; +2.35] | +2.1 pp [−1.0; +7.0] | ambiguous |

Notes:
- The bootstrap CI between seeds **includes 0 in all 12 combinations**. The t CI excludes it in 9 of them; that is an effect of autocorrelation, not evidence of a slope.
- ρ1 of the residuals: between 0.874 and 0.979 (range 0.87–0.98). With ρ ≈ 0.94, the effective size is about 10 points; the t CI is 4–10 times narrower than it should be.
- Power: the SD of the slopes per seed is 1 to 4 pp per 100 cycles. With 8 seeds, the CI of the gain in 300 cycles has a half-width of 1.5 to 6.5 pp.
- Only 70 % ON100/ON_full in 1200–1500 has a CI within ±1 pp (−0.5 to +0.4 pp).
- Sensitivity without seed 47: does not change any classification; at 90 % ON_full the slope goes from +0.71 to +0.87 (1200–1500).

### Table of means at 300 cycles (from `02b` §6, verified)

| level | arm | mean 1201–1500 | mean 901–1200 | difference | signs per seed |
|---|---|---|---|---|---|
| 70 | OFF | 0.4427 | 0.4396 | +0.0031 | + + − − − − + + |
| 70 | ON100 | 0.4747 | 0.4729 | +0.0018 | + + + − + + − − |
| 70 | ON_full | 0.4747 | 0.4729 | +0.0018 | identical to ON100 |
| 90 | OFF | 0.4475 | 0.4495 | −0.0020 | − − + + − + + + |
| 90 | ON100 | 0.4688 | 0.4904 | −0.0216 | − + + − − + + + |
| 90 | ON_full | 0.5363 | 0.5400 | −0.0036 | − − + − − + + − |

---

## 5. Verdict on the conclusions of 02b §8

### Conclusion 1 · *"With 1500 cycles, ON_full recovers 90 % of the previous level in all seeds at 70 % and 90 %; ON100 also reaches it in all seeds, but at 90 % it does not complete the queue and ends below 90 % in 2 seeds."*

**SUPPORTED.**
- ON_full: reaches 90 % in 8/8 seeds at both levels. Minimum final recovery 95.45 % (90 %, seed 83).
- ON100: reaches 90 % in 8/8 at both levels. At 90 % it ends below 90 % in 2 seeds (71: 88.81 %; 83: 70.45 %).
- Queue at 90 % with ON100: 50 of 66 steps completed in all seeds (`02b` §4).

### Conclusion 2 · *"In 70 % the advantage of the repair is above all speed: OFF also converges, with small differences in final accuracy (+3 pp in the final segment)."*

**OVERSTATED in the attribution "above all speed".**
- Data: OFF also converges (8/8 reach 90 %). Difference in cycles to 90 %: 305 (ON100) versus 393 (OFF); SD ≈ 210–220. That difference is only descriptive: **there is no speed test** in 02b (cycles to 90 % were not contrasted).
- The accuracy difference in 1201–1500 is +3.20 pp, with 8/8 positive signs (p = 0.0078, CI [+1.93; +4.51]). It is a consistent **ceiling** effect, not merely "small" or "speed".
- The figures (+3 pp in the final segment) are correct. What is not supported is that it is "above all" speed.

### Conclusion 3 · *"At 90 % the advantage is ceiling and speed: OFF stagnates near 0.45 while ON_full reaches ~0.54. Even so, part of the recovery above 100 % of the previous may be continued training."*

**SUPPORTED, with a nuance.**
- ON_full − OFF in 1201–1500: +8.88 pp, bootstrap CI [+5.48; +11.96], 8/8 positive (p = 0.0078). ON_full mean 0.5363; OFF 0.4475.
- "OFF stagnates": OFF is flat from 1200 (*flat* classification, slope −0.035 pp/100c). In 900–1200 its slope is +0.83 pp/100c with a bootstrap CI that includes 0 (*ambiguous*). The stagnation holds **only from 1200**.
- The warning about continued training is correct and necessary (see §6: no undamaged control).

### Conclusion 4 · *"There is a plateau in all arms from ~900 cycles."*

**OVERSTATED (false in its general form for 90 % ON100 and ON_full).** Verdict by arm, per the classification in `parte_largo_meseta.md` §5:

| level | arm | 900–1200 | 1200–1500 | verdict |
|---|---|---|---|---|
| 70 % | ON100 | flat | flat | **sustained** |
| 70 % | ON_full | flat | flat | **sustained** (identical to ON100) |
| 70 % | OFF | flat | ambiguous (+0.37 pp/100c; AR CI positive) | **not sustained** |
| 90 % | OFF | ambiguous | flat | **partial** (flat only from 1200) |
| 90 % | ON100 | ambiguous (−1.64 pp/100c) | ambiguous (+0.75 pp/100c; AR CI [+0.63; +0.87]) | **not sustained** |
| 90 % | ON_full | ambiguous (−0.75 pp/100c) | ambiguous (+0.71 pp/100c; AR CI [+0.53; +0.89]) | **not sustained** |

Conclusion: the claim in 02b only holds for **70 % ON100 and ON_full**. It is **partial** for 90 % OFF. What 02b §6 says ("No arm keeps rising in a sustained way after about 900 cycles") is incorrect for 90 % ON100/ON_full, which drop in 900–1200 and rise in 1200–1500 according to the AR CI, although the bootstrap CI includes 0.

Note: the assignment said the claim holds only for 70 % ON100/ON_full and is partial for 90 % OFF; the analysis confirms that and adds that **70 % OFF does not hold either** (ambiguous in 1200–1500).

### Conclusion 5 · *"The repair helps in this experiment, but the effect has not been separated from training longer: a control without damage would be needed to claim that it is the repair that raises accuracy above the previous level."*

**SUPPORTED in essence; the justification needs precision.**
- The correct point: the **absolute** recovery above the previous level cannot be attributed to the repair without an undamaged control with the same training (`CTRL_OFF` does not serve: it is another network without recovery).
- What the text does not say: the **ON − OFF** comparison does control for continued training, because both arms train for 1500 cycles. Therefore the relative advantage of ON over OFF (+3.2 pp at 70 %, +8.9 pp at 90 % with ON_full in 1201–1500) is attributable to the repair mechanism within this design. What is missing is only for the absolute recovery.

### Wording errors in 02b (for its author; not edited here)

1. **§4**: *"ON_full rises to 0.5363 in the same segment (+8.9 pp)"*. False as a temporal change: ON_full goes from 0.5400 to 0.5363 (−0.36 pp). The +8.9 pp is the **ON_full − OFF** difference in 1201–1500.
2. **§4**: *"ON100 improves less (+2.1 pp in the final segment)"*. The +2.13 pp is **ON100 − OFF**. ON100 changes −2.2 pp relative to 901–1200.
3. **§6 "Reading"**: *"No arm keeps rising in a sustained way"*: not sustainable for 90 % ON100/ON_full (see conclusion 4).
4. **§7**: the granularity of acc100 is 1/300, not 0.01 (see §2).
5. **§8 conclusion 4**: false in its general form (see above).

---

## 6. Limitations

1. **n = 8 seeds.** Low power: the bootstrap CI of the gain in 300 cycles has a half-width of 1.5 to 6.5 pp; the per-seed slope CIs are 1 to 4 pp per 100 cycles.
2. **No multiple-comparison correction.** 12 tests are run (2 levels × 2 arms × 3 metrics, the third being sensitivity). With Bonferroni (×12), the minimum possible p with n = 8 (0.0078) becomes 0.094: **no test survives correction at 5 %**. The p-values are nominal.
3. **Duplicates among the tests.** ON100 and ON_full at 70 % are exactly identical (maximum difference 0 in the 8 seeds and 1501 cycles). There are 3 pairs of duplicated tests at 70 % (final recovery, segment 1201–1500 and sensitivity), so the effective number of independent tests is 9, not 12. With 9 tests, the minimum p (0.0078) × 9 = 0.070, still not below 0.05. The author should explain whether the ON100 and ON_full arms at 70 % are actually different in the design.
4. **Unstable bootstrap.** With n = 8 there are 256 possible resampling combinations; the CI may be too narrow or too wide. The bootstrap CIs are indicative.
5. **Autocorrelation.** The per-cycle series has ρ1 between 0.87 and 0.98. The t CI of the mean curve is optimistic; the AR correction is approximate. The segment and gain CIs are indicative.
6. **No undamaged control with the same training.** The recovery above 100 % of the previous is not separated from continued training. `CTRL_OFF` (another network, `OrdinaryControl`) is not a valid baseline.
7. **Code version.** `experimentos/reparacion_experimento.py` is dated 23:44, later than `resultados_largo/` (23:32). The script was modified after the CSVs were generated (adding `--post-cycles`, `--niveles` and the undamaged control, per 02b §1). It has not been verified that the current version reproduces the six CSVs. Pending: rerun with the final version and compare hashes.
8. **Plateau criterion not set by the assignment.** The flat/ambiguous classification was defined by the plateau-analysis agent; another criterion could change the label of several cells.
9. **Measurement on training pairs.** acc100 measures 100 pairs that are part of the training, not generalization accuracy (`acc20` gives the same order with more noise).
10. **One damage level and one horizon.** Another window of segments (e.g. 1000–1500 or 600–1200) has not been checked.
11. **Version warning.** scipy 1.15.3 asks for numpy < 2.5.0; the environment has numpy 2.5.2. The calculations run, but you should align the versions.
12. **Time.** The long run took 320.7 s and was not repeated to check determinism at 1500 cycles.

---

## 7. Summary for the maintainer

- The figures of 02b match the CSVs in 478 of 479 cases. The only discrepancy is textual (acc100 step = 1/300, not 0.01).
- Recovery to 90 % of the previous level is reached in 8/8 seeds with ON_full (at both levels) and with ON100 at 70 %; with ON100 at 90 %, 2 seeds end below at the end.
- The advantage of ON over OFF is consistent in 1201–1500 at 70 % (+3.2 pp, 8/8) and at 90 % with ON_full (+8.9 pp, 8/8). At 90 % with ON100 there is no clear signal (6/8, CI includes 0).
- **The plateau "from ~900 in all arms" does not hold**: it holds only at 70 % ON100/ON_full. Conclusion 4 of 02b §8 and §6 must be corrected.
- Three sentences in 02b §4 confuse a difference with a temporal change (see §5). They must be corrected.
- With n = 8 and 12 tests, no difference survives the Bonferroni correction. The result is indicative.
- To claim that recovery above the previous level is due to the repair, the undamaged control (`notas/02c_control_sin_dano.md`, pending) is needed.
