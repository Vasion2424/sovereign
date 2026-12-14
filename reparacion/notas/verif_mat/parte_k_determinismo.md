# Part k, queue, duration and determinism · verification (TK-A7F6472CA1B4)

Script: `notas/verif_mat/verif_k_cola_duracion.py` (reproducible output with `py -3.13 -X utf8 -B`).
Network used: `../../sovereign_original/Sovereign_MLP_math_MVP.py` (SHA-256 `00a6ae52c82de6a5728ab794f1f3eba98da269681065f075979a8fc4a75f9515`), loaded by importlib after validating the hash.

## 1. Number of damaged neurons k

Formula of the experiment: `k = max(1, floor(nivel*n_activas + 0.5))` (`experimentos/reparacion_experimento.py:184`), with n_activas = 12. Exact check with `Fraction`, with floats as in the code, and with Z3 (`k = floor(x)` with `x` an exact real; `sat` for the expected k and `unsat` for any other k).

| Level | nivel (float) | n_activas | x = nivel·n+0.5 (exact) | k Fraction | k float | Z3 correct k | Z3 other k | expected k | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 50 % | 0.5 | 12 | 6.5 | 6 | 6 | sat | unsat | 6 | OK |
| 70 % | 0.7 | 12 | 8.9 | 8 | 8 | sat | unsat | 8 | OK |
| 90 % | 0.9 | 12 | 11.3 | 11 | 11 | sat | unsat | 11 | OK |

Float versus Fraction sweep (n = 1..12, levels 1 %..100 %): 0 discrepancies

Consistency with `repair_results.json` (zones and diagnosis, 24 cases): **OK**. Each case has activas_antes = 12, k in the JSON = the formula, a list of damaged neurons of length k, zone = 6k and duracion = 2·zona + 2.

| Seed | Level | k | zone (6k) | duracion ON_full | meets it |
|---|---|---|---|---|---|
| 31 | 50 % | 6 | 36 | 74 | yes |
| 31 | 70 % | 8 | 48 | 98 | yes |
| 31 | 90 % | 11 | 66 | 134 | yes |
| 47 | 50 % | 6 | 36 | 74 | yes |
| 47 | 70 % | 8 | 48 | 98 | yes |
| 47 | 90 % | 11 | 66 | 134 | yes |
| 59 | 50 % | 6 | 36 | 74 | yes |
| 59 | 70 % | 8 | 48 | 98 | yes |
| 59 | 90 % | 11 | 66 | 134 | yes |
| 71 | 50 % | 6 | 36 | 74 | yes |
| 71 | 70 % | 8 | 48 | 98 | yes |
| 71 | 90 % | 11 | 66 | 134 | yes |
| 83 | 50 % | 6 | 36 | 74 | yes |
| 83 | 70 % | 8 | 48 | 98 | yes |
| 83 | 90 % | 11 | 66 | 134 | yes |
| 97 | 50 % | 6 | 36 | 74 | yes |
| 97 | 70 % | 8 | 48 | 98 | yes |
| 97 | 90 % | 11 | 66 | 134 | yes |
| 109 | 50 % | 6 | 36 | 74 | yes |
| 109 | 70 % | 8 | 48 | 98 | yes |
| 109 | 90 % | 11 | 66 | 134 | yes |
| 127 | 50 % | 6 | 36 | 74 | yes |
| 127 | 70 % | 8 | 48 | 98 | yes |
| 127 | 90 % | 11 | 66 | 134 | yes |

**Verdict point 1 (k):** OK for 6, 8 and 11 with 50 %, 70 % and 90 %. The float versus Fraction sweep (no discrepancies for n = 1..12) does not affect these three levels.

## 2. Queue length

Code: `start_recovery` builds the queue as neurons + W1 paths + W2 paths (`sovereign_original/Sovereign_MLP_math_MVP.py:427-467`, queue at 458-460; in the `github/` structure the same file is at the root of the repo). The zone in `experimentos/reparacion_experimento.py:206-210` gives 1 neuron + INPUT_DIM=2 W1 paths + OUTPUT_DIM=3 W2 paths = 6 per neuron. The real class was called with the 24 real damaged zones (lists from `diagnostico_zona_por_defecto`).

