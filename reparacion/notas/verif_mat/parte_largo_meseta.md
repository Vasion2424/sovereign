# Part · Plateau slope by regression with CI (long horizon, 1500 cycles)

Workflow task: TK-0B0B385D7FA7
Script: `notas/verif_mat/largo_meseta.py` · Full output: `notas/verif_mat/largo_meseta_salida.txt`
Run: `py -3.13 -X utf8 notas/verif_mat/largo_meseta.py > notas/verif_mat/largo_meseta_salida.txt`

Read-only access to `experimentos/resultados_largo/` and `notas/02b_horizonte_largo.md`. No code or results were edited.

## 0. Data integrity (sha256)

| file | sha256 start | sha256 end |
|---|---|---|
| `experimentos/resultados_largo/acc100_por_ciclo.csv` | 28ce87191d53bdad31969a947aabf855be336f98e84a055f9d16bfb757875cae | same |
| `experimentos/resultados_largo/resumen_semilla_nivel.csv` | 2b75fd633ff3c0ff86596f9d390bb8c132bb4d41bdd5177ae0a0eb267a5c17fd | same |
| `notas/02b_horizonte_largo.md` (note read) | 1d15ec4b6b045a40913681bf41b1e3bd4b83b60c0c7205edd453112e4594bd28 | same |

Start and end match: the data did not change during the analysis.

Data: 64 series (2 levels × 4 arms × 8 seeds), cycles 0..1500 complete (1501 points per series). Seeds 31, 47, 59, 71, 83, 97, 109, 127. Analyzed: OFF, ON100 and ON_full. The CSV also contains `CTRL_OFF`, which is not in the assignment and was not analyzed.

## 1. Method

- **Slope** in pp of acc100 per 100 cycles. Stretches 900–1200 and 1200–1500, endpoints included (301 points each; 1200 appears in both).
- **Mean across seeds:** OLS on the mean curve. Student t CI with df = 299 (as requested).
- **Per seed:** OLS per seed. Mean of slopes with between-seed bootstrap CI (n = 8, B = 10,000, fixed seed 20261213). For reference, t CI with df = 7.
- **Autocorrelation control:** rho1 of the residuals of the mean curve; t CI with variance multiplied by (1+ρ)/(1−ρ) (AR(1) approximation).
- **(b)** Gain over 300 cycles = 3 × slope, relative to the final level (mean across seeds at cycle 1500).
- **Plateau criterion per stretch** (decided here; the assignment does not specify it): *flat* if the bootstrap CI includes 0 and |gain 300c| < 1 pp; *rises* / *falls* if the CI is above / below 0; *ambiguous* otherwise.
- **Sensitivity:** mean of slopes without seed 47.

## 2. Slopes and CIs (pp of acc100 per 100 cycles)

