# Duplicate and Version Analysis

## Summary

The current workspace has exact duplicates, repeated notebook implementations, architecture drift, stale path assumptions, and multiple outputs that appear to represent different runs. Similar names do not establish artifact equivalence; the findings below distinguish byte identity from conceptual overlap.

## Byte-identical files

SHA-256 comparisons were performed on same-type files in the current workspace:

| Files | Finding | Implication |
|---|---|---|
| `binary_1dTinyML_CNN/models/tinyml_ecg_model.h5` and `Quality-Conditioned-Evidential-Model/tinyml_ecg_model_robust.h5` | Byte-identical; SHA-256 begins `46c1d4aa7038d18f` | The “robust” filename does not represent a distinct weight file. Confirm intended attribution before one is described as a separate model. |
| `ECG_QCE_Project/metrics.py` and `ECG_QCE_Project/src/metrics.py` | Byte-identical; SHA-256 begins `37494bf5b503bde2` | Two import locations can make module provenance ambiguous. |
| `ECG_QCE_Project/srcperturbations.py` and `ECG_QCE_Project/src/perturbations.py` | Byte-identical; SHA-256 begins `3315ba8da5046d62` | Same code under two module paths. |
| `ECG_QCE_Project/checkpoints/evidential_only/evidential_best.weights.h5` and `evidential_final.weights.h5` | Byte-identical; SHA-256 begins `06a9b74ef2556856` | “Best” and “final” are not distinguishable by weights in current artifacts. |
| `ECG_QCE_Project/checkpoints/quality_conditioned/quality_conditioned_best.weights.h5` and `quality_conditioned_final.weights.h5` | Byte-identical; SHA-256 begins `c0a279e2991aff53` | Same caveat for QC checkpoint naming. |
| `ECG_QCE_Project/results/tables/compression_overhead.csv` and `compression_overhead_notebook08.csv` | Byte-identical; SHA-256 begins `34ff85cbd8e5a678` | Duplicate result table. |

These are observations, not recommendations to remove anything. Preserve both copies until the owner approves a canonical artifact policy.

## Notebook-level overlap and version relationships

### Binary preprocessing versus QCE preprocessing

Both independently implement:

- PTB-XL/WFDB record loading.
- 0.5–40 Hz fourth-order Butterworth filtering per lead.
- Lead-II R-peak detection.
- 0.25 s pre-/0.40 s post-R multilead beat windows with nominal 65×12 shape.

They are **not interchangeable versions**:

- Binary uses `extract_label` to pick the first SCP code and maps `NORM` versus every other code.
- QCE aggregates diagnostic superclass codes and keeps records with exactly one superclass among five explicit classes.
- Binary normalizes each beat/lead independently, balances at beat level, then stratifies a random split over beat examples.
- QCE splits patients before beat extraction and fits global lead statistics on train beats only.

Combining their arrays or metrics would change both task definition and split protocol.

### Binary model-comparison and optimization versions

- `BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb` includes the TinyML model definition and saves a `.h5` model in one experimental section, then later saves `.keras` models and reloads them for further statistics/efficiency analysis.
- `Pruning,_Quantization_&Edgedeployment.ipynb` is a separate binary pruning and TensorFlow Lite export experiment; it loads from old `project_files` paths and has no execution counters.
- The saved current `tinyml_model.keras` and `models/tinyml_ecg_model.h5` cannot be assumed to share the same run/source purely from filenames. One H5 is byte-identical to the QCE-folder `tinyml_ecg_model_robust.h5`; Keras/HDF5 internals were not loaded in this audit.
- Binary robustness/Grad-CAM notebooks use different perturbation implementations and paths. `Robustness_testing.ipynb` redefines `shift_signal`, changing the effective implementation from circular roll to edge padding in later cells. `RobustnessTesting -2.ipynb` returns to circular roll and clips noisy inputs to `[0,1]`.

### QCE mutable architecture helper

`Notebook2.ipynb` and `Notebook4_Qualityconditioning branch.ipynb` both write to:

```text
/content/drive/MyDrive/ECG-Thesis/ECG_QCE_Project/src/model_backbone.py
```

