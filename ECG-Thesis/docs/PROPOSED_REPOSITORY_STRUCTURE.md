# Proposed Repository Structure

## Design principles

- Keep the binary and QCE tasks separate, including their preprocessing, labels, checkpoints and results.
- Preserve every original notebook and model. The mapping below is a **proposal only**; no files were moved or renamed.
- Keep large or restricted ECG recordings out of a public source repository unless data rights, consent, de-identification and release policy are confirmed.
- Move interactive notebook logic into versioned modules only through an approved, reviewed migration, preserving original notebooks as provenance.
- Make experiment configuration, environment, seed, data split, source revision and model checksum traceable for every reported result.
- This proposal predates restoration of `ECG_hardware/`. That separate, evidence-based component is now organized under its original top-level folder; do not merge it into the QCE or binary CNN model packages.

## Suggested structure

```text
ECG-Thesis/
├── README.md
├── CITATION.cff
├── LICENSE
├── pyproject.toml                  # or separately pinned environment files
├── configs/
│   ├── binary_beat_classifier.yaml
│   └── qce_five_class.yaml
├── docs/
│   ├── COMPLETE_NOTEBOOK_INVENTORY.md
│   ├── RESEARCH_COMPONENT_MAP.md
│   ├── NOTEBOOK_EXECUTION_ORDER.md
│   ├── EXTENDED_CODE_ANALYSIS.md
│   ├── DUPLICATE_AND_VERSION_ANALYSIS.md
│   ├── PROPOSED_REPOSITORY_STRUCTURE.md
│   ├── REPOSITORY_AUDIT.md
│   └── EXECUTION_FLOW.md
├── notebooks/
│   ├── binary_1d_tinyml/
│   └── quality_conditioned_evidential/
├── src/
│   ├── binary_ecg/
│   │   ├── data/
│   │   ├── preprocessing/
│   │   ├── models/
│   │   ├── evaluation/
│   │   └── deployment/
│   └── ecg_qce/
│       ├── data/
│       ├── preprocessing/
│       ├── models/
│       ├── evaluation/
│       └── deployment/
├── tests/
│   ├── binary_ecg/
│   └── ecg_qce/
├── artifacts/
│   ├── binary_ecg/
│   │   ├── checkpoints/
│   │   └── results/
│   └── ecg_qce/
│       ├── checkpoints/
│       ├── tflite/
│       └── results/
├── data/
│   ├── README.md                  # acquisition/access instructions only
│   └── .gitignore                 # local/raw data excluded by default
└── scripts/
    ├── validate_data.py
    ├── evaluate_binary.py
    └── evaluate_qce.py
```

The `scripts/`, tests, configs, and modules shown are target-state recommendations, not present implementation. There are no standalone training/evaluation commands for the main binary/QCE pipelines; the separate hardware component has TFLite Micro firmware for fixed-record replay, not live inference.

### Restored hardware component (current)

The hardware folder was absent when the original proposal was written. It has since been restored and organized additively under `ECG_hardware/`, with two organized notebook copies, acquisition/analysis script copies, separate ESP32-S3 acquisition and fixed-fixture inference sketches, an INT8 model artifact, local-only results, documentation, and an archive of original notebooks.

This component is a separate binary softmax experiment, not an MCU implementation of the main QCE/evidential model. Its contents are documented in [`ECG_hardware/docs/HARDWARE_ARCHITECTURE.md`](../ECG_hardware/docs/HARDWARE_ARCHITECTURE.md) and [`ECG_hardware/docs/MIGRATION_REPORT.md`](../ECG_hardware/docs/MIGRATION_REPORT.md). Do not create pruning, test, or configuration directories unless corresponding implementation is added later.

## Original notebook → proposed destination mapping

Proposed destination paths preserve each notebook’s original basename. The move is not performed.