| level | arm | stretch | mean-curve slope [t CI] | rho1 residuals | AR CI (adjusted) | mean per seed (sd) | bootstrap seed CI | without s47 | gain 300c [boot CI] | classification |
|---|---|---|---|---|---|---|---|---|---|---|
| 70 | OFF | 900–1200 | +0.305 [+0.222, +0.388] | 0.939 | [−0.16, +0.77] | +0.305 (2.13) | [−1.15, +1.58] | +0.12 | +0.9 [−3.5, +4.7] (+2.1%) | flat (point estimate) |
| 70 | OFF | 1200–1500 | +0.365 [+0.319, +0.410] | 0.932 | [+0.12, +0.61] | +0.365 (2.22) | [−1.09, +1.77] | +0.32 | +1.1 [−3.3, +5.3] (+2.4%) | ambiguous |
| 70 | ON100 | 900–1200 | +0.250 [+0.199, +0.301] | 0.960 | [−0.11, +0.61] | +0.250 (0.88) | [−0.27, +0.88] | +0.23 | +0.8 [−0.8, +2.6] (+1.6%) | flat |
| 70 | ON100 | 1200–1500 | −0.022 [−0.057, +0.013] | 0.874 | [−0.16, +0.11] | −0.022 (0.25) | [−0.17, +0.15] | −0.04 | −0.1 [−0.5, +0.4] (−0.1%) | flat (narrow) |
| 70 | ON_full | 900–1200 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | flat |
| 70 | ON_full | 1200–1500 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | = ON100 | flat (narrow) |
| 90 | OFF | 900–1200 | +0.830 [+0.699, +0.961] | 0.954 | [−0.02, +1.68] | +0.830 (3.29) | [−1.29, +2.99] | +1.44 | +2.5 [−3.9, +9.0] (+5.6%) | ambiguous |
| 90 | OFF | 1200–1500 | −0.035 [−0.118, +0.048] | 0.956 | [−0.59, +0.52] | −0.035 (2.37) | [−1.63, +1.46] | +0.12 | −0.1 [−4.9, +4.4] (−0.2%) | flat |
| 90 | ON100 | 900–1200 | −1.639 [−1.843, −1.435] | 0.979 | [−3.60, +0.32] | −1.639 (4.04) | [−4.40, +0.69] | −1.86 | −4.9 [−13.2, +2.1] (−10.3%) | ambiguous |
| 90 | ON100 | 1200–1500 | +0.748 [+0.717, +0.778] | 0.878 | [+0.63, +0.87] | +0.748 (1.40) | [−0.10, +1.67] | +0.82 | +2.2 [−0.3, +5.0] (+4.7%) | ambiguous |
| 90 | ON_full | 900–1200 | −0.753 [−0.825, −0.681] | 0.956 | [−1.23, −0.28] | −0.753 (3.19) | [−3.06, +0.54] | −0.88 | −2.3 [−9.2, +1.6] (−4.1%) | ambiguous |
| 90 | ON_full | 1200–1500 | +0.707 [+0.669, +0.745] | 0.916 | [+0.53, +0.89] | +0.707 (2.24) | [−0.34, +2.35] | +0.87 | +2.1 [−1.0, +7.0] (+3.9%) | ambiguous |

Reading notes:

- The between-seed bootstrap CI includes 0 in all 12 combinations (level × arm × stretch). The t CI of the mean curve excludes 0 in 9 of them; this is an effect of autocorrelation, not evidence of a slope.
- **Autocorrelation:** rho1 of the residuals between 0.87 and 0.98. With ρ = 0.94 the effective size of the 301-cycle series is about 10 points (n·(1−ρ)/(1+ρ)), and the t CI is between 4 and 10 times narrower than it should be (factor √((1+ρ)/(1−ρ))). Therefore the t CI of the mean curve is optimistic and should not be used to draw conclusions. The per-seed CI is the honest unit because seeds are independent; with 8 seeds it has low power.
- **Power:** the SD of the per-seed slopes is 1 to 4 pp per 100 cycles. With 8 seeds, the bootstrap CI of the 300-cycle gain has a half-width of 1.5 to 6.5 pp. The data do not allow bounding a rise or fall of several pp.
- **Seed 47 (ON_full):** does not change any slope conclusion. At level 90% ON_full, without s47 the slope goes from +0.71 to +0.87 (1200–1500) and from −0.75 to −0.88 (900–1200): seed 47 pulls the slope down, it does not inflate it. It is the seed with the highest recovery (154%), and its acc100 drops slightly from 900–1200 (0.589) to 1201–1500 (0.582). Its effect is on the level, not on the slope.
- **Seed 71 (ON_full, 90%):** has the largest drop in 900–1200 (−8.6 pp/100c) and the largest rise in 1200–1500 (+6.1). It is the one that most inflates that arm's SD; with 8 seeds a single point like this moves the mean a lot.

## 3. (b) Gain over 300 cycles relative to the final level

Final level = mean across seeds at cycle 1500: 70% OFF 44.75 pp; 70% ON100 and ON_full 47.29 pp; 90% OFF 44.29 pp; 90% ON100 47.71 pp; 90% ON_full 54.54 pp.

