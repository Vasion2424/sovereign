# Final statistics part · verification of 02b (TK-72B444035688)

- Script: `notas/verif_mat/largo_estadistica.py`. Reproduce from `notas/verif_mat/` with `py -3.13 -X utf8 -B largo_estadistica.py`.
- Full output: `notas/verif_mat/largo_estadistica_salida.txt`.
- Environment: Python 3.13.3, numpy 2.5.2, scipy 1.15.3. When scipy is imported, the version warning is silenced with a specific filter (`warnings.filterwarnings`), but the discrepancy remains: scipy 1.15.3 requires numpy <2.5.0 and the environment has numpy 2.5.2. The calculations do not depend on it; the maintainer should align the versions.
- Read-only on `experimentos/resultados_largo/` and `notas/02b_horizonte_largo.md`. Bootstrap: 10000 resamples, seed 20261213, percentile.

## 0. sha256 of the CSVs (step 0)

Start and end are identical: **yes, no changes**

| CSV | sha256 start | sha256 end |
|---|---|---|
| acc100_por_ciclo.csv | 28ce87191d53bdad31969a947aabf855be336f98e84a055f9d16bfb757875cae | 28ce87191d53bdad31969a947aabf855be336f98e84a055f9d16bfb757875cae |
| pareado_ON_menos_OFF_por_semilla.csv | 3774dc7ff00e4a8f8477d785f3bc28812e9e6a9b6eebcab3ffdf2da07961bc56 | 3774dc7ff00e4a8f8477d785f3bc28812e9e6a9b6eebcab3ffdf2da07961bc56 |
| pareado_ON_menos_OFF_resumen.csv | bc9447796811c6fc942c500dc19b6d54fb300ce6fd7ae45b89f1c5b83b8231e7 | bc9447796811c6fc942c500dc19b6d54fb300ce6fd7ae45b89f1c5b83b8231e7 |
| resumen_nivel.csv | 236fd45178b6dd409393043861d08d86cdc057b4f79568dc1ed86b29d3bd152c | 236fd45178b6dd409393043861d08d86cdc057b4f79568dc1ed86b29d3bd152c |
| resumen_semilla_nivel.csv | 2b75fd633ff3c0ff86596f9d390bb8c132bb4d41bdd5177ae0a0eb267a5c17fd | 2b75fd633ff3c0ff86596f9d390bb8c132bb4d41bdd5177ae0a0eb267a5c17fd |
| series_ciclo.csv | 450406c47a9d21e6241efa4d32df0e8431e932e3d09a10f66b3a67e27b6f2b6e | 450406c47a9d21e6241efa4d32df0e8431e932e3d09a10f66b3a67e27b6f2b6e |

## 1. Summary

- Figures verified: **479**. OK: **478**. Discrepancies: **1**.
- Discrepancies (document value vs CSV):
  - [S7 limitations] doc §7 'each point of acc100 is worth 0.01': doc `0.01` · recalculated `33.0 % multiples of 0.01; 100.0 % multiples of 1/300` · text tolerance

## 2. Verification by figure

Tolerances: acc100 ±0.00005 (4 decimals); percentages ±0.005 (2 decimals) or ±0.05 (1 decimal in means); cycles exact (cycles to 90 % in the per-seed table) or ±0.5 (means).

