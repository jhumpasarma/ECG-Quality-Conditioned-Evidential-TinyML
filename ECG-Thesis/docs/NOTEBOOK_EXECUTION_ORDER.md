# Notebook Execution Order and Dependencies

## Important execution caveats

Notebook cell counters are per-kernel execution metadata, not one project-wide chronology. Some notebooks have cells executed out of source order; several retain outputs with `execution_count: null`. This document describes the **logical dependency order** inferred from actual imports, paths, function calls, and artifacts. It does not claim that every notebook is independently runnable.

The current layout also differs from the Colab paths embedded in the notebooks:

- Binary preprocessing expects `/content/drive/MyDrive/ECG-Thesis/raw_data/`; the current source files are under `binary_1dTinyML_CNN/raw_data/`.
- Binary training expects `/content/drive/MyDrive/ECG-Thesis/project_files/usable_data/`; there is no `project_files/` or `usable_data/` directory in the current workspace.
- QCE preprocessing expects `/content/drive/MyDrive/ECG-Thesis/project_files/raw_data/`; current raw files are under `binary_1dTinyML_CNN/raw_data/`.
- QCE outputs/checkpoints point at `/content/drive/MyDrive/ECG-Thesis/ECG_QCE_Project/`, matching the current folder name only if the workspace is uploaded to Drive under the notebook's assumed project root.

Do not run the notebooks with “Run All” until paths, dependencies, and module-writer cells are reconciled.

## Logical execution graph

```mermaid
flowchart TB
  subgraph BINARY["Binary branch — separate experiment"]
    B0["ECG-Thesis-Data Preprocessing-DataCreation.ipynb<br/>metadata -> NORM/abnormal labels"]
    B1["record loading -> filter -> R-peak beats<br/>per-beat normalization -> balance -> beat split"]
    B2["BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb<br/>train/evaluate four sigmoid models"]
    B3["ExplainabilityusingGradCAM.ipynb"]
    B4["Robustness_testing.ipynb"]
    B5["RobustnessTesting -2.ipynb"]
    B6["Pruning,_Quantization_&Edgedeployment.ipynb"]
    B0 --> B1 --> B2
    B2 --> B3
    B2 --> B4
    B2 --> B5
    B2 --> B6
  end
  subgraph QCE["QCE branch — five classes"]
    Q0["Notebook1_preprocessing.ipynb<br/>cohort + patient split"]
    Q1["filter / R peaks / 65x12 beats<br/>normalize with train-only stats"]
    Q2["clean arrays + label encoder"]
    Q3["Notebook2.ipynb<br/>softmax baseline"]
    Q4["Notebook3.ipynb<br/>evidential model"]
    Q5["synthetic quality augmentation"]
    Q6["Notebook4_Qualityconditioning branch.ipynb<br/>QC evidential model"]
    Q7["Notebook5_calibrationunderdegradation.ipynb"]
    Q8["Notebook6_QualityvsPathology.ipynb"]
    Q9["Explainability.ipynb"]
    Q10["Compression, Post-Compression Calibration,<br/>and Feasibility.ipynb"]
    Q11["saved data / checkpoints / tables / figures"]
    Q0 --> Q1 --> Q2
    Q2 --> Q3
    Q2 --> Q4
    Q2 --> Q5 --> Q6
    Q3 --> Q7
    Q4 --> Q7
    Q6 --> Q7
    Q4 --> Q8
    Q6 --> Q8
    Q3 --> Q9
    Q4 --> Q9
    Q6 --> Q9
    Q3 --> Q10
    Q4 --> Q10
    Q6 --> Q10
    Q7 --> Q11
    Q8 --> Q11
    Q9 --> Q11
    Q10 --> Q11
  end
```

## Binary workflow

| Order | Notebook/cells | Reads | Writes / supplies | Dependencies and concerns |
|---:|---|---|---|---|
| 1 | `binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb`, cells 5–23 | PTB-XL metadata, SCP codes, WFDB `records100` | beat arrays `X`, binary labels `y` in notebook state | Uses old `raw_data/` Colab path. Label helper takes the first SCP code, then maps `NORM` to 0 and all other codes to 1. |
| 2 | Same notebook, cells 24–29 | full beat array | `X_train.npy`, `X_test.npy`, `y_train.npy`, `y_test.npy`, summary/sample CSVs in historical `usable_data/` | Per-beat/per-lead z-score; balance at beat level; stratified random split over beats. Patient/record grouping is not used. |
| 3 | `BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb`, cell 0 onward | the four `.npy` arrays from old `project_files/usable_data/` path | Trained four Keras models and many evaluation outputs | Cell order is inconsistent. Saved Keras model files are present in current `binary_1dTinyML_CNN/`, while notebook paths point at old `project_files/`. |
| 4a | `ExplainabilityusingGradCAM.ipynb` | TinyML HDF5 model and same test arrays | Grad-CAM plots | Uses `/ECG-Thesis/tinyml_ecg_model.h5`, not the current model folder path. |
| 4b | `Robustness_testing.ipynb` | TinyML HDF5 model, test arrays | clean/noise/scale/shift/stress metrics/plots | Uses hard-coded prior `project_files` paths; helper definitions are redefined across cells. |
| 4c | `RobustnessTesting -2.ipynb` | TinyML HDF5 model, same test arrays | Smooth Grad-CAM and perturbation similarity outputs | A distinct explainability robustness experiment, not a continuation of the QCE explainability notebook. |
| 4d | `Pruning,_Quantization_&Edgedeployment.ipynb` | TinyML HDF5 model, train/test arrays | pruned HDF5, TFLite model/interpreter metrics | Source cells have null execution counts. Current folder does not contain its described TFLite output. |