| Seed | Level | k | Expected queue 6k | Real queue | `zona_tamano` JSON | Verdict |
|---|---|---|---|---|---|---|
| 31 | 50 % | 6 | 36 | 36 | 36 | OK |
| 31 | 70 % | 8 | 48 | 48 | 48 | OK |
| 31 | 90 % | 11 | 66 | 66 | 66 | OK |
| 47 | 50 % | 6 | 36 | 36 | 36 | OK |
| 47 | 70 % | 8 | 48 | 48 | 48 | OK |
| 47 | 90 % | 11 | 66 | 66 | 66 | OK |
| 59 | 50 % | 6 | 36 | 36 | 36 | OK |
| 59 | 70 % | 8 | 48 | 48 | 48 | OK |
| 59 | 90 % | 11 | 66 | 66 | 66 | OK |
| 71 | 50 % | 6 | 36 | 36 | 36 | OK |
| 71 | 70 % | 8 | 48 | 48 | 48 | OK |
| 71 | 90 % | 11 | 66 | 66 | 66 | OK |
| 83 | 50 % | 6 | 36 | 36 | 36 | OK |
| 83 | 70 % | 8 | 48 | 48 | 48 | OK |
| 83 | 90 % | 11 | 66 | 66 | 66 | OK |
| 97 | 50 % | 6 | 36 | 36 | 36 | OK |
| 97 | 70 % | 8 | 48 | 48 | 48 | OK |
| 97 | 90 % | 11 | 66 | 66 | 66 | OK |
| 109 | 50 % | 6 | 36 | 36 | 36 | OK |
| 109 | 70 % | 8 | 48 | 48 | 48 | OK |
| 109 | 90 % | 11 | 66 | 66 | 66 | OK |
| 127 | 50 % | 6 | 36 | 36 | 36 | OK |
| 127 | 70 % | 8 | 48 | 48 | 48 | OK |
| 127 | 90 % | 11 | 66 | 66 | 66 | OK |

**Verdict point 2 (queue):** OK. Queue of 36, 48 and 66 elements for k = 6, 8 and 11.

## 3. Duration versus completion cycle

Mechanism (read from the code):
- `start_recovery` sets `recovery_until = ciclo + max(2, int(duracion))` (`Sovereign_MLP_math_MVP.py:463`).
- `record_and_tick` calls `_recovery_step` only on even cycles, `if cycle % 2 == 0` (`Sovereign_MLP_math_MVP.py:310-313`): one queue element per tick.
- `_recovery_step` ends the repair when `cycle >= recovery_until` or when the queue runs out (`Sovereign_MLP_math_MVP.py:495-497`). `end_recovery_if_due` (line 499) cuts at `cycle > recovery_until`.
- With F = 600 (even), the ticks fall at F+2, F+4, ...: the m-th step occurs at F+2m, and the queue of L elements completes at F+2L.
- With duration 2L+2 there are L+1 ticks available: exactly 1 tick is left over.
- With duration 100 there are 50 ticks; a queue with L > 50 does not complete (`cola_incompleta_con_100_ciclos`).

Simulation: real `ThreeSovereigns`, 300 post-damage cycles with `record_and_tick` + `end_recovery_if_due` (same order as `run_arm`). The duration and the completion do not depend on the state of the network, only on the queue. Cross-checked with `fin_reparacion_ciclo` and `pasos_reparacion` of `repair_results.json`.

| Seed | k | L | ON_full duration | ON_full end sim | ON_full steps sim | ON100 end sim | ON100 steps sim | ON100 complete sim | ON100 end JSON | ON100 steps JSON | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 31 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 31 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 31 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 47 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 47 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 47 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 59 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 59 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 59 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 71 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 71 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 71 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 83 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 83 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 83 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 97 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 97 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 97 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 109 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 109 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 109 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |
| 127 · 50 % | 6 | 36 | 74 | 672 | 36 | 672 | 36 | True | 672 | 36 | OK |
| 127 · 70 % | 8 | 48 | 98 | 696 | 48 | 696 | 48 | True | 696 | 48 | OK |
| 127 · 90 % | 11 | 66 | 134 | 732 | 66 | 700 | 50 | False | 700 | 50 | OK |

**Verdict point 3 (duration):** duration = 2L+2 is enough to complete the queue in the 24 zones: the queue ends at F+2L = F+72, F+96 or F+132 depending on k, within the limit F+74, F+98 or F+134 (OK). Cross-check with the real JSON: OK. With duration 100 the queue of k = 11 (66 elements) is incomplete: it ends at F+100 with 50 of 66 steps; those of k = 6 and k = 8 do complete (end F+72 and F+96).