| section | figure | doc | recalculated | tolerance | status |
|---|---|---|---|---|---|
| S7 limitations | doc §7 'each point of acc100 is worth 0.01' | 0.01 | 33.0 % multiples of 0.01; 100.0 % multiples of 1/300 | text | DISCREPANCY |
| S3 per-seed table (doc) | 70% s31 OFF acc100 pre-damage | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s31 OFF acc100 final (cycle 1500) | 0.4367 | 0.436667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s31 OFF final recovery % | 102.34 | 102.343750 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s31 OFF cycles to 90 % | 561 | 561 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s31 OFF summary acc100_fin vs series[1500] | 0.436667 | 0.436667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s31 OFF summary recuperacion_pct vs recalc | 102.344 | 102.343750 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s31 OFF summary ciclos_hasta_90 vs recalc | 561 | 561 | exact | OK |
| S3 per-seed table (doc) | 70% s31 ON100 acc100 pre-damage | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s31 ON100 acc100 final (cycle 1500) | 0.44 | 0.440000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s31 ON100 final recovery % | 103.13 | 103.125000 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s31 ON100 cycles to 90 % | 583 | 583 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s31 ON100 summary acc100_fin vs series[1500] | 0.44 | 0.440000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s31 ON100 summary recuperacion_pct vs recalc | 103.125 | 103.125000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s31 ON100 summary ciclos_hasta_90 vs recalc | 583 | 583 | exact | OK |
| S3 per-seed table (doc) | 70% s31 ON_full acc100 pre-damage | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s31 ON_full acc100 final (cycle 1500) | 0.44 | 0.440000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s31 ON_full final recovery % | 103.13 | 103.125000 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s31 ON_full cycles to 90 % | 583 | 583 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s31 ON_full summary acc100_fin vs series[1500] | 0.44 | 0.440000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s31 ON_full summary recuperacion_pct vs recalc | 103.125 | 103.125000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s31 ON_full summary ciclos_hasta_90 vs recalc | 583 | 583 | exact | OK |
| S3 per-seed table (doc) | 70% s47 OFF acc100 pre-damage | 0.3767 | 0.376667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s47 OFF acc100 final (cycle 1500) | 0.3833 | 0.383333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s47 OFF final recovery % | 101.77 | 101.769912 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s47 OFF cycles to 90 % | 277 | 277 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s47 OFF summary acc100_fin vs series[1500] | 0.383333 | 0.383333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s47 OFF summary recuperacion_pct vs recalc | 101.77 | 101.769912 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s47 OFF summary ciclos_hasta_90 vs recalc | 277 | 277 | exact | OK |
| S3 per-seed table (doc) | 70% s47 ON100 acc100 pre-damage | 0.3767 | 0.376667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s47 ON100 acc100 final (cycle 1500) | 0.4 | 0.400000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s47 ON100 final recovery % | 106.19 | 106.194690 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s47 ON100 cycles to 90 % | 183 | 183 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s47 ON100 summary acc100_fin vs series[1500] | 0.4 | 0.400000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s47 ON100 summary recuperacion_pct vs recalc | 106.195 | 106.194690 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s47 ON100 summary ciclos_hasta_90 vs recalc | 183 | 183 | exact | OK |
| S3 per-seed table (doc) | 70% s47 ON_full acc100 pre-damage | 0.3767 | 0.376667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s47 ON_full acc100 final (cycle 1500) | 0.4 | 0.400000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s47 ON_full final recovery % | 106.19 | 106.194690 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s47 ON_full cycles to 90 % | 183 | 183 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s47 ON_full summary acc100_fin vs series[1500] | 0.4 | 0.400000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s47 ON_full summary recuperacion_pct vs recalc | 106.195 | 106.194690 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s47 ON_full summary ciclos_hasta_90 vs recalc | 183 | 183 | exact | OK |
| S3 per-seed table (doc) | 70% s59 OFF acc100 pre-damage | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s59 OFF acc100 final (cycle 1500) | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s59 OFF final recovery % | 112.28 | 112.280702 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s59 OFF cycles to 90 % | 33 | 33 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s59 OFF summary acc100_fin vs series[1500] | 0.426667 | 0.426667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s59 OFF summary recuperacion_pct vs recalc | 112.281 | 112.280702 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s59 OFF summary ciclos_hasta_90 vs recalc | 33 | 33 | exact | OK |
| S3 per-seed table (doc) | 70% s59 ON100 acc100 pre-damage | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s59 ON100 acc100 final (cycle 1500) | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s59 ON100 final recovery % | 109.65 | 109.649123 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s59 ON100 cycles to 90 % | 33 | 33 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s59 ON100 summary acc100_fin vs series[1500] | 0.416667 | 0.416667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s59 ON100 summary recuperacion_pct vs recalc | 109.649 | 109.649123 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s59 ON100 summary ciclos_hasta_90 vs recalc | 33 | 33 | exact | OK |
| S3 per-seed table (doc) | 70% s59 ON_full acc100 pre-damage | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s59 ON_full acc100 final (cycle 1500) | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s59 ON_full final recovery % | 109.65 | 109.649123 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s59 ON_full cycles to 90 % | 33 | 33 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s59 ON_full summary acc100_fin vs series[1500] | 0.416667 | 0.416667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s59 ON_full summary recuperacion_pct vs recalc | 109.649 | 109.649123 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s59 ON_full summary ciclos_hasta_90 vs recalc | 33 | 33 | exact | OK |
| S3 per-seed table (doc) | 70% s71 OFF acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s71 OFF acc100 final (cycle 1500) | 0.51 | 0.510000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s71 OFF final recovery % | 106.99 | 106.993007 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s71 OFF cycles to 90 % | 254 | 254 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s71 OFF summary acc100_fin vs series[1500] | 0.51 | 0.510000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s71 OFF summary recuperacion_pct vs recalc | 106.993 | 106.993007 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s71 OFF summary ciclos_hasta_90 vs recalc | 254 | 254 | exact | OK |
| S3 per-seed table (doc) | 70% s71 ON100 acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s71 ON100 acc100 final (cycle 1500) | 0.5133 | 0.513333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s71 ON100 final recovery % | 107.69 | 107.692308 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s71 ON100 cycles to 90 % | 240 | 240 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s71 ON100 summary acc100_fin vs series[1500] | 0.513333 | 0.513333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s71 ON100 summary recuperacion_pct vs recalc | 107.692 | 107.692308 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s71 ON100 summary ciclos_hasta_90 vs recalc | 240 | 240 | exact | OK |
| S3 per-seed table (doc) | 70% s71 ON_full acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s71 ON_full acc100 final (cycle 1500) | 0.5133 | 0.513333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s71 ON_full final recovery % | 107.69 | 107.692308 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s71 ON_full cycles to 90 % | 240 | 240 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s71 ON_full summary acc100_fin vs series[1500] | 0.513333 | 0.513333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s71 ON_full summary recuperacion_pct vs recalc | 107.692 | 107.692308 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s71 ON_full summary ciclos_hasta_90 vs recalc | 240 | 240 | exact | OK |
| S3 per-seed table (doc) | 70% s83 OFF acc100 pre-damage | 0.5867 | 0.586667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s83 OFF acc100 final (cycle 1500) | 0.5033 | 0.503333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s83 OFF final recovery % | 85.8 | 85.795455 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s83 OFF cycles to 90 % | 520 | 520 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s83 OFF summary acc100_fin vs series[1500] | 0.503333 | 0.503333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s83 OFF summary recuperacion_pct vs recalc | 85.7955 | 85.795455 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s83 OFF summary ciclos_hasta_90 vs recalc | 520 | 520 | exact | OK |
| S3 per-seed table (doc) | 70% s83 ON100 acc100 pre-damage | 0.5867 | 0.586667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s83 ON100 acc100 final (cycle 1500) | 0.53 | 0.530000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s83 ON100 final recovery % | 90.34 | 90.340909 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s83 ON100 cycles to 90 % | 640 | 640 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s83 ON100 summary acc100_fin vs series[1500] | 0.53 | 0.530000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s83 ON100 summary recuperacion_pct vs recalc | 90.3409 | 90.340909 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s83 ON100 summary ciclos_hasta_90 vs recalc | 640 | 640 | exact | OK |
| S3 per-seed table (doc) | 70% s83 ON_full acc100 pre-damage | 0.5867 | 0.586667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s83 ON_full acc100 final (cycle 1500) | 0.53 | 0.530000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s83 ON_full final recovery % | 90.34 | 90.340909 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s83 ON_full cycles to 90 % | 640 | 640 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s83 ON_full summary acc100_fin vs series[1500] | 0.53 | 0.530000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s83 ON_full summary recuperacion_pct vs recalc | 90.3409 | 90.340909 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s83 ON_full summary ciclos_hasta_90 vs recalc | 640 | 640 | exact | OK |
| S3 per-seed table (doc) | 70% s97 OFF acc100 pre-damage | 0.49 | 0.490000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s97 OFF acc100 final (cycle 1500) | 0.4633 | 0.463333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s97 OFF final recovery % | 94.56 | 94.557823 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s97 OFF cycles to 90 % | 584 | 584 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s97 OFF summary acc100_fin vs series[1500] | 0.463333 | 0.463333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s97 OFF summary recuperacion_pct vs recalc | 94.5578 | 94.557823 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s97 OFF summary ciclos_hasta_90 vs recalc | 584 | 584 | exact | OK |
| S3 per-seed table (doc) | 70% s97 ON100 acc100 pre-damage | 0.49 | 0.490000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s97 ON100 acc100 final (cycle 1500) | 0.51 | 0.510000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s97 ON100 final recovery % | 104.08 | 104.081633 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s97 ON100 cycles to 90 % | 371 | 371 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s97 ON100 summary acc100_fin vs series[1500] | 0.51 | 0.510000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s97 ON100 summary recuperacion_pct vs recalc | 104.082 | 104.081633 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s97 ON100 summary ciclos_hasta_90 vs recalc | 371 | 371 | exact | OK |
| S3 per-seed table (doc) | 70% s97 ON_full acc100 pre-damage | 0.49 | 0.490000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s97 ON_full acc100 final (cycle 1500) | 0.51 | 0.510000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s97 ON_full final recovery % | 104.08 | 104.081633 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s97 ON_full cycles to 90 % | 371 | 371 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s97 ON_full summary acc100_fin vs series[1500] | 0.51 | 0.510000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s97 ON_full summary recuperacion_pct vs recalc | 104.082 | 104.081633 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s97 ON_full summary ciclos_hasta_90 vs recalc | 371 | 371 | exact | OK |
| S3 per-seed table (doc) | 70% s109 OFF acc100 pre-damage | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s109 OFF acc100 final (cycle 1500) | 0.3967 | 0.396667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s109 OFF final recovery % | 95.2 | 95.200000 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s109 OFF cycles to 90 % | 259 | 259 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s109 OFF summary acc100_fin vs series[1500] | 0.396667 | 0.396667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s109 OFF summary recuperacion_pct vs recalc | 95.2 | 95.200000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s109 OFF summary ciclos_hasta_90 vs recalc | 259 | 259 | exact | OK |
| S3 per-seed table (doc) | 70% s109 ON100 acc100 pre-damage | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s109 ON100 acc100 final (cycle 1500) | 0.4867 | 0.486667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s109 ON100 final recovery % | 116.8 | 116.800000 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s109 ON100 cycles to 90 % | 183 | 183 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s109 ON100 summary acc100_fin vs series[1500] | 0.486667 | 0.486667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s109 ON100 summary recuperacion_pct vs recalc | 116.8 | 116.800000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s109 ON100 summary ciclos_hasta_90 vs recalc | 183 | 183 | exact | OK |
| S3 per-seed table (doc) | 70% s109 ON_full acc100 pre-damage | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s109 ON_full acc100 final (cycle 1500) | 0.4867 | 0.486667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s109 ON_full final recovery % | 116.8 | 116.800000 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s109 ON_full cycles to 90 % | 183 | 183 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s109 ON_full summary acc100_fin vs series[1500] | 0.486667 | 0.486667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s109 ON_full summary recuperacion_pct vs recalc | 116.8 | 116.800000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s109 ON_full summary ciclos_hasta_90 vs recalc | 183 | 183 | exact | OK |
| S3 per-seed table (doc) | 70% s127 OFF acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s127 OFF acc100 final (cycle 1500) | 0.46 | 0.460000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s127 OFF final recovery % | 96.5 | 96.503497 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s127 OFF cycles to 90 % | 659 | 659 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s127 OFF summary acc100_fin vs series[1500] | 0.46 | 0.460000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s127 OFF summary recuperacion_pct vs recalc | 96.5035 | 96.503497 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s127 OFF summary ciclos_hasta_90 vs recalc | 659 | 659 | exact | OK |
| S3 per-seed table (doc) | 70% s127 ON100 acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s127 ON100 acc100 final (cycle 1500) | 0.4867 | 0.486667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s127 ON100 final recovery % | 102.1 | 102.097902 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s127 ON100 cycles to 90 % | 207 | 207 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s127 ON100 summary acc100_fin vs series[1500] | 0.486667 | 0.486667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s127 ON100 summary recuperacion_pct vs recalc | 102.098 | 102.097902 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s127 ON100 summary ciclos_hasta_90 vs recalc | 207 | 207 | exact | OK |
| S3 per-seed table (doc) | 70% s127 ON_full acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s127 ON_full acc100 final (cycle 1500) | 0.4867 | 0.486667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 70% s127 ON_full final recovery % | 102.1 | 102.097902 | ±0.005 | OK |
| S3 per-seed table (doc) | 70% s127 ON_full cycles to 90 % | 207 | 207 | exact | OK |
| S3 internal CSV (summary vs series) | 70% s127 ON_full summary acc100_fin vs series[1500] | 0.486667 | 0.486667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s127 ON_full summary recuperacion_pct vs recalc | 102.098 | 102.097902 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 70% s127 ON_full summary ciclos_hasta_90 vs recalc | 207 | 207 | exact | OK |
| S3 per-seed table (doc) | 90% s31 OFF acc100 pre-damage | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s31 OFF acc100 final (cycle 1500) | 0.4833 | 0.483333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s31 OFF final recovery % | 113.28 | 113.281250 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s31 OFF cycles to 90 % | 671 | 671 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s31 OFF summary acc100_fin vs series[1500] | 0.483333 | 0.483333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s31 OFF summary recuperacion_pct vs recalc | 113.281 | 113.281250 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s31 OFF summary ciclos_hasta_90 vs recalc | 671 | 671 | exact | OK |
| S3 per-seed table (doc) | 90% s31 ON100 acc100 pre-damage | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s31 ON100 acc100 final (cycle 1500) | 0.5433 | 0.543333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s31 ON100 final recovery % | 127.34 | 127.343750 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s31 ON100 cycles to 90 % | 586 | 586 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s31 ON100 summary acc100_fin vs series[1500] | 0.543333 | 0.543333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s31 ON100 summary recuperacion_pct vs recalc | 127.344 | 127.343750 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s31 ON100 summary ciclos_hasta_90 vs recalc | 586 | 586 | exact | OK |
| S3 per-seed table (doc) | 90% s31 ON_full acc100 pre-damage | 0.4267 | 0.426667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s31 ON_full acc100 final (cycle 1500) | 0.6267 | 0.626667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s31 ON_full final recovery % | 146.88 | 146.875000 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s31 ON_full cycles to 90 % | 477 | 477 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s31 ON_full summary acc100_fin vs series[1500] | 0.626667 | 0.626667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s31 ON_full summary recuperacion_pct vs recalc | 146.875 | 146.875000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s31 ON_full summary ciclos_hasta_90 vs recalc | 477 | 477 | exact | OK |
| S3 per-seed table (doc) | 90% s47 OFF acc100 pre-damage | 0.3767 | 0.376667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s47 OFF acc100 final (cycle 1500) | 0.43 | 0.430000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s47 OFF final recovery % | 114.16 | 114.159292 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s47 OFF cycles to 90 % | 701 | 701 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s47 OFF summary acc100_fin vs series[1500] | 0.43 | 0.430000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s47 OFF summary recuperacion_pct vs recalc | 114.159 | 114.159292 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s47 OFF summary ciclos_hasta_90 vs recalc | 701 | 701 | exact | OK |
| S3 per-seed table (doc) | 90% s47 ON100 acc100 pre-damage | 0.3767 | 0.376667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s47 ON100 acc100 final (cycle 1500) | 0.55 | 0.550000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s47 ON100 final recovery % | 146.02 | 146.017699 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s47 ON100 cycles to 90 % | 365 | 365 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s47 ON100 summary acc100_fin vs series[1500] | 0.55 | 0.550000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s47 ON100 summary recuperacion_pct vs recalc | 146.018 | 146.017699 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s47 ON100 summary ciclos_hasta_90 vs recalc | 365 | 365 | exact | OK |
| S3 per-seed table (doc) | 90% s47 ON_full acc100 pre-damage | 0.3767 | 0.376667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s47 ON_full acc100 final (cycle 1500) | 0.58 | 0.580000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s47 ON_full final recovery % | 153.98 | 153.982301 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s47 ON_full cycles to 90 % | 301 | 301 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s47 ON_full summary acc100_fin vs series[1500] | 0.58 | 0.580000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s47 ON_full summary recuperacion_pct vs recalc | 153.982 | 153.982301 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s47 ON_full summary ciclos_hasta_90 vs recalc | 301 | 301 | exact | OK |
| S3 per-seed table (doc) | 90% s59 OFF acc100 pre-damage | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s59 OFF acc100 final (cycle 1500) | 0.2867 | 0.286667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s59 OFF final recovery % | 75.44 | 75.438596 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s59 OFF cycles to 90 % | 1110 | 1110 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s59 OFF summary acc100_fin vs series[1500] | 0.286667 | 0.286667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s59 OFF summary recuperacion_pct vs recalc | 75.4386 | 75.438596 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s59 OFF summary ciclos_hasta_90 vs recalc | 1110 | 1110 | exact | OK |
| S3 per-seed table (doc) | 90% s59 ON100 acc100 pre-damage | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s59 ON100 acc100 final (cycle 1500) | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s59 ON100 final recovery % | 100 | 100.000000 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s59 ON100 cycles to 90 % | 583 | 583 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s59 ON100 summary acc100_fin vs series[1500] | 0.38 | 0.380000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s59 ON100 summary recuperacion_pct vs recalc | 100 | 100.000000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s59 ON100 summary ciclos_hasta_90 vs recalc | 583 | 583 | exact | OK |
| S3 per-seed table (doc) | 90% s59 ON_full acc100 pre-damage | 0.38 | 0.380000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s59 ON_full acc100 final (cycle 1500) | 0.4333 | 0.433333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s59 ON_full final recovery % | 114.04 | 114.035088 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s59 ON_full cycles to 90 % | 535 | 535 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s59 ON_full summary acc100_fin vs series[1500] | 0.433333 | 0.433333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s59 ON_full summary recuperacion_pct vs recalc | 114.035 | 114.035088 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s59 ON_full summary ciclos_hasta_90 vs recalc | 535 | 535 | exact | OK |
| S3 per-seed table (doc) | 90% s71 OFF acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s71 OFF acc100 final (cycle 1500) | 0.5 | 0.500000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s71 OFF final recovery % | 104.9 | 104.895105 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s71 OFF cycles to 90 % | 844 | 844 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s71 OFF summary acc100_fin vs series[1500] | 0.5 | 0.500000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s71 OFF summary recuperacion_pct vs recalc | 104.895 | 104.895105 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s71 OFF summary ciclos_hasta_90 vs recalc | 844 | 844 | exact | OK |
| S3 per-seed table (doc) | 90% s71 ON100 acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s71 ON100 acc100 final (cycle 1500) | 0.4233 | 0.423333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s71 ON100 final recovery % | 88.81 | 88.811189 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s71 ON100 cycles to 90 % | 486 | 486 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s71 ON100 summary acc100_fin vs series[1500] | 0.423333 | 0.423333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s71 ON100 summary recuperacion_pct vs recalc | 88.8112 | 88.811189 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s71 ON100 summary ciclos_hasta_90 vs recalc | 486 | 486 | exact | OK |
| S3 per-seed table (doc) | 90% s71 ON_full acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s71 ON_full acc100 final (cycle 1500) | 0.5733 | 0.573333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s71 ON_full final recovery % | 120.28 | 120.279720 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s71 ON_full cycles to 90 % | 418 | 418 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s71 ON_full summary acc100_fin vs series[1500] | 0.573333 | 0.573333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s71 ON_full summary recuperacion_pct vs recalc | 120.28 | 120.279720 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s71 ON_full summary ciclos_hasta_90 vs recalc | 418 | 418 | exact | OK |
| S3 per-seed table (doc) | 90% s83 OFF acc100 pre-damage | 0.5867 | 0.586667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s83 OFF acc100 final (cycle 1500) | 0.4467 | 0.446667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s83 OFF final recovery % | 76.14 | 76.136364 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s83 OFF cycles to 90 % | not reached | not reached | exact | OK |
| S3 internal CSV (summary vs series) | 90% s83 OFF summary acc100_fin vs series[1500] | 0.446667 | 0.446667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s83 OFF summary recuperacion_pct vs recalc | 76.1364 | 76.136364 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s83 OFF summary ciclos_hasta_90 vs recalc | not reached | not reached | exact | OK |
| S3 per-seed table (doc) | 90% s83 ON100 acc100 pre-damage | 0.5867 | 0.586667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s83 ON100 acc100 final (cycle 1500) | 0.4133 | 0.413333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s83 ON100 final recovery % | 70.45 | 70.454545 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s83 ON100 cycles to 90 % | 828 | 828 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s83 ON100 summary acc100_fin vs series[1500] | 0.413333 | 0.413333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s83 ON100 summary recuperacion_pct vs recalc | 70.4545 | 70.454545 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s83 ON100 summary ciclos_hasta_90 vs recalc | 828 | 828 | exact | OK |
| S3 per-seed table (doc) | 90% s83 ON_full acc100 pre-damage | 0.5867 | 0.586667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s83 ON_full acc100 final (cycle 1500) | 0.56 | 0.560000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s83 ON_full final recovery % | 95.45 | 95.454545 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s83 ON_full cycles to 90 % | 453 | 453 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s83 ON_full summary acc100_fin vs series[1500] | 0.56 | 0.560000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s83 ON_full summary recuperacion_pct vs recalc | 95.4545 | 95.454545 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s83 ON_full summary ciclos_hasta_90 vs recalc | 453 | 453 | exact | OK |
| S3 per-seed table (doc) | 90% s97 OFF acc100 pre-damage | 0.49 | 0.490000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s97 OFF acc100 final (cycle 1500) | 0.5233 | 0.523333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s97 OFF final recovery % | 106.8 | 106.802721 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s97 OFF cycles to 90 % | 737 | 737 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s97 OFF summary acc100_fin vs series[1500] | 0.523333 | 0.523333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s97 OFF summary recuperacion_pct vs recalc | 106.803 | 106.802721 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s97 OFF summary ciclos_hasta_90 vs recalc | 737 | 737 | exact | OK |
| S3 per-seed table (doc) | 90% s97 ON100 acc100 pre-damage | 0.49 | 0.490000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s97 ON100 acc100 final (cycle 1500) | 0.5367 | 0.536667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s97 ON100 final recovery % | 109.52 | 109.523810 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s97 ON100 cycles to 90 % | 403 | 403 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s97 ON100 summary acc100_fin vs series[1500] | 0.536667 | 0.536667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s97 ON100 summary recuperacion_pct vs recalc | 109.524 | 109.523810 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s97 ON100 summary ciclos_hasta_90 vs recalc | 403 | 403 | exact | OK |
| S3 per-seed table (doc) | 90% s97 ON_full acc100 pre-damage | 0.49 | 0.490000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s97 ON_full acc100 final (cycle 1500) | 0.5433 | 0.543333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s97 ON_full final recovery % | 110.88 | 110.884354 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s97 ON_full cycles to 90 % | 387 | 387 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s97 ON_full summary acc100_fin vs series[1500] | 0.543333 | 0.543333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s97 ON_full summary recuperacion_pct vs recalc | 110.884 | 110.884354 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s97 ON_full summary ciclos_hasta_90 vs recalc | 387 | 387 | exact | OK |
| S3 per-seed table (doc) | 90% s109 OFF acc100 pre-damage | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s109 OFF acc100 final (cycle 1500) | 0.4133 | 0.413333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s109 OFF final recovery % | 99.2 | 99.200000 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s109 OFF cycles to 90 % | 902 | 902 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s109 OFF summary acc100_fin vs series[1500] | 0.413333 | 0.413333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s109 OFF summary recuperacion_pct vs recalc | 99.2 | 99.200000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s109 OFF summary ciclos_hasta_90 vs recalc | 902 | 902 | exact | OK |
| S3 per-seed table (doc) | 90% s109 ON100 acc100 pre-damage | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s109 ON100 acc100 final (cycle 1500) | 0.5033 | 0.503333 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s109 ON100 final recovery % | 120.8 | 120.800000 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s109 ON100 cycles to 90 % | 745 | 745 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s109 ON100 summary acc100_fin vs series[1500] | 0.503333 | 0.503333 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s109 ON100 summary recuperacion_pct vs recalc | 120.8 | 120.800000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s109 ON100 summary ciclos_hasta_90 vs recalc | 745 | 745 | exact | OK |
| S3 per-seed table (doc) | 90% s109 ON_full acc100 pre-damage | 0.4167 | 0.416667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s109 ON_full acc100 final (cycle 1500) | 0.5 | 0.500000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s109 ON_full final recovery % | 120 | 120.000000 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s109 ON_full cycles to 90 % | 672 | 672 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s109 ON_full summary acc100_fin vs series[1500] | 0.5 | 0.500000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s109 ON_full summary recuperacion_pct vs recalc | 120 | 120.000000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s109 ON_full summary ciclos_hasta_90 vs recalc | 672 | 672 | exact | OK |
| S3 per-seed table (doc) | 90% s127 OFF acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s127 OFF acc100 final (cycle 1500) | 0.46 | 0.460000 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s127 OFF final recovery % | 96.5 | 96.503497 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s127 OFF cycles to 90 % | 979 | 979 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s127 OFF summary acc100_fin vs series[1500] | 0.46 | 0.460000 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s127 OFF summary recuperacion_pct vs recalc | 96.5035 | 96.503497 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s127 OFF summary ciclos_hasta_90 vs recalc | 979 | 979 | exact | OK |
| S3 per-seed table (doc) | 90% s127 ON100 acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s127 ON100 acc100 final (cycle 1500) | 0.4667 | 0.466667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s127 ON100 final recovery % | 97.9 | 97.902098 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s127 ON100 cycles to 90 % | 868 | 868 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s127 ON100 summary acc100_fin vs series[1500] | 0.466667 | 0.466667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s127 ON100 summary recuperacion_pct vs recalc | 97.9021 | 97.902098 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s127 ON100 summary ciclos_hasta_90 vs recalc | 868 | 868 | exact | OK |
| S3 per-seed table (doc) | 90% s127 ON_full acc100 pre-damage | 0.4767 | 0.476667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s127 ON_full acc100 final (cycle 1500) | 0.5467 | 0.546667 | ±5e-05 | OK |
| S3 per-seed table (doc) | 90% s127 ON_full final recovery % | 114.69 | 114.685315 | ±0.005 | OK |
| S3 per-seed table (doc) | 90% s127 ON_full cycles to 90 % | 591 | 591 | exact | OK |
| S3 internal CSV (summary vs series) | 90% s127 ON_full summary acc100_fin vs series[1500] | 0.546667 | 0.546667 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s127 ON_full summary recuperacion_pct vs recalc | 114.685 | 114.685315 | ±1e-06 | OK |
| S3 internal CSV (summary vs series) | 90% s127 ON_full summary ciclos_hasta_90 vs recalc | 591 | 591 | exact | OK |
| S3 means ± SD (ddof=1) | 70% OFF final recovery mean | 99.4 | 99.430518 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 70% OFF final recovery SD (ddof=1) | 8.2 | 8.214978 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 70% OFF acc100 final mean | 0.4475 | 0.447500 | ±5e-05 | OK |
| S3 means ± SD (ddof=1) | 70% OFF reaches 90 % (n with cycle) | 8/8 | 8/8 |  | OK |
| S3 means ± SD (ddof=1) | 70% OFF cycles to 90 % mean | 393 | 393.375000 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 70% OFF cycles to 90 % SD (ddof=1) | 218 | 217.755392 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 70% ON100 final recovery mean | 105 | 104.997696 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 70% ON100 final recovery SD (ddof=1) | 7.5 | 7.532788 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 70% ON100 acc100 final mean | 0.4729 | 0.472917 | ±5e-05 | OK |
| S3 means ± SD (ddof=1) | 70% ON100 reaches 90 % (n with cycle) | 8/8 | 8/8 |  | OK |
| S3 means ± SD (ddof=1) | 70% ON100 cycles to 90 % mean | 305 | 305.000000 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 70% ON100 cycles to 90 % SD (ddof=1) | 211 | 210.931946 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 70% ON_full final recovery mean | 105 | 104.997696 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 70% ON_full final recovery SD (ddof=1) | 7.5 | 7.532788 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 70% ON_full acc100 final mean | 0.4729 | 0.472917 | ±5e-05 | OK |
| S3 means ± SD (ddof=1) | 70% ON_full reaches 90 % (n with cycle) | 8/8 | 8/8 |  | OK |
| S3 means ± SD (ddof=1) | 70% ON_full cycles to 90 % mean | 305 | 305.000000 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 70% ON_full cycles to 90 % SD (ddof=1) | 211 | 210.931946 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 90% OFF final recovery mean | 98.3 | 98.302103 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 90% OFF final recovery SD (ddof=1) | 15.2 | 15.164124 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 90% OFF acc100 final mean | 0.4429 | 0.442917 | ±5e-05 | OK |
| S3 means ± SD (ddof=1) | 90% OFF reaches 90 % (n with cycle) | 7/8 | 7/8 |  | OK |
| S3 means ± SD (ddof=1) | 90% OFF cycles to 90 % mean | 849 | 849.142857 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 90% OFF cycles to 90 % SD (ddof=1) | 160 | 160.201361 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 90% ON100 final recovery mean | 107.6 | 107.606636 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 90% ON100 final recovery SD (ddof=1) | 23.7 | 23.689327 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 90% ON100 acc100 final mean | 0.4771 | 0.477083 | ±5e-05 | OK |
| S3 means ± SD (ddof=1) | 90% ON100 reaches 90 % (n with cycle) | 8/8 | 8/8 |  | OK |
| S3 means ± SD (ddof=1) | 90% ON100 cycles to 90 % mean | 608 | 608.000000 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 90% ON100 cycles to 90 % SD (ddof=1) | 190 | 189.674910 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 90% ON_full final recovery mean | 122 | 122.024540 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 90% ON_full final recovery SD (ddof=1) | 19.2 | 19.249308 | ±0.05 | OK |
| S3 means ± SD (ddof=1) | 90% ON_full acc100 final mean | 0.5454 | 0.545417 | ±5e-05 | OK |
| S3 means ± SD (ddof=1) | 90% ON_full reaches 90 % (n with cycle) | 8/8 | 8/8 |  | OK |
| S3 means ± SD (ddof=1) | 90% ON_full cycles to 90 % mean | 479 | 479.250000 | ±0.5 | OK |
| S3 means ± SD (ddof=1) | 90% ON_full cycles to 90 % SD (ddof=1) | 118 | 118.005750 | ±0.5 | OK |
| S5 paired differences (doc) | 70% ON100-OFF final recovery mean (pp) | 5.57 | 5.567178 | ±0.005 | OK |
| S5 paired differences (doc) | 70% ON100-OFF final recovery SD (pp, ddof=1) | 7.45 | 7.453446 | ±0.005 | OK |
| S5 paired differences (doc) | 70% ON100-OFF final recovery signs per seed (order 31..127) | + + - + + + + + | + + - + + + + + |  | OK |
| S5 paired differences (doc) | 70% ON_full-OFF final recovery mean (pp) | 5.57 | 5.567178 | ±0.005 | OK |
| S5 paired differences (doc) | 70% ON_full-OFF final recovery SD (pp, ddof=1) | 7.45 | 7.453446 | ±0.005 | OK |
| S5 paired differences (doc) | 70% ON_full-OFF final recovery signs per seed (order 31..127) | + + - + + + + + | + + - + + + + + |  | OK |
| S5 paired differences (doc) | 90% ON100-OFF final recovery mean (pp) | 9.3 | 9.304533 | ±0.005 | OK |
| S5 paired differences (doc) | 90% ON100-OFF final recovery SD (pp, ddof=1) | 16.43 | 16.432875 | ±0.005 | OK |
| S5 paired differences (doc) | 90% ON100-OFF final recovery signs per seed (order 31..127) | + + + - - + + + | + + + - - + + + |  | OK |
| S5 paired differences (doc) | 90% ON_full-OFF final recovery mean (pp) | 23.72 | 23.722437 | ±0.005 | OK |
| S5 paired differences (doc) | 90% ON_full-OFF final recovery SD (pp, ddof=1) | 12.49 | 12.488999 | ±0.005 | OK |
| S5 paired differences (doc) | 90% ON_full-OFF final recovery signs per seed (order 31..127) | + + + + + + + + | + + + + + + + + |  | OK |
| S5 cycles to 90 % (paired, doc §5) | 70% ON100-OFF cycles to 90 % mean (n=8) | -88 | -88.375000 | ±0.5 | OK |
| S5 cycles to 90 % (paired, doc §5) | 70% ON100-OFF cycles: signs per seed | + - 0 - + - - - | + - 0 - + - - - |  | OK |
| S5 cycles to 90 % (paired, doc §5) | 90% ON100-OFF cycles to 90 % mean (n=7) | -273 | -272.571429 | ±0.5 | OK |
| S5 cycles to 90 % (paired, doc §5) | 90% ON_full-OFF cycles to 90 % mean (n=7) | -366 | -366.142857 | ±0.5 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s31 recuperacion_pct (per-seed csv) | 0.78125 | 0.781250 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s47 recuperacion_pct (per-seed csv) | 4.42478 | 4.424779 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s59 recuperacion_pct (per-seed csv) | -2.63158 | -2.631579 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s71 recuperacion_pct (per-seed csv) | 0.699301 | 0.699301 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s83 recuperacion_pct (per-seed csv) | 4.54545 | 4.545455 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s97 recuperacion_pct (per-seed csv) | 9.52381 | 9.523810 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s109 recuperacion_pct (per-seed csv) | 21.6 | 21.600000 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF s127 recuperacion_pct (per-seed csv) | 5.59441 | 5.594406 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s31 recuperacion_pct (per-seed csv) | 0.78125 | 0.781250 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s47 recuperacion_pct (per-seed csv) | 4.42478 | 4.424779 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s59 recuperacion_pct (per-seed csv) | -2.63158 | -2.631579 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s71 recuperacion_pct (per-seed csv) | 0.699301 | 0.699301 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s83 recuperacion_pct (per-seed csv) | 4.54545 | 4.545455 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s97 recuperacion_pct (per-seed csv) | 9.52381 | 9.523810 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s109 recuperacion_pct (per-seed csv) | 21.6 | 21.600000 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF s127 recuperacion_pct (per-seed csv) | 5.59441 | 5.594406 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s31 recuperacion_pct (per-seed csv) | 14.0625 | 14.062500 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s47 recuperacion_pct (per-seed csv) | 31.8584 | 31.858407 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s59 recuperacion_pct (per-seed csv) | 24.5614 | 24.561404 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s71 recuperacion_pct (per-seed csv) | -16.0839 | -16.083916 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s83 recuperacion_pct (per-seed csv) | -5.68182 | -5.681818 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s97 recuperacion_pct (per-seed csv) | 2.72109 | 2.721088 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s109 recuperacion_pct (per-seed csv) | 21.6 | 21.600000 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF s127 recuperacion_pct (per-seed csv) | 1.3986 | 1.398601 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s31 recuperacion_pct (per-seed csv) | 33.5937 | 33.593750 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s47 recuperacion_pct (per-seed csv) | 39.823 | 39.823009 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s59 recuperacion_pct (per-seed csv) | 38.5965 | 38.596491 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s71 recuperacion_pct (per-seed csv) | 15.3846 | 15.384615 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s83 recuperacion_pct (per-seed csv) | 19.3182 | 19.318182 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s97 recuperacion_pct (per-seed csv) | 4.08163 | 4.081633 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s109 recuperacion_pct (per-seed csv) | 20.8 | 20.800000 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF s127 recuperacion_pct (per-seed csv) | 18.1818 | 18.181818 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF recup (csv summary) mean_diff | 5.56718 | 5.567178 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF recup (csv summary) SD_diff (ddof=1) | 7.45345 | 7.453446 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON100-OFF recup (csv summary) n_positivas | 7 | 7.000000 | ±0 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF recup (csv summary) mean_diff | 5.56718 | 5.567178 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF recup (csv summary) SD_diff (ddof=1) | 7.45345 | 7.453446 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 70% ON_full-OFF recup (csv summary) n_positivas | 7 | 7.000000 | ±0 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF recup (csv summary) mean_diff | 9.30453 | 9.304533 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF recup (csv summary) SD_diff (ddof=1) | 16.4329 | 16.432875 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON100-OFF recup (csv summary) n_positivas | 6 | 6.000000 | ±0 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF recup (csv summary) mean_diff | 23.7224 | 23.722437 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF recup (csv summary) SD_diff (ddof=1) | 12.489 | 12.488999 | ±1e-06 | OK |
| S5 CSV pareado_ON_menos_OFF | 90% ON_full-OFF recup (csv summary) n_positivas | 8 | 8.000000 | ±0 | OK |
| S6 plateau (doc) | 70% OFF mean last 300 (1201-1500) | 0.4427 | 0.442700 | ±5e-05 | OK |
| S6 plateau (doc) | 70% OFF mean previous 300 (901-1200) | 0.4396 | 0.439640 | ±5e-05 | OK |
| S6 plateau (doc) | 70% OFF difference | 0.0031 | 0.003060 | ±0.0001 | OK |
| S6 plateau (doc) | 70% OFF signs per seed (last - prev) | + + - - - - + + | + + - - - - + + |  | OK |
| S6 plateau (doc) | 70% ON100 mean last 300 (1201-1500) | 0.4747 | 0.474694 | ±5e-05 | OK |
| S6 plateau (doc) | 70% ON100 mean previous 300 (901-1200) | 0.4729 | 0.472900 | ±5e-05 | OK |
| S6 plateau (doc) | 70% ON100 difference | 0.0018 | 0.001794 | ±0.0001 | OK |
| S6 plateau (doc) | 70% ON100 signs per seed (last - prev) | + + + - + + - - | + + + - + + - - |  | OK |
| S6 plateau (doc) | 70% ON_full mean last 300 (1201-1500) | 0.4747 | 0.474694 | ±5e-05 | OK |
| S6 plateau (doc) | 70% ON_full mean previous 300 (901-1200) | 0.4729 | 0.472900 | ±5e-05 | OK |
| S6 plateau (doc) | 70% ON_full difference | 0.0018 | 0.001794 | ±0.0001 | OK |
| S6 plateau (doc) | 70% ON_full signs (text 'identical to ON100') | identical to ON100 | + + + - + + - - |  | OK |
| S6 plateau (doc) | 90% OFF mean last 300 (1201-1500) | 0.4475 | 0.447542 | ±5e-05 | OK |
| S6 plateau (doc) | 90% OFF mean previous 300 (901-1200) | 0.4495 | 0.449511 | ±5e-05 | OK |
| S6 plateau (doc) | 90% OFF difference | -0.002 | -0.001969 | ±0.0001 | OK |
| S6 plateau (doc) | 90% OFF signs per seed (last - prev) | - - + + - + + + | - - + + - + + + |  | OK |
| S6 plateau (doc) | 90% ON100 mean last 300 (1201-1500) | 0.4688 | 0.468842 | ±5e-05 | OK |
| S6 plateau (doc) | 90% ON100 mean previous 300 (901-1200) | 0.4904 | 0.490426 | ±5e-05 | OK |
| S6 plateau (doc) | 90% ON100 difference | -0.0216 | -0.021585 | ±0.0001 | OK |
| S6 plateau (doc) | 90% ON100 signs per seed (last - prev) | - + + - - + + + | - + + - - + + + |  | OK |
| S6 plateau (doc) | 90% ON_full mean last 300 (1201-1500) | 0.5363 | 0.536344 | ±5e-05 | OK |
| S6 plateau (doc) | 90% ON_full mean previous 300 (901-1200) | 0.54 | 0.539982 | ±5e-05 | OK |
| S6 plateau (doc) | 90% ON_full difference | -0.0036 | -0.003637 | ±0.0001 | OK |
| S6 plateau (doc) | 90% ON_full signs per seed (last - prev) | - - + - - + + - | - - + - - + + - |  | OK |
| S4/S8 figures in the text | §4 70%: mean last 300 ON100 − OFF (pp, doc +3.2) | 3.2 | 3.199444 | ±0.05 | OK |
| S4/S8 figures in the text | §4 70%: final recovery mean ON100 − OFF (pp, doc +5.6) | 5.6 | 5.567178 | ±0.05 | OK |
| S4/S8 figures in the text | §4 90%: mean last 300 OFF | 0.4475 | 0.447542 | ±5e-05 | OK |
| S4/S8 figures in the text | §4 90%: mean last 300 ON_full | 0.5363 | 0.536344 | ±5e-05 | OK |
| S4/S8 figures in the text | §4 90%: ON_full − OFF last 300 (pp, doc +8.9) | 8.9 | 8.880278 | ±0.05 | OK |
| S4/S8 figures in the text | §4 90%: ON100 − OFF last 300 (pp, doc +2.1) | 2.1 | 2.130000 | ±0.05 | OK |
| S4/S8 figures in the text | §4 90%: ON_full − OFF final recovery mean (pp, doc +23.7) | 23.7 | 23.722437 | ±0.05 | OK |
| S4/S8 figures in the text | §8/§6 CTRL_OFF acc100 final mean 70% (doc 0.411) | 0.411 | 0.411250 | ±0.0005 | OK |
| S4/S8 figures in the text | §7 CTRL_OFF acc100 final mean 90% (doc 0.135) | 0.135 | 0.135417 | ±0.0005 | OK |
| S4/S8 figures in the text | §7 CTRL_OFF acc100 pre-damage mean (doc 0.463) | 0.463 | 0.463333 | ±0.0005 | OK |
| S4/S8 figures in the text | §5 70% ON100 faster, no. of seeds (cycles < 0) | 5 | 5 | count | OK |
| S4/S8 figures in the text | §5 70% ON100 slower, no. of seeds (cycles > 0) | 2 | 2 | count | OK |
| S4/S8 figures in the text | §4 70% ON100 final recovery > OFF, no. of seeds | 7 | 7 | count | OK |
| S4/S8 figures in the text | §4 90% ON100 faster than OFF (seeds with cycle, of 7) | 7 | 7 | count | OK |
| S4/S8 figures in the text | §4 90% ON_full faster than OFF (seeds with cycle, of 7) | 7 | 7 | count | OK |
| S4/S8 figures in the text | §3/§4 90% ON100 steps completed (all seeds = 50) | 8 | 8 | count | OK |
| S4/S8 figures in the text | §3 70% ON100 complete tail (48 steps), no. of seeds | 8 | 8 | count | OK |
| S4/S8 figures in the text | §8 ON100 90% final < 90 % (doc: seeds 71 and 83 -> 2) | 2 | 2 | count | OK |
| S4/S8 figures in the text | §3 OFF 90% final < 90 % (doc: seeds 59 and 83 -> 2) | 2 | 2 | count | OK |
| S4/S8 figures in the text | §3 OFF 70% final < 90 % (doc: only seed 83 -> 1) | 1 | 1 | count | OK |
| S4/S8 figures in the text | §8 ON_full 70% and 90% with final recovery < 90 % (doc: 0) | 0 | 0 | count | OK |
| S4/S8 figures in the text | §3 90% OFF not reaching 90 % (doc: seed 83) | 1 | 1 | count | OK |