## QCE workflow

| Order | Notebook/cells | Reads | Writes / supplies | Dependencies and concerns |
|---:|---|---|---|---|
| 1 | `Quality-Conditioned-Evidential-Model/Notebook1_preprocessing.ipynb`, cells 0–9 | metadata, SCP map, WFDB low-rate records | split metadata, clean filtered beats, labels and IDs in kernel | Requires `wfdb`, `neurokit2`; two notebook install cells say `pip install wfdb` and `pip install neurokit2`. Uses old `project_files/raw_data` path. |
| 2 | Same notebook, cells 10–13 | raw train/val/test beats | train-only per-lead mean/std, encoded labels, clean arrays and `label_encoder.pkl` | Source cells have null execution counters but saved output objects; a clean-run sequence should execute them after the split beat extraction. |
| 3 | Same notebook, cells 14–18 | normalized train/validation arrays | three severity variants per beat and synthetic quality labels; augmented arrays; dataset summary | Test remains clean. Gaussian noise uses global `np.random.normal`, not the local generator, so supplied seeds do not fully reproduce augmentation. |
| 4a | `Notebook2.ipynb` | clean QCE arrays and class encoder | baseline Keras model/checkpoint, predictions, metrics and plots | Writes a baseline-only `src/model_backbone.py` from a notebook cell. Recorded cell execution shows model creation happened before fit despite source ordering. |
| 4b | `Notebook3.ipynb` | clean QCE arrays and encoder | evidential weights, alpha/probability/uncertainty arrays, test metrics and plots | Imports builder from `src/model_backbone.py`; training is custom GradientTape with KL annealing. |
| 4c | `Notebook4_Qualityconditioning branch.ipynb` | augmented train/validation arrays plus clean test arrays | QC weights, diagnostic/quality probabilities, metrics and plots | Rewrites `src/model_backbone.py` with full baseline/EDL/QC builders, reloads module, trains joint loss. Must be reconciled with Notebook2's overwrite. |
| 5 | `Notebook5_calibrationunderdegradation.ipynb` | test arrays, labels, encoder, baseline final model, EDL/QC best weights | degradation metrics and plots | Runs continuous Gaussian noise sweep; output CSV in `ECG_QCE_Project/results/tables/`. |
| 6 | `Notebook6_QualityvsPathology.ipynb` | clean test arrays and labels, evidential/QC weights | uncertainty distributions and effect-size/statistics CSVs | Adds synthetic severe noise, groups normal/abnormal, and tests quality/pathology contrasts. |
| 7 | `Explainability.ipynb` | test arrays, labels, all three models, perturbation helper | Grad-CAM and five-example stability CSV/summary | Cell 8 is a second setup/reload sequence with an earlier execution counter than several prior cells. |
| 8 | `Compression, Post-Compression Calibration, and Feasibility.ipynb` | clean/augmented arrays, checkpoints, helper modules | pruned/fine-tuned TFLite files, pre/post metrics and latency/size tables | Only setup has a recorded counter, though many downstream cells have outputs and current TFLite artifacts exist. |

### QCE helper/module dependencies

- `ECG_QCE_Project/src/model_backbone.py` imports `EvidentialLayer` and builds baseline, evidential, and QC architectures.
- `src/losses.py` supplies Dirichlet loss/probability/uncertainty helpers.
- `src/metrics.py` supplies ECE, Brier, ROC-AUC, and calibration aggregation.
- `src/perturbations.py` supplies Gaussian noise, scale, time shift, and batch degradation.
- `ECG_QCE_Project/metrics.py` duplicates `src/metrics.py`; `srcperturbations.py` duplicates `src/perturbations.py`.
- Notebooks alter `sys.path` and write source into Drive. Import selection may therefore change with notebook order and working directory.

## Execution metadata is not a reproducible order

- Binary comparison notebook has 94 code cells, only 46 with counters; counters include re-executed cells and jumps (for example fit/cell counter 49 precedes model-construction/cell counter 3 in stored metadata).
- QCE `Notebook1` has install cells with counters 2/3 and setup/preprocessing cells with counters 4–17, while later normalization/augmentation cells have null counters but outputs.
- QCE `Notebook2` writes the builder at counter 4, constructs it at counter 6, fits it at counter 9, then records evaluation counters 52–56.
- QCE `Notebook3` and `Notebook4` store training logs and test outputs, but they share mutable module names and the source files may have been overwritten between runs.
- Compression cells have output objects but null counters, so their outputs cannot be placed reliably relative to other notebook execution.