- Notebook2 writes a baseline-only builder.
- Notebook4 later writes baseline, evidential, and QC builders and uses `importlib.reload`.
- Notebook3 imports the evidential builder from this mutable module.

The exact import state and source revision for each checkpoint depends on which write cell ran most recently. This must be resolved before claiming a single canonical architecture.

### Baseline architecture and metric drift

- Current `ECG_QCE_Project/src/model_backbone.py` builds a same-padded shared backbone with BatchNorm after each Conv1D and a 64-unit dense head.
- The saved QCE `baseline_final.keras` configuration inspected earlier had `valid` convolutions and a 32-unit dense head.
- `ECG_QCE_Project/results/tables/baseline_metrics.csv` reports accuracy `0.6803185`, macro-F1 `0.6800438`, and 23,669 parameters.
- `macro_scores_all_models.csv` and the clean degradation table report baseline accuracy `0.7443955`; saved compression results use that higher value.

This is evidence of different baseline versions/runs or stale outputs. It is not possible to designate one as canonical from the files alone.

## Duplicate implementations within notebooks

| Location | Repeated/alternative implementation | Effect |
|---|---|---|
| Binary `Robustness_testing.ipynb` | `shift_signal` with circular roll (`shift_max=50` and later `shift_max=5`) and then edge-padded shift | Function behavior depends on last executed definition; stress results may use a different perturbation than earlier cells. |
| Binary comparison notebook | Repeated model reload, prediction, metrics and latency tables | Several values differ across stored tables; exact benchmark protocol/source cell needs a declared canonical version. |
| Binary preprocessing | Exploratory single-record and one-beat code followed by dataset-scale loop and export | Separate inspection prototypes precede the binary pipeline; no clear Markdown boundary. |
| QCE preprocessing | Duplicate clean-array save cells; repeated quality helper definitions | Later cell execution can override earlier helpers; saved outputs with null counts complicate chronology. |
| QCE Notebook5 and `src/perturbations.py` | Degradation helpers redefined in notebook | Behavior may diverge from imported helper if either implementation changes. |
| QCE Explainability | Main setup/load cell and a second late setup cell | The notebook includes a continuation section whose execution counter is earlier than surrounding analysis cells. |

## Repeated results and version uncertainty

- Binary comparison notebook outputs report TinyML accuracy 0.98165 in a direct evaluation, 0.9826 in a later table, and 0.9744 in a bootstrap summary. The latter is a bootstrap mean or alternative section output; it is not interchangeable with direct accuracy.
- QCE baseline table values conflict as noted above.
- Compression overhead tables are exact duplicates.
- QCE best/final weight files are byte-identical.
- No artifact manifest records model checksum, notebook cell revision, random seed, dataset records, or toolchain version for each table.

## Stale paths after folder reorganization

Current folders are `binary_1dTinyML_CNN/`, `Quality-Conditioned-Evidential-Model/`, and `ECG_QCE_Project/`. But:

- Binary notebooks still expect `project_files/usable_data/`, root `raw_data/`, `project_files/` model paths, and an older `/ECG-thesis/` capitalization in some saves.
- QCE preprocessing expects raw data under `project_files/raw_data/`.
- QCE output paths expect the repository root named `ECG-Thesis` in Google Drive.

The old `project_files/` folder is absent. Binary `usable_data/*.npy` arrays are also absent from the current tree. QCE processed arrays do exist under `ECG_QCE_Project/data/processed/`.

The root `REPOSITORY_AUDIT.md` is from a previous workspace snapshot and still describes the former `project_files/` and `ECG_hardware/` layout. It should be considered stale relative to the current inventory; it was not edited as part of this audit.

## Recommendations for version control after approval

1. Do not delete duplicate notebooks/models until outputs are mapped to a task and run.
2. Select a canonical baseline architecture and regenerate/reconcile its metrics.
3. Record immutable checksums plus experiment metadata for checkpoints and result tables.
4. Separate raw-data paths from notebook source; document lawful data access rather than assuming a local path.
5. Replace module-writing notebook cells with reviewed source modules only after preserving the original notebook.
6. Keep binary and QCE preprocessing/splits/results as separate experiments.