| Original notebook path | Actual contents | Proposed destination path |
|---|---|---|
| `binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb` | Binary NORM/abnormal dataset construction, PTB-XL/WFDB beat preprocessing | `notebooks/binary_1d_tinyml/01_dataset_preprocessing/ECG-Thesis-Data Preprocessing-DataCreation.ipynb` |
| `binary_1dTinyML_CNN/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb` | Binary model comparison, training, statistical/efficiency extensions | `notebooks/binary_1d_tinyml/02_model_comparison/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb` |
| `binary_1dTinyML_CNN/Pruning,_Quantization_&Edgedeployment.ipynb` | Binary pruning and TensorFlow Lite host evaluation | `notebooks/binary_1d_tinyml/03_optimization/Pruning,_Quantization_&Edgedeployment.ipynb` |
| `binary_1dTinyML_CNN/Robustness_testing.ipynb` | Binary test perturbation/stress experiments | `notebooks/binary_1d_tinyml/04_robustness/Robustness_testing.ipynb` |
| `binary_1dTinyML_CNN/RobustnessTesting -2.ipynb` | Binary Smooth Grad-CAM perturbation stability | `notebooks/binary_1d_tinyml/05_explainability_robustness/RobustnessTesting -2.ipynb` |
| `binary_1dTinyML_CNN/ExplainabilityusingGradCAM.ipynb` | Binary Grad-CAM | `notebooks/binary_1d_tinyml/06_explainability/ExplainabilityusingGradCAM.ipynb` |
| `Quality-Conditioned-Evidential-Model/Notebook1_preprocessing.ipynb` | QCE cohort, patient split, 12-lead beat extraction, normalization and synthetic quality labels | `notebooks/quality_conditioned_evidential/01_preprocessing/Notebook1_preprocessing.ipynb` |
| `Quality-Conditioned-Evidential-Model/Notebook2.ipynb` | Five-class softmax baseline | `notebooks/quality_conditioned_evidential/02_baseline/Notebook2.ipynb` |
| `Quality-Conditioned-Evidential-Model/Notebook3.ipynb` | Evidential layer/loss/model, training, uncertainty | `notebooks/quality_conditioned_evidential/03_evidential_model/Notebook3.ipynb` |
| `Quality-Conditioned-Evidential-Model/Notebook4_Qualityconditioning branch.ipynb` | Quality-conditioned evidential model and joint training | `notebooks/quality_conditioned_evidential/04_quality_conditioning/Notebook4_Qualityconditioning branch.ipynb` |
| `Quality-Conditioned-Evidential-Model/Notebook5_calibrationunderdegradation.ipynb` | Model calibration metrics and degradation sweep | `notebooks/quality_conditioned_evidential/05_robustness_calibration/Notebook5_calibrationunderdegradation.ipynb` |
| `Quality-Conditioned-Evidential-Model/Notebook6_QualityvsPathology.ipynb` | Quality/pathology uncertainty group analysis | `notebooks/quality_conditioned_evidential/06_quality_vs_pathology/Notebook6_QualityvsPathology.ipynb` |
| `Quality-Conditioned-Evidential-Model/Explainability.ipynb` | QCE Grad-CAM and uncertainty stability under degradation | `notebooks/quality_conditioned_evidential/07_explainability/Explainability.ipynb` |
| `Quality-Conditioned-Evidential-Model/Compression, Post-Compression Calibration, and Feasibility.ipynb` | QCE pruning, fine-tuning, TensorFlow Lite conversion/host evaluation | `notebooks/quality_conditioned_evidential/08_compression/Compression, Post-Compression Calibration, and Feasibility.ipynb` |

## Current artifact classification proposal

| Current location | Proposed role |
|---|---|
| `ECG_QCE_Project/src/` | QCE model, evidential, metrics and perturbation source; after approval, consolidate as a package under `src/ecg_qce/` |
| `ECG_QCE_Project/checkpoints/` | QCE checkpoints and converted TFLite artifacts, separated by experiment and recorded run |
| `ECG_QCE_Project/data/processed/` | Local derived data; exclude from public Git by default or publish only with explicit data rights and provenance |
| `ECG_QCE_Project/results/` | QCE tables and figures; retain with source/config/commit/run metadata |
| `binary_1dTinyML_CNN/models/` and `.keras` files in same folder | Binary classifier artifacts; keep separate from QCE model weights |
| `binary_1dTinyML_CNN/raw_data/` | Local raw-data source; do not make a public repository copy by default |
| `Quality-Conditioned-Evidential-Model/*.h5` and PNG | Ambiguously named legacy/experimental artifacts; identify task/run/checksum before assigning a canonical destination |
| Current `docs/` | Audit and execution-flow documents; keep report provenance and update stale path/folder references only through an approved documentation change |

## Migration gates before any move

1. Approve the notebook mapping and retain a checksum/untouched copy of each original notebook.
2. Decide whether binary classification remains a thesis component or is a separate baseline study.
3. Resolve the QCE model-builder overwrite and baseline metric conflict.
4. Map all local raw/processed data to source, access rights and de-identification status.
5. Record a manifest connecting each result table, figure, checkpoint and notebook revision.
6. Only then create organized notebook copies or relocate artifacts. Do not overwrite or delete originals during migration.