## 3. Statistical tests (ON − OFF, paired by seed)

- Sign test: exact two-sided binomial over the non-zero differences (`scipy.stats.binomtest`).
- Wilcoxon signed-rank: `scipy.stats.wilcoxon(method='exact')`, with zeros removed (`zero_method='wilcox'`). An independent exact enumeration of the 2^n signs with average ranks is also included, to check the scipy method.
- 95 % bootstrap percentile CI of the mean of the differences, 10000 resamples, seed 20261213.

| level | comparison | metric | n | positive | mean ± SD | p sign | p Wilcoxon (scipy) | p Wilcoxon (enumeration) | 95 % bootstrap CI |
|---|---|---|---|---|---|---|---|---|---|
| 70 % | ON100 − OFF | final recovery (pp) | 8 | 7 (− 1, 0: 0) | +5.567 ± 7.453 | 0.0703 | 0.0391 | 0.0391 | [+1.391, +10.808] |
| 70 % | ON_full − OFF | final recovery (pp) | 8 | 7 (− 1, 0: 0) | +5.567 ± 7.453 | 0.0703 | 0.0391 | 0.0391 | [+1.391, +10.808] |
| 90 % | ON100 − OFF | final recovery (pp) | 8 | 6 (− 2, 0: 0) | +9.305 ± 16.433 | 0.2891 | 0.1953 | 0.1953 | [-1.236, +19.954] |
| 90 % | ON_full − OFF | final recovery (pp) | 8 | 8 (− 0, 0: 0) | +23.722 ± 12.489 | 0.0078 | 0.0078 | 0.0078 | [+15.574, +31.739] |
| 70 % | ON100 − OFF | mean of cycles 1201-1500 (pp acc100) | 8 | 8 (− 0, 0: 0) | +3.199 ± 1.985 | 0.0078 | 0.0078 | 0.0078 | [+1.929, +4.510] |
| 70 % | ON_full − OFF | mean of cycles 1201-1500 (pp acc100) | 8 | 8 (− 0, 0: 0) | +3.199 ± 1.985 | 0.0078 | 0.0078 | 0.0078 | [+1.929, +4.510] |
| 90 % | ON100 − OFF | mean of cycles 1201-1500 (pp acc100) | 8 | 6 (− 2, 0: 0) | +2.130 ± 7.121 | 0.2891 | 0.3828 | 0.3828 | [-2.661, +6.532] |
| 90 % | ON_full − OFF | mean of cycles 1201-1500 (pp acc100) | 8 | 8 (− 0, 0: 0) | +8.880 ± 5.068 | 0.0078 | 0.0078 | 0.0078 | [+5.483, +11.960] |
| 70 % | ON100 − OFF | [sensitivity] mean of cycles 1200-1500 (301 values) | 8 | 8 (− 0, 0: 0) | +3.206 ± 1.989 | 0.0078 | 0.0078 | 0.0078 | [+1.937, +4.521] |
| 70 % | ON_full − OFF | [sensitivity] mean of cycles 1200-1500 (301 values) | 8 | 8 (− 0, 0: 0) | +3.206 ± 1.989 | 0.0078 | 0.0078 | 0.0078 | [+1.937, +4.521] |
| 90 % | ON100 − OFF | [sensitivity] mean of cycles 1200-1500 (301 values) | 8 | 6 (− 2, 0: 0) | +2.131 ± 7.117 | 0.2891 | 0.3828 | 0.3828 | [-2.657, +6.533] |
| 90 % | ON_full − OFF | [sensitivity] mean of cycles 1200-1500 (301 values) | 8 | 8 (− 0, 0: 0) | +8.883 ± 5.072 | 0.0078 | 0.0078 | 0.0078 | [+5.482, +11.963] |

