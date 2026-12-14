# 01 · Inventory of `Vasion2424/sovereign` (read-only)

Workflow task: TK-B9E524B57B4C · Date: 2026-12-13

## 1. Repo identification and clone

- Repo located: `Vasion2424/sovereign` (public, 301 KB according to `ghapi repo-list Vasion2424`).
- Cloned over HTTPS into `sovereign_original/` with `git clone`.
- Branch: `main` (in `origin/main`, up to date).
- HEAD SHA: `f2d2707bd8bc6de7136ca770d666fd88e7c905fc`
- Tree: clean (`git status`: "nothing to commit, working tree clean").
- Remotes (`git remote -v`): only `origin` (fetch and push both point to `https://github.com/Vasion2424/sovereign.git`). No remote was added and no write was made to GitHub.

## 2. Repo files (size in bytes)

| File | Bytes |
|---|---:|
| `LICENSE` | 1,086 |
| `README.md` | 6,394 |
| `Sovereign_MLP_MVP_evolution.png` | 186,253 |
| `Sovereign_MLP_MVP_weights.png` | 79,956 |
| `Sovereign_MLP_math_MVP.py` | 46,074 |
| `Sovereign_MLP_math_MVP_results.json` | 409,802 |

There is no `requirements.txt`, `setup.py`, `pyproject.toml` or `environment.yml`.

## 3. License and authorship

- License: MIT, `Copyright (c) 2026 SPEAKO91`.
- Commits (last 4, all by the same author):
  - `f2d2707` · SPEAKO91 · 2026-10-12 10:17:22 -0300 · "Sovereign MVP core scripts and configuration" (HEAD)
  - `65dfa48` · SPEAKO91 · 2026-10-12 10:14:26 -0300 · "README.md"
  - `1230485` · SPEAKO91 · 2026-10-12 10:13:07 -0300 · "README.md"
  - `b83a451` · SPEAKO91 · 2026-10-12 10:08:20 -0300 · "Initial commit"

## 4. Architecture, task and data

- Network: feed-forward MLP with 2 inputs → 8 active hidden neurons (maximum capacity 12) → 3 regression outputs. (`Sovereign_MLP_math_MVP.py:10-14`, constants `INPUT_DIM`, `INITIAL_HIDDEN`, `HIDDEN_CAPACITY`, `OUTPUT_DIM`).
- Task: integer arithmetic (addition, subtraction, multiplication) on integers in [0, 9]. Three output heads trained sequentially, one per phase, sharing the hidden layer. (`OPS` on line 10; `target_for` line 35; `true_result` line 55).
- Data: 100 pairs (full grid); per seed, 80 for training and 20 for evaluation (`make_data`, line 543, uses `default_rng(seed + 1234)`).
- Training: backprop with mini-batches of 16, learning rate 0.025 (`train_batch`, line 94; `learning_rate` line 553).
- Cycles: 150 addition + 150 subtraction + 150 multiplication + 150 cumulative replay = 600 cycles per seed (`run_experiment`, line 707; `run_one_seed` lines 552-660).
- Control: `OrdinaryControl` (line 131) fixes hidden neurons 8..11 at zero (no growth); the treatment is `ThreeSovereigns` (line 142).

## 5. Seeds

- Default seeds: `(31, 47, 59)` (`run_experiment`, line 707). `main()` accepts up to 8: `[31,47,59,71,83,97,109,127]` (line 759).
- Derived inside `run_one_seed`:
  - Data: `seed + 1234` (`make_data`, line 545).
  - Base initialization: `TinyMLP(seed + 101)` (line 556).
  - Batch training: `seed + 9001` (line 573).
  - Stochasticity of the Sovereigns (pruning, CREATE (CREAR in code)): `seed + 77777` (line 146).

## 6. Dependencies

- Only external dependency: `numpy` (line 6). Uses `np.random.default_rng`.
- Standard library: `argparse, json, math, zipfile, shutil, dataclasses, pathlib, typing`. (`zipfile` and `shutil` are imported on line 2; I did not check whether they are used.)
- Syntax: `from __future__ import annotations` → requires Python 3.7 or later.
- The repo does not pin a Python or numpy version.
- Output path: the `.npz` files are saved next to the script (`SCRIPT_DIR`, line 8).

## 7. Repair mechanism (RECOVERY): exact locations

The repo **does implement** the repair mechanism, but it is **not enabled or called** in any experiment in the repo.

