# 01b · Environment, determinism and dependencies (IT)

Workflow task: TK-72AED056D8A9 · Date: 2026-12-13
Working folder: `<carpeta_proyecto>`

## 1. Software versions

| Tool | Version | Notes |
|---|---|---|
| `py -0` | Only Python 3.13 (64-bit) detected (marked as default) | `py -3.12` does not exist ("No suitable Python runtime found") |
| `py -3.13` | 3.13.3 (MSC v.1943, 64-bit) | Interpreter to use |
| `python` (PATH) | 3.12.10 (`<MSYS2>/ucrt64/bin/python.exe`) | MSYS2 interpreter, different from the `py` launcher. Do not use. |
| torch (py -3.13) | 2.7.1+cpu | `torch.cuda.is_available()` = False |
| numpy (py -3.13) | 2.5.2 | |
| matplotlib (py -3.13) | 3.10.8 | |
| scipy (py -3.13) | 1.15.3 | |
| pandas (py -3.13) | 3.0.5 | |
| node | v26.14.0 | |
| npm | 11.21.3 | |
| nvidia-smi | Not present (no NVIDIA GPU) | |

## 2. Hardware

| Component | Value |
|---|---|
| OS | Windows 10 Pro 10.0.19045 |
| CPU | Intel(R) Celeron(R) CPU B800 @ 1.50GHz |
| Physical / logical cores | 2 / 2 |
| Total RAM | 6,928,236 KB (≈ 6.6 GiB) |
| Free RAM (at time of measurement) | 965,752 KB (≈ 0.9 GiB) |
| GPU | Intel(R) HD Graphics, driver 9.17.10.4459 |

Note: free RAM is low (≈ 0.9 GiB). Close heavy processes before training with large batches.

## 3. Determinism test (CPU, torch)

Script: `notas/ti_tmp/det_test.py` (kept).
Model: MLP 20-64-64-2 (ReLU), SGD lr=0.05, 200 steps over 512 synthetic samples.
Seeds: `torch.manual_seed(1234)`, `np.random.seed(1234)`, data with `default_rng(42)`.
`torch.use_deterministic_algorithms(True)` enabled in both variants.
Each variant was run **twice in separate processes** (`out_<variante>_A` and `out_<variante>_B`).

| Variant | Threads | Bit-identical weights? | max\|diff\| weights | Identical losses? | max\|diff\| loss | sha256 weights (A = B) | Final loss |
|---|---|---|---|---|---|---|---|
| `t1` | `set_num_threads(1)` → 1 | **YES** (`torch.equal` = True) | 0.0 | **YES** | 0.0 | `79609d8d9bee9e8a0cf51df0aa3e0652775d4bdfcc6c719175905989554cd464` | 0.1800108105 |
| `default` | default → 2 | **YES** (`torch.equal` = True) | 0.0 | **YES** | 0.0 | `79609d8d9bee9e8a0cf51df0aa3e0652775d4bdfcc6c719175905989554cd464` | 0.1800108105 |

Conclusion: on this machine, with `use_deterministic_algorithms(True)`, execution is bit-for-bit deterministic, both with 1 thread and with default threads. The two hashes also match across variants.

Scope: only a small MLP on CPU with SGD was tested. GPU (no CUDA available), stateful optimizers (Adam) and large workloads were not tested.

## 4. Dependencies of the `sovereign_original` repo

Source: `https://github.com/Vasion2424/sovereign.git` (cloned into `sovereign_original/`, branch with commit `f2d2707 Sovereign MVP core scripts and configuration`).

Contents found: `LICENSE`, `README.md`, `Sovereign_MLP_math_MVP.py`, `Sovereign_MLP_math_MVP_results.json`, `Sovereign_MLP_MVP_evolution.png`, `Sovereign_MLP_MVP_weights.png`.
There is no `requirements.txt`, `pyproject.toml`, `setup.py`, `package.json` or `environment.yml`.

Imports of the `.py` (the only Python source):
- Standard library: `argparse, json, math, zipfile, shutil, dataclasses, pathlib, typing`, `__future__`.
- External: `numpy`.

| Dependency | Status | Action |
|---|---|---|
| numpy | **Installed** (2.5.2 on py -3.13) | None |
| Node / npm | Present (not used by the repo) | None |
| torch, matplotlib, scipy, pandas | Not used by the repo. Installed for the determinism test. | None for sovereign |

Checks:
- `py -3.13 -X utf8 -m py_compile Sovereign_MLP_math_MVP.py` → OK.
- `py -3.13 -X utf8 Sovereign_MLP_math_MVP.py --help` → OK.
- Run `--test` (smoke) → `all_passed: true`, exit 0.
- `Sovereign_MLP_math_MVP_results.json` is valid JSON (keys: title, description, settings, results, aggregate, tests).

## 5. EXACT PYTHON COMMAND

```
py -3.13 -X utf8 script.py
```

For reproducible runs with torch (if torch is used):
- Fix seeds (`torch.manual_seed`, `np.random.seed`) and `torch.use_deterministic_algorithms(True)` inside the script.
- For full reproducibility across processes: `set PYTHONHASHSEED=0` before running (fixed string hashing).
- For deterministic CPU torch, `torch.set_num_threads(1)` is the most conservative option (on this machine the results were also identical with default threads).
- Do not use `python` (MSYS2 PATH, 3.12). Always use `py -3.13`.

For sovereign (numpy only):
```
py -3.13 -X utf8 "sovereign_original\Sovereign_MLP_math_MVP.py" --test --out <carpeta>
```
See problem 2 before using `--out`.

## 6. Problems found

1. **Bug in the determinism script (fixed):** the first version generated 2-D labels with `(X@w>0)` and `CrossEntropyLoss` failed (`Expected floating point type for target ... got Long`). Fixed with `np.argmax(X @ w_true, axis=1)`. Only results from the fixed version are valid.
2. **`sovereign_original/Sovereign_MLP_math_MVP.py` writes `.npz` files to the script's folder and ignores `--out` for those files.** The `--test` run left 6 files `Sovereign_MLP_MVP_{baseline,}_seed_{31,47,59}.npz` inside `sovereign_original/`. I deleted them (they were created by this run; they did not exist before; `git status` is clean). The rest of the `--out` output went to `notas/ti_tmp/smoke_out`. Whoever runs the script should check `git status` afterwards.
3. `py -3.12` is not installed. Only 3.13 is available. If another version is needed it would have to be installed (not done: outside the task scope).
4. Modest hardware: 2-core Celeron B800, 6.6 GiB RAM, no CUDA GPU. Long training runs will be slow; free RAM was about 0.9 GiB at the time of measurement.
5. There is no `requirements.txt` in the repo. Dependencies were inferred from the imports: numpy only. A minimal `requirements.txt` could be added if the maintainer wants one (a decision for the maintainer / programming, not IT).

## 7. Files touched by IT

- Created: `notas/01b_entorno.md` (this report).
- Created: `notas/ti_tmp/det_test.py` and `notas/ti_tmp/out_{t1,default}_{A,B}/` (kept).
- Created and kept: `notas/ti_tmp/smoke_out/` (smoke test output).
- Created and deleted: 6 `.npz` files inside `sovereign_original/` (see problem 2; deleted).
- No other project file was modified and nothing outside the working folder was touched, except for packages that were already installed (nothing new was installed).