## 4. Limitations

- **n = 8 seeds.** The minimum two-sided p-value of the sign test and of the exact Wilcoxon test with n = 8 when all differences share the same sign is 0.0078. With n = 8 the bootstrap is unstable: the CI depends on 256 possible resampling combinations and may be too narrow.
- **No correction for multiple comparisons.** 12 tests are run (2 levels × 2 arms × 3 metrics, the last one as a sensitivity check). The p-values are nominal; with Bonferroni they would need to be multiplied by 12.
- **The 300-cycle metric is not independent.** The 300 values of each seed are autocorrelated; the test treats one mean per seed as one observation.
- **Same starting point** in the arms of each seed, and accuracy over 100 training pairs (see 02b §7).
- **No control without damage with the same training**, so these tests do not separate repair from continued training.

## 5. Code

No code or results were edited. The recalculated figures match the CSVs within tolerance (see §2), so there is no numerical counterexample showing a code error.

**Only discrepancy (text, not a figure):** 02b §7 states that 'each point of acc100 is worth 0.01'. That is not correct. In `experimentos/reparacion_experimento.py` (`per_op_acc`, line 135, and `snapshot`, line 172) acc100 is the mean of 3 operations (`OPS` = sum, subtract, multiply), each over 100 pairs. The acc100 step is 1/300 ≈ 0.0033, and acc20 is 1/60. The observed values are multiples of 1/300 (100 %), and only 33 % are multiples of 0.01. Example: 0.4367 = 131/300. The 0.002 differences in the doc are on the order of one 1/300 step.