| What | Where (file:line) | What it does |
|---|---|---|
| Repair-phase parameter | `Sovereign_MLP_math_MVP.py:310-313` | If `recovery_active` and `cycle % 2 == 0`, it calls `_recovery_step`. Otherwise, CREATE runs every `CREATE_INTERVAL = 50` cycles (line 17). |
| Activation (hook) | `Sovereign_MLP_math_MVP.py:427-467` `start_recovery(cycle, affected_hidden, affected_W1_paths, affected_W2_paths, duration=100)` | Marks damaged neurons and paths; raises the lifetime cap (`+5` neurons/paths, lines 451-456); builds the repair queue (neurons, then W1, then W2; line 458); sets `recovery_active=True` and `recovery_until = cycle + max(2, duration)`. |
| Repair step | `Sovereign_MLP_math_MVP.py:469-497` `_recovery_step` | Every 2 cycles repairs one unit: neurons +2 lifetime (line 477); paths +3 lifetime (lines 483, 489). If a path was dead, its weight is reset to `N(0, 0.18)` (lines 485, 491). |
| Softened pruning during repair | `Sovereign_MLP_math_MVP.py:328-331` `_effective_prune_probability` | While `recovery_active`, the pruning probability becomes `prune_probability × 0.10` (minimum 1.0). |
| End of repair | `Sovereign_MLP_math_MVP.py:495-497` and `499-502` `end_recovery_if_due` | Ends when the queue is complete or `recovery_until` is exceeded. Calls in the training loop: lines 588 and 622. |
| Entry in the state dictionary | `Sovereign_MLP_math_MVP.py:177` (`recovery_triggered`), `:672` (`"recovery": {"implemented": True, "triggered": False, "damage_applied": False}`) | No damage and no trigger in this run. |
| Configuration description | `Sovereign_MLP_math_MVP.py:511` (`recovery_implemented_not_tested: True`) | Indicates it is implemented but not tested. |
| Automatic check | `Sovereign_MLP_math_MVP.py:731` (`recovery_kept_but_not_triggered`), `:733` (`recovery_hook_defined`) | The repo's tests verify that repair was **not** triggered and that the hook exists. |

### How it is activated / deactivated

- **Activation**: requires external code that calls `sovereign.start_recovery(cycle, ...)`. **There is no call in the repo**: `grep start_recovery` returns only the definition (line 427). There is also no CLI flag (`main()`, lines 750-769, only exposes `--seeds`, `--cycles-per-task`, `--replay-cycles`, `--prune-probability`, `--out`, `--test`).
- **Deactivation**: it is inactive by default. This is the state in which the published experiment was run.
- **Damage**: there is no damage function in the repo. It has to be applied from outside (for example, zeroing neuron and path masks and lifetimes before calling `start_recovery`).

## 8. Published results: is there damage or repair?

- `README.md:6, 22-23, 67-68, 75`: the README explicitly says that **no artificial damage was applied** and that recovery "remained unactivated" / "recovery was not actively tested".
- `Sovereign_MLP_math_MVP_results.json:3` (description): "no severe damage applied".
- `Sovereign_MLP_math_MVP_results.json:1090` `"recovery_implemented_not_tested": true`; `:1094-1102` shows `recovery_triggered: false`.
- The results show `recovery_active: false` in the rows reviewed (e.g. lines 1842, 1859, 1876, 1893, 1910); not all rows of the JSON were reviewed.
- Conclusion: **the repo contains no repair results**. This investigation is missing, which is exactly the scope of this operation.

Published figures (3 seeds, 150 cycles per task): accuracy on 20 evaluation pairs 43.33% (fixed) vs 42.22% (governed); on the 100 pairs 39.78% vs 39.44%. No significant difference.

## 9. Reproducibility (from the README)

```
python Sovereign_MLP_math_MVP.py --test
python Sovereign_MLP_math_MVP.py --seeds 3 --cycles-per-task 150 --replay-cycles 150 --test --out Sovereign_MLP_math_MVP_results.json
```

Note: `Sovereign_MLP_math_MVP.py` is the only script. The README does not pin a Python or numpy version.

## 10. Final check of the clone

- `git remote -v`: only `origin` (fetch and push), both on `https://github.com/Vasion2424/sovereign.git`.
- `git status`: clean tree, no uncommitted changes or untracked files.
- No push, fork, PR, repository or comment was made on GitHub.

## Recommended next step (for the testing step)

For the repair test with massive damage, the integration point is `ThreeSovereigns.start_recovery` (line 427). Write a separate script that:
1. Trains the network until it stabilizes.
2. Applies the massive damage (zeroing neuron and path masks and lifetimes) deterministically with a seed.
3. Calls `start_recovery` (and repeats with the control network without repair).
4. Compares the trajectories with the same data and seeds.
