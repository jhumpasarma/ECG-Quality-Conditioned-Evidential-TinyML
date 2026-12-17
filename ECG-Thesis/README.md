# A Quality-Conditioned Evidential TinyML System for Real-Time and Accessible Cardiac Abnormality Detection

**M.Tech research project | Biomedical AI · ECG analysis · uncertainty estimation · TinyML**

> **Research prototype — not a medical device.** The experiments described here do not establish clinical utility or prospective generalization. Do not use any output for diagnosis or treatment.

This repository studies ECG beat classification under controlled signal degradation. It contains two related but distinct research tracks: a binary normal-versus-abnormal classifier and a five-class quality-conditioned evidential (QCE) workflow. A separate ESP32-S3 experiment explores a small single-lead model, but it is not the deployment of the five-class QCE model.

**Academic status:** a manuscript based on this work was submitted to *Engineering Applications of Artificial Intelligence*; it has not been accepted or published. A research poster was presented at **ISENSE, IIIT Kottayam**.

[Research overview](#research-overview) · [Methods](#methods-and-system-outline) · [Saved results](#selected-saved-results) · [Repository guide](#repository-guide) · [Reproducibility](#running-the-research) · [Limitations](#limitations-and-current-status)

## At a glance

| Research question | Implementation in this repository |
|---|---|
| Can compact neural networks classify ECG beats? | Binary and five-class notebook experiments using CNN-family architectures. |
| How do model outputs change under signal degradation? | Saved evaluations under synthetic Gaussian noise and other controlled perturbations. |
| Can evidential outputs represent predictive uncertainty? | A Dirichlet-output classifier and an evidential loss implementation. |
| Can a model use a learned signal-quality cue? | A three-tier synthetic-quality branch conditions diagnostic features with FiLM-style scaling and shifting. |
| Is the approach ready for embedded clinical inference? | **Not established.** QCE conversion results are host-side. A separate hardware prototype replays fixed records rather than processing a live ECG stream. |

## Research overview

The central motivation is that ECG classification should be considered alongside signal quality and model uncertainty, particularly when compute and memory are constrained. The repository explores these ideas through preprocessing, baseline comparisons, evidential learning, synthetic quality-conditioned training, robustness analyses, and TensorFlow Lite conversion.

The experiments should not be read as one end-to-end validated system. The binary and QCE tracks differ in label definitions, splitting and normalization protocols, and artifacts. Their metrics are not directly comparable. The quality labels are created from synthetic perturbation tiers; they are not clinician-assessed signal-quality annotations.

### Questions explored

1. How do binary and five-class beat-classification baselines behave under their respective protocols?
2. How do evidential and quality-conditioned model outputs change as synthetic Gaussian noise increases?
3. What trade-offs appear in saved host-side TensorFlow Lite conversion measurements?
4. What evidence and engineering work remain before patient-independent, external, or embedded validation?

## Methods and system outline

The five-class workflow uses 12-lead beat windows with 65 samples per beat. Its saved dataset summary records a patient-level split before beat extraction and synthetic quality variants for training and validation. The binary workflow uses a different label mapping and a beat-level split; possible patient/record leakage is therefore a limitation.

In the QCE implementation, a shared convolutional feature extractor feeds diagnostic and quality branches. The quality branch predicts synthetic clean/mild/severe tiers; its output conditions diagnostic features through FiLM-style scale and shift parameters. The diagnostic head produces evidential outputs parameterized as Dirichlet concentrations. This is feature conditioning, not a deterministic denoiser.

```mermaid
flowchart LR
  D["PTB-XL / WFDB ECG records"] --> P["Notebook preprocessing<br/>filter, R-peak windows, labels"]
  P --> S["Five-class patient-level split<br/>65 samples × 12 leads"]
  S --> B["Softmax baseline"]
  S --> E["Evidential classifier<br/>Dirichlet outputs"]
  S --> A["Synthetic quality variants<br/>train/validation"]
  A --> Q["Quality branch"]
  S --> Q
  Q --> F["FiLM-style feature conditioning"]
  F --> H["Evidential diagnostic head"]
  B --> R["Saved metrics and<br/>synthetic degradation analyses"]
  E --> R
  H --> R
  R --> T["Host TensorFlow Lite<br/>compression experiments"]
  HW["Separate single-lead hardware prototype"] -. "not connected to QCE" .-> T
```

The system diagram describes notebook-level research paths, not a reproducible command-line pipeline. See [execution order and dependencies](./docs/NOTEBOOK_EXECUTION_ORDER.md) before attempting to rerun experiments.

## Selected saved results

The table below transcribes the saved comparison in [`macro_scores_all_models.csv`](./ECG_QCE_Project/results/tables/macro_scores_all_models.csv). It is a **snapshot from stored outputs**, not an independently rerun or canonical final benchmark.

| QCE model | Accuracy | Macro-F1 | ECE |
|---|---:|---:|---:|
| Softmax baseline | 0.7444 | 0.7460 | 0.0255 |
| Evidential-only | 0.6958 | 0.6957 | 0.0657 |
| Quality-conditioned evidential | 0.6799 | 0.6805 | 0.0756 |

The clean-condition saved table does **not** show the QCE model outperforming the baseline on these metrics. Under synthetic degradation, the saved curves show accuracy and calibration changing with noise severity; the relative behavior varies by model and severity. These experiments do not establish robustness to real-world acquisition artifacts.

The saved dataset summary records five classes (`NORM`, `MI`, `STTC`, `CD`, `HYP`), 23,531 clean training beats, 4,960 validation beats, and 4,996 test beats from 1,981 / 425 / 425 patients, respectively. These are stored summary values, not counts independently regenerated in this review. The quality-conditioned metrics table reports **0.9956 validation accuracy for the synthetic quality-tier branch**; this measures recognition of perturbation labels assigned by the experiment, not clinical ECG-quality detection.

The saved compressed artifacts are reported as 40.87 KB for the INT8 baseline, 45.11 KB for the dynamic-range evidential model, and 51.98 KB for the dynamic-range quality-conditioned model. These are artifact-size results, not evidence of deployment on an MCU.

### Results that need reconciliation

- [`baseline_metrics.csv`](./ECG_QCE_Project/results/tables/baseline_metrics.csv) reports baseline accuracy **0.6803** and macro-F1 **0.6800**, whereas `macro_scores_all_models.csv` and the zero-noise row of `calibration_under_degradation.csv` report baseline accuracy **0.7444**. The baseline outputs cannot be treated as one reconciled run.
- The QCE source contains more than one `model_backbone.py` definition with different padding, batch-normalization, and dense-head configurations. Checkpoint-to-source provenance is not established by the saved files alone.
- Compression and latency measurements are from the saved TensorFlow Lite/host workflow. They are not measurements of the five-class model running on a microcontroller.
- The separate ESP32-S3 report contains board-performance claims, but a build record and captured serial log are not available here. Treat those numbers as report-stated, not independently reproduced.

### Figures

These are aggregate, saved visualizations. They are not fresh experiment runs.

**Accuracy and ECE under synthetic Gaussian degradation**

![Saved accuracy and calibration curves under Gaussian noise](./ECG_QCE_Project/results/figures/combined_degradation_plots.png)

**Host-side compression summary**

![Saved host-side TensorFlow Lite compression summary](./ECG_QCE_Project/results/figures/compression_summary_panel.png)

**Uncertainty distributions by synthetic quality and diagnostic group**

![Saved uncertainty distributions for clean/noisy and normal/abnormal groups](./ECG_QCE_Project/results/figures/quality_vs_pathology_boxplot.png)

## Repository guide

| Path | Contents |
|---|---|
| [`01_Binary_Classification/`](./01_Binary_Classification/) | Binary ECG preprocessing and model-comparison notebooks, with annotated reading copies under `refined/`. |
| [`02_Quality_Conditioned_Learning/`](./02_Quality_Conditioned_Learning/) | Five-class preprocessing, synthetic quality augmentation, and quality-conditioned model notebooks. |
| [`03_Evidential_Learning/`](./03_Evidential_Learning/) | Evidential model training notebook and refined reading copy. |
| [`04_TinyML_Optimisation/`](./04_TinyML_Optimisation/) | Pruning and TensorFlow Lite experiments for separate binary and QCE workflows. |
| [`05_Model_Evaluation/`](./05_Model_Evaluation/) | Baseline evaluation and degradation/calibration-metric notebooks. |
| [`06_Experimental_Extensions/`](./06_Experimental_Extensions/) | Robustness, explainability, and quality-versus-pathology analyses. |
| [`ECG_QCE_Project/`](./ECG_QCE_Project/README.md) | QCE helper code, saved metrics, aggregate plots, checkpoints, and processed arrays. Patient-linked arrays and model artifacts are excluded by `.gitignore`; do not publish them without review. |
| [`ECG_hardware/`](./ECG_hardware/docs/HARDWARE_ARCHITECTURE.md) | Separate acquisition and single-lead INT8/TFLite Micro prototype; see its architecture documentation. |
| [`07_Documentation/`](./07_Documentation/) and [`docs/`](./docs/) | Research documentation, execution notes, inventory, and migration records. |

The [notebook execution guide](./docs/NOTEBOOK_EXECUTION_ORDER.md) distinguishes logical data dependencies from actual notebook execution history. Numbered filenames are navigation aids, not proof that notebooks can run sequentially without intervention.

### Research documentation

- [Complete notebook inventory](./docs/COMPLETE_NOTEBOOK_INVENTORY.md)
- [Research component map](./docs/RESEARCH_COMPONENT_MAP.md)
- [Notebook migration log](./docs/NOTEBOOK_MIGRATION_LOG.md)
- [Execution flow](./docs/EXECUTION_FLOW.md)
- [Duplicate and version analysis](./docs/DUPLICATE_AND_VERSION_ANALYSIS.md)
- [Hardware architecture and experiment flow](./ECG_hardware/docs/HARDWARE_ARCHITECTURE.md)

### Suggested reading path

These are entry points into the separate notebook branches, not a guarantee of sequential `Run All` execution:

1. [QCE preprocessing and synthetic quality augmentation](./02_Quality_Conditioned_Learning/refined/01_qce_preprocessing_and_quality_augmentation_refined.ipynb)
2. [Softmax baseline evaluation](./05_Model_Evaluation/refined/01_qce_baseline_training_and_evaluation_refined.ipynb)
3. [Evidential model training](./03_Evidential_Learning/refined/01_evidential_model_training_refined.ipynb)
4. [Quality-conditioned model training](./02_Quality_Conditioned_Learning/refined/02_quality_conditioned_model_training_refined.ipynb)
5. [Calibration metrics under degradation](./05_Model_Evaluation/refined/02_qce_calibration_under_degradation_refined.ipynb)
6. [QCE pruning and TensorFlow Lite conversion](./04_TinyML_Optimisation/refined/01_qce_pruning_and_tflite_conversion_refined.ipynb)

## Running the research

There is no complete, pinned root dependency file or verified end-to-end command. Notebook cells include historical Google Colab paths and runtime-specific setup. Do not use **Run All** until data paths, dependencies, and shared helper-module/checkpoint versions are reconciled.

For exploration, create an isolated Python environment and install the dependencies required by the specific notebook you intend to run. The project imports TensorFlow/Keras, NumPy, pandas, SciPy, scikit-learn, WFDB, NeuroKit2, Matplotlib, and other optional analysis packages. Compatible versions depend on the notebook and platform; the unpinned hardware requirements file is not a full research environment specification.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install jupyter numpy pandas scipy scikit-learn matplotlib tensorflow wfdb neurokit2
python -m jupyter lab
```

This is an illustrative starting point, **not a tested lockfile**. Review notebook install cells and framework compatibility before installation.

### Dataset access and privacy

The main experiments refer to PTB-XL. Obtain it from the [official PhysioNet dataset page](https://physionet.org/content/ptb-xl/1.0.3/) and follow its current access and reuse terms. Notebook paths do not consistently match the current repository layout; configure input/output paths and verify the resulting cohort and split before running.

ECG waveforms and patient-linked arrays are sensitive health data. The local `ECG_QCE_Project/data/` directory contains processed arrays, including patient-ID arrays. Raw data and derived artifacts are not approved for redistribution merely because the repository is intended for a private GitHub portfolio. The root `.gitignore` is configured to exclude local arrays and model checkpoints when they are untracked; ignore rules do not remove files already tracked by Git. Review the complete staged diff before any upload.

## Limitations and current status

- The saved metrics contain unresolved run/version conflicts; no single canonical final benchmark is asserted.
- Binary data are split at the beat level, which can allow record/patient leakage.
- Synthetic quality tiers are not clinical signal-quality annotations.
- No external-site or prospective clinical validation is documented.
- The repository remains notebook-driven, with stale paths and mutable helper definitions; there is no verified end-to-end rerun.
- QCE host-side TFLite results do not demonstrate TFLite Micro compatibility or on-device performance.
- The hardware prototype is a separate single-lead classifier and fixed-record firmware replay, not live inference with the QCE model.
- Data provenance, redistribution permission, a complete dependency lock, and project licensing require review before publication.
- The migration log documents original notebook locations and archive destinations. Verify that every original archive is present in the current working tree before claiming archival completeness.

This is a research prototype and should not be interpreted as a clinically validated or deployable cardiac screening system.

## Academic references

1. Wagner, P. et al. (2020). PTB-XL: A large publicly available ECG dataset. *Scientific Data*. [doi:10.1038/s41597-020-0495-6](https://doi.org/10.1038/s41597-020-0495-6).
2. Wagner, P. et al. (2022). PTB-XL, a large publicly available electrocardiography dataset (version 1.0.3). *PhysioNet*. [doi:10.13026/kfzx-aw45](https://doi.org/10.13026/kfzx-aw45).
3. Sensoy, M., Kaplan, L., & Kandemir, M. (2018). Evidential deep learning to quantify classification uncertainty. [arXiv:1806.01768](https://doi.org/10.48550/arXiv.1806.01768).
4. Perez, E. et al. (2018). FiLM: Visual reasoning with a general conditioning layer. *AAAI*. [doi:10.1609/aaai.v32i1.11671](https://doi.org/10.1609/aaai.v32i1.11671).

## Citation

Project author metadata, release version, DOI, and repository URL have not been established in the inspected files. Do not cite the submitted manuscript as a published paper. When citing the experiments, identify the specific notebook, saved result table, dataset version, and run provenance; cite PTB-XL and relevant method papers separately.
