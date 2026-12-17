# Quality-Conditioned Evidential ECG Project Artifacts

This directory contains shared Python helpers and saved artifacts for the five-class quality-conditioned evidential (QCE) experiments. The training and analysis workflows are notebook-driven; the notebooks are organized under the repository's numbered research sections.

## Contents

| Path | Role |
|---|---|
| `src/` | Evidential layer, losses, metric helpers, model builders, and perturbation utilities. |
| `data/processed/` | Processed train/validation/test arrays, label encoding, patient identifiers, and model predictions. |
| `checkpoints/` | Baseline, evidential, quality-conditioned, and TensorFlow Lite model artifacts. |
| `results/tables/` | Saved dataset summaries, model metrics, degradation analyses, and compression summaries. |
| `results/figures/` | Saved training, evaluation, degradation, uncertainty, and compression plots. |

The top-level `metrics.py`, `model_backbone.py`, and `srcperturbations.py` are additional legacy/helper copies. In particular, the root and `src/model_backbone.py` definitions differ. Do not assume checkpoints and metrics were produced by the same architecture revision without confirming notebook execution history and checkpoint provenance. See the [duplicate/version analysis](../docs/DUPLICATE_AND_VERSION_ANALYSIS.md).

## Related research notebooks

- [QCE preprocessing and synthetic quality augmentation](../02_Quality_Conditioned_Learning/refined/01_qce_preprocessing_and_quality_augmentation_refined.ipynb)
- [Quality-conditioned model training](../02_Quality_Conditioned_Learning/refined/02_quality_conditioned_model_training_refined.ipynb)
- [Evidential model training](../03_Evidential_Learning/refined/01_evidential_model_training_refined.ipynb)
- [Baseline and evaluation](../05_Model_Evaluation/refined/01_qce_baseline_training_and_evaluation_refined.ipynb)
- [Calibration metrics under degradation](../05_Model_Evaluation/refined/02_qce_calibration_under_degradation_refined.ipynb)
- [Pruning and TensorFlow Lite conversion](../04_TinyML_Optimisation/refined/01_qce_pruning_and_tflite_conversion_refined.ipynb)

For data dependencies and notebook order, see [NOTEBOOK_EXECUTION_ORDER.md](../docs/NOTEBOOK_EXECUTION_ORDER.md). There is no standalone training CLI in this directory.

## Data handling

`data/processed/` contains patient-linked identifiers and derived ECG arrays; `checkpoints/` contains serialized model artifacts. These directories are excluded by the repository `.gitignore` while untracked. Do not publish or stage them without reviewing dataset terms, provenance, consent, model licensing, and the complete Git diff. Ignore rules do not remove files already tracked.

Saved tables and figures are historical experiment outputs, not freshly reproduced results. The [root README](../README.md) summarizes selected results and documents unresolved baseline and architecture-version conflicts.