- **Includes 0:** yes, in all 12 combinations (bootstrap CI).
- **Point gain over 300 cycles:** between −10% and +6% of the final level, with bootstrap CIs spanning from −13 pp to +9 pp. Only at 70% ON100/ON_full in 1200–1500 is the CI within ±1 pp (−0.5 to +0.4): the only combination where the plateau is bounded precisely.

## 4. (c) Verification of notas/02b

Recomputed from `acc100_por_ciclo.csv` (pre-damage from `resumen_semilla_nivel.csv`) and compared with the note and with the summary.

- **Table by seed and level (section 3):** 48 of 48 rows OK for acc100 pre, acc100 final, recovery (±0.02 pp) and cycles to 90%, against the note and against `resumen_semilla_nivel.csv`. Includes the case OFF 90% seed 83, which does not reach 90% (not reached).
- **Means across seeds:** 6 of 6 OK (mean recovery ± sd, acc100 final, reaches 90%, mean cycles ± sd).
- **Plateau table (section 6):** 6 of 6 OK (mean of last 300 vs previous 300, difference and signs per seed). At 70% ON_full, the note says "identical to ON100"; it was verified that the ON_full and ON100 series match exactly at that level (maximum difference 0).
- **Claim "plateau from ~900 cycles":** the figures are correct, but the interpretation is not. See section 5.

Definition caveat: the note uses 901–1200 (300 points) for the plateau table, and the analysis uses 900–1200 (301 points). No result changes.

## 5. (d) Verdict on "plateau from ~900 cycles"

| level | arm | 900–1200 | 1200–1500 | verdict |
|---|---|---|---|---|
| 70% | ON100 | flat | flat | **sustained** (the best-supported one, but with a wide CI in 900–1200) |
| 70% | ON_full | flat | flat | **sustained** (identical to ON100) |
| 70% | OFF | flat | ambiguous (+0.37 pp/100c; AR CI positive) | **not sustained**: still rising slightly at the end |
| 90% | OFF | ambiguous | flat | **partial** (flat only from 1200) |
| 90% | ON100 | ambiguous (−1.6 pp/100c) | ambiguous (+0.7 pp/100c, AR CI positive) | **not sustained**: falls, then rises |
| 90% | ON_full | ambiguous (−0.75 pp/100c) | ambiguous (+0.71 pp/100c, AR CI positive) | **not sustained**: falls, then rises |

Conclusion: the claim "there is a plateau in all arms from ~900 cycles" (02b, conclusion 4) **does not hold in its general form**:

1. At 70%, the plateau from ~900 is compatible with the data for ON100/ON_full, but cannot be demonstrated with 8 seeds: the 900–1200 CI is ±2 to ±4 pp over 300 cycles.
2. At 90%, there is no plateau from 900 in any arm. ON100 and ON_full fall in 900–1200 and rise in 1200–1500. With the AR CI, the mean curve of both keeps rising in the last stretch; across seeds, the CI includes 0. What can be stated is that **no slope is detected across seeds**, not that the curve is flat.
3. By arm: ON_full and ON100 at 70% are the closest to a plateau; OFF at 70% still rises slightly; at 90% OFF is the only one with a visible plateau, from 1200.

Message for the maintainer, in one line: with 1500 cycles and 8 seeds, **neither a plateau nor a rise could be demonstrated**; the claim of a plateau from 900 is at most partial. Settling it requires more seeds (on the order of 24–32) or a longer horizon with blocks of cycles in the bootstrap.

## 6. Limits

- 8 seeds: low power. Per-seed slope CIs are 1 to 4 pp per 100 cycles.
- The autocorrelation of the series makes the t CI of the mean curve optimistic (between 4 and 10 times narrower than it should be). The AR correction is approximate.
- The "flat" criterion uses the point estimate (|gain| < 1 pp) in addition to the CI; a stricter criterion (CI within ±1 pp) is only met at 70% ON100/ON_full in 1200–1500.
- Only OFF, ON100 and ON_full are analyzed. CTRL_OFF is outside the assignment.
- Slopes in acc100 over 100 training pairs (see 02b, limitations), not generalization accuracy.
- One damage level and one horizon; not checked with other stretch windows (e.g. 1000–1500 or 600–1200).