## Runnable commands and blockers

The repository does not define scripts, CLI entry points, Makefiles, or a complete dependency manifest. There is **no verified shell command** that executes either entire branch end-to-end.

The only explicit dependency commands in these notebooks are:

```bash
pip install wfdb
pip install neurokit2
```

Both are cells in the QCE preprocessing notebook. They are not a complete environment lock. Notebooks use `google.colab` Drive mounts and contain absolute Colab paths. The current data layout does not satisfy those paths. No hardware build/upload command applies to the present tree.

## Minimum prerequisites before a clean rerun

1. Decide and document the authoritative input dataset directory and update paths only after approval.
2. Reconstruct or regenerate binary `usable_data` from the present raw records; the saved `.npy` arrays are absent.
3. Make the QCE normalization/augmentation cells part of a reviewed linear sequence.
4. Resolve the Notebook2/Notebook4 `%%writefile` collision and verify model/checkpoint compatibility.
5. Pin Python, TensorFlow/Keras, WFDB, NeuroKit2, scikit-learn and TFLite versions.
6. Attach an experiment manifest to every result table/checkpoint, including source version, seed, patient split, architecture and converter settings.

## Refined notebook copies and reading order

The links below point to the newly annotated copies under each research section's `refined/` subdirectory. The previous inventory and execution notes use the notebook locations from before migration; the [migration log](NOTEBOOK_MIGRATION_LOG.md) maps those historical locations to the organized copies. The numbered filenames are navigation aids, not proof that a `Run All` execution is valid.

### Binary classification branch

1. [Binary data preprocessing](../01_Binary_Classification/refined/01_binary_data_preprocessing_refined.ipynb) creates balanced beat arrays and labels.
2. [Binary model comparison and training](../01_Binary_Classification/refined/02_binary_model_comparison_and_training_refined.ipynb) consumes those arrays.
3. Downstream analyses branch from the model/data artifacts:
   - [Binary robustness tests](../06_Experimental_Extensions/refined/01_binary_robustness_tests_refined.ipynb)
   - [Binary Grad-CAM](../06_Experimental_Extensions/refined/02_binary_gradcam_explainability_refined.ipynb)
   - [Binary Grad-CAM robustness](../06_Experimental_Extensions/refined/03_binary_gradcam_robustness_refined.ipynb)
   - [Binary pruning and TFLite experiment](../04_TinyML_Optimisation/refined/02_binary_pruning_and_tflite_experiment_refined.ipynb)

The three interpretability/stress-test notebooks are separate analyses with different perturbation implementations and historical model paths. Their order after training is a data dependency, not a guarantee that their saved checkpoints are interchangeable.

### Five-class QCE branch

1. [QCE preprocessing and synthetic quality augmentation](../02_Quality_Conditioned_Learning/refined/01_qce_preprocessing_and_quality_augmentation_refined.ipynb) produces clean train/validation/test arrays and augmented train/validation arrays.
2. The clean arrays feed the [softmax baseline](../05_Model_Evaluation/refined/01_qce_baseline_training_and_evaluation_refined.ipynb) and [evidential model](../03_Evidential_Learning/refined/01_evidential_model_training_refined.ipynb); the augmented arrays feed [quality-conditioned training](../02_Quality_Conditioned_Learning/refined/02_quality_conditioned_model_training_refined.ipynb).
3. Saved model variants and test arrays feed downstream analyses:
   - [Calibration metrics under degradation](../05_Model_Evaluation/refined/02_qce_calibration_under_degradation_refined.ipynb)
   - [Quality-versus-pathology uncertainty analysis](../06_Experimental_Extensions/refined/04_qce_quality_vs_pathology_refined.ipynb)
   - [QCE Grad-CAM and stability](../06_Experimental_Extensions/refined/05_qce_gradcam_explainability_refined.ipynb)
   - [QCE pruning and TFLite conversion](../04_TinyML_Optimisation/refined/01_qce_pruning_and_tflite_conversion_refined.ipynb)

This is the logical data/checkpoint dependency graph, not a verified clean-run chronology. The baseline and quality-conditioned notebooks both write `ECG_QCE_Project/src/model_backbone.py`, and the evidential notebook imports from that mutable module. Resolve the writer/import state and checkpoint provenance before a full rerun; do not treat the list above as authorization to run every cell in sequence.

## Refinement and validation record

Each refined notebook preserves the original code-cell ordering, execution counts, and saved outputs. Explanatory comments were added without changing algorithm statements. Two bare `pip install` cells in the QCE preprocessing reading copy were changed to `%pip install` so those dependency commands are valid Jupyter syntax; the original organized copy and archived notebook remain unchanged. Notebook code was statically checked without execution; see the [migration log](NOTEBOOK_MIGRATION_LOG.md) for the validation details.