## 4. Determinism

The folders `experimentos/det_run1/` and `experimentos/det_run2/` are not present at the time of this verification (det_run1: no; det_run2: no). They are not regenerated or used here. The hashes of those runs are recorded in `experimentos/LOG_determinismo.txt`, which is the comparison source.

SHA-256 of the CSVs in `experimentos/resultados/` versus those recorded in the LOG (parsed from `LOG_determinismo.txt`):

| File | resultados/ (computed now) | resultados/ (LOG) | det_run1 (LOG) | det_run2 (LOG) | Verdict |
|---|---|---|---|---|---|
| acc100_por_ciclo.csv | `685e72cd88c2f2e0…` | `685e72cd88c2f2e0…` | `685e72cd88c2f2e0…` | `685e72cd88c2f2e0…` | EQUAL |
| pareado_ON_menos_OFF_por_semilla.csv | `ad7df2c6e6486fb6…` | `ad7df2c6e6486fb6…` | `ad7df2c6e6486fb6…` | `ad7df2c6e6486fb6…` | EQUAL |
| pareado_ON_menos_OFF_resumen.csv | `8f56d2eb97403373…` | `8f56d2eb97403373…` | `8f56d2eb97403373…` | `8f56d2eb97403373…` | EQUAL |
| resumen_nivel.csv | `5435c9d1c83e9fb6…` | `5435c9d1c83e9fb6…` | `5435c9d1c83e9fb6…` | `5435c9d1c83e9fb6…` | EQUAL |
| resumen_semilla_nivel.csv | `2d95afc3be5aae4a…` | `2d95afc3be5aae4a…` | `2d95afc3be5aae4a…` | `2d95afc3be5aae4a…` | EQUAL |
| series_ciclo.csv | `84c53aad198c619b…` | `84c53aad198c619b…` | `84c53aad198c619b…` | `84c53aad198c619b…` | EQUAL |

Log parsed reliably (6 CSVs present in the log): **yes**. CSV verdict: **OK**.

SHA-256 of `repair_results.json` in `resultados/`: `7fd7c32ebfaf8f7a…`; reference in the LOG: `7fd7c32ebfaf8f7a…`. It matches the LOG. The differences between JSON runs (only `tiempo_s`, per the LOG) are not rechecked here.

**Verdict point 4 (determinism):** CSVs OK; JSON OK: it matches the LOG reference.

## 5. Cross-check with the figures of 03

Reference (`notas/03_verificacion_matematica.md` §c, `notas/verif_mat/salida_consolidacion_03.txt`): k = 6/8/11; queue = 36/48/66; duration = 74/98/134; ON_full end = 672/696/732; ON100 completes 36 and 48 steps (end 672 and 696) and at 90 % completes 50 of 66 (end 700).

| Seed | Level | k | L | ON_full duration | ON_full end | ON100 steps | ON100 end | Verdict |
|---|---|---|---|---|---|---|---|---|
| 31 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 31 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 31 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 47 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 47 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 47 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 59 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 59 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 59 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 71 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 71 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 71 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 83 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 83 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 83 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 97 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 97 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 97 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 109 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 109 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 109 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |
| 127 | 50 % | 6 | 36 | 74 | 672 | 36 | 672 | OK |
| 127 | 70 % | 8 | 48 | 98 | 696 | 48 | 696 | OK |
| 127 | 90 % | 11 | 66 | 134 | 732 | 50 | 700 | OK |

**Cross-check verdict with 03:** OK in the 24 rows.

## 6. Path and code hygiene

Search for absolute user paths, personal email addresses and manual path imports in the script itself and in this output.

- Script: no hits.
- Output: no hits.
- Absolute paths (drive letter) in the script or output: none.
- Originals located at: `../../sovereign_original/Sovereign_MLP_math_MVP.py`.

**Hygiene verdict:** OK.

## Summary of verdicts

| Point | Verdict |
|---|---|
| 1. k = floor(nivel·12+0.5) = 6, 8, 11 | OK |
| 2. Queue of 6 per neuron (36, 48, 66) | OK |
| 3. Duration 2·queue+2 is enough to complete the queue | OK |
| 4. Determinism: CSVs in resultados/ = LOG and JSON = LOG reference | OK |
| 5. Figures of 03 (k, queue, duration, end, ON100 50/66) | OK |
| 6. No absolute paths or prohibited patterns (see section 6) | OK |
