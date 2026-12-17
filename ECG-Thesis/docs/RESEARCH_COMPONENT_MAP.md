# Research Component Map

## Repository-wide organization

The current workspace contains two principal research implementations, organized into topic folders:

1. **Binary beat-level classifier track:** preprocessing/training notebooks in `01_Binary_Classification/`, with robustness, explainability, and pruning extensions in `04_TinyML_Optimisation/` and `06_Experimental_Extensions/`.
2. **Five-class quality-conditioned evidential track:** notebooks across `02_Quality_Conditioned_Learning/`, `03_Evidential_Learning/`, `04_TinyML_Optimisation/`, `05_Model_Evaluation/`, and `06_Experimental_Extensions/`; shared helpers and saved artifacts are under `ECG_QCE_Project/`.

The original notebook audit covered 14 binary/QCE notebooks. Their historical source locations are mapped to current organized copies in the [migration log](NOTEBOOK_MIGRATION_LOG.md). A separate `ECG_hardware/` component has since been restored and organized; its acquisition scripts, ESP32-S3 sketches, INT8 model, and evidence boundaries are summarized below and documented in the [hardware architecture](../ECG_hardware/docs/HARDWARE_ARCHITECTURE.md) and [hardware inventory](../ECG_hardware/docs/HARDWARE_FILE_INVENTORY.md). The hardware branch is separate from the main binary CNN and QCE/evidential implementations.

```mermaid
flowchart LR
    subgraph BIN["A. Binary classification"]
      BP["binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb"]
      BC["BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb<br/>CNN / TinyML CNN / CNN-LSTM / ResNet"]
      BE["Evaluation, explainability, robustness"]
      BO["binary_1dTinyML_CNN/*.keras and plots"]
      BP --> BC --> BE --> BO
    end
    subgraph QCE["B/C. Five-class quality-conditioned evidential"]
      QP["Notebook1_preprocessing.ipynb<br/>PTB-XL, patient split, 12-lead beats"]
      QA["synthetic quality variants / labels"]
      QB["Notebook2 softmax baseline"]
      QE["Notebook3 evidential"]
      QQ["Notebook4 quality-conditioned evidential"]
      QR["Notebook5-6 robustness, calibration metrics,<br/>quality/pathology statistics"]
      QX["Explainability"]
      QT["Compression notebook<br/>prune -> TFLite host evaluation"]
      QO["ECG_QCE_Project/data, checkpoints,<br/>results/tables and results/figures"]
      QP --> QB
      QP --> QE
      QP --> QA --> QQ
      QB --> QR
      QE --> QR
      QQ --> QR
      QB --> QX
      QE --> QX
      QQ --> QX
      QB --> QT
      QE --> QT
      QQ --> QT
      QR --> QO
      QX --> QO
      QT --> QO
    end
```

The flow is notebook-driven, not a production pipeline. Both branches use beat arrays shaped like `(N,65,12)`, but their labels, normalization, splits, architectures, and stored results differ.

### Restored hardware component (separate branch)

The restored hardware work adds an acquisition path and a separate binary single-lead deployment experiment:

```mermaid
flowchart LR
  A["AD8232"] --> B["ESP32-S3 acquisition sketch<br/>GPIO 4, nominal 250 Hz"]
  B --> C["Serial recorder -> ecg_rest_01.csv"]
  C --> D["Offline analysis and one-record preprocessing"]
  E["Separate 30-record, 65-sample dataset"] --> F["Per-record normalization / split / augmentation"]
  F --> G["Dense(16) -> Dense(8) -> 2-class softmax"]
  G --> H["Full INT8 TFLite"]
  H --> I["TFLite Micro fixture replay on ESP32-S3"]
```

The 30-record model branch does not consume the acquisition CSV. Its firmware replays a static header fixture; it is not a live sensor-to-prediction pipeline. The fixture contains original `X`, while training uses `X_normalized`, so the deployment preprocessing needs reconciliation. See [hardware execution flow](../ECG_hardware/docs/HARDWARE_ARCHITECTURE.md) and [hardware migration findings](../ECG_hardware/docs/MIGRATION_REPORT.md).

## Category map

### A. Binary classification

**Implementation:** `binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb`, followed by `BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb`.

- Source: PTB-XL metadata and WFDB recordings; binary preprocessing uses an `extract_label` helper that selects the first SCP code in each record. `NORM` maps to class 0, every other selected label to class 1.
- Sampling: at most 250 records per class are selected; beats inherit the record label.
- Signal preparation: fourth-order 0.5–40 Hz Butterworth `filtfilt`, R-peaks on Lead II with NeuroKit2, 0.25 s pre-/0.40 s post-R windows over all 12 leads, per-beat/per-lead z-score.
- The code balances beat samples and uses `train_test_split` on beats. It does not show patient-group separation.
- Saved binary models in the current folder: `cnn_model.keras`, `tinyml_model.keras`, `cnn_lstm.keras`, `resnet.keras`. All inspected configs have a single sigmoid output.

### B. Quality-conditioned learning

**Primary model:** `Quality-Conditioned-Evidential-Model/Notebook4_Qualityconditioning branch.ipynb`, which defines `build_quality_conditioned_model` in a `%%writefile` cell and trains a dual-output network.

- Quality supervision is synthetic: severity labels are assigned by construction to clean, mild-noise, and severe-noise variants. The quality labels are not clinician-assigned annotations.
- The quality branch predicts three probabilities. Those probabilities feed `film_gamma` and `film_beta`; the diagnostic features are multiplied by gamma and shifted by beta before the evidential diagnostic head.
- The combined loss is evidential diagnostic loss plus 0.3 times categorical quality cross-entropy.
- Notebook5 probes the learned quality branch under pure noise and combined degradation. Notebook6 compares uncertainty shifts. The explainability notebook tests clean/noisy Grad-CAM stability.
- This is learned feature conditioning; it is not a deterministic denoiser, signal-restoration model, or separately deployed quality gate.

### C. Evidential learning

**Implementation:** `Quality-Conditioned-Evidential-Model/Notebook3.ipynb` and `ECG_QCE_Project/src/{evidential_layer.py,losses.py}`.

- `EvidentialLayer` returns `alpha = softplus(dense(features)) + 1`.
- `alpha_to_probs` computes the Dirichlet mean `alpha / sum(alpha)`.
- `uncertainty_from_alpha` computes `K / sum(alpha)`.
- `evidential_loss` combines expected squared error and an annealed Dirichlet KL term.
- Notebook3 trains the evidential-only model with a custom GradientTape loop and selects checkpoints on validation accuracy. Notebook4 uses the same diagnostic head in the QC model.
- Notebook5 and Notebook6 evaluate uncertainty under synthetic degradations and grouped comparisons.

### D. Model training and evaluation

| Branch | Training | Evaluation |
|---|---|---|
| Binary | Baseline CNN: 20 epochs, batch 32; TinyML CNN: up to 40 epochs, batch 16, early stopping and LR reduction; CNN-LSTM and ResNet: up to 30 epochs, batch 32 | Accuracy, classification reports/confusion matrices, ROC/PR AUC, sensitivity/specificity, bootstrap intervals, paired McNemar/DeLong analyses, decision curves, calibration, model-size/latency outputs |
| QCE softmax baseline | Adam/categorical cross-entropy, batch 64, maximum 500 epochs, validation checkpointing/early stopping/LR reduction in Notebook2 | Five-class accuracy, macro metrics, confusion matrix, ECE, Brier, macro OVR ROC-AUC |
| QCE evidential | Adam custom loop, batch 32, maximum 100 epochs, KL annealing, validation-accuracy checkpoint and early stop | Same diagnostic metrics, plus Dirichlet uncertainty correct/incorrect summaries |
| QCE QC | Adam custom loop on synthetic quality-augmented train/validation arrays, batch 32, maximum 100 epochs, joint loss | Diagnostic metrics, quality validation accuracy, quality predictions on clean test set, uncertainty summary |

Saved tables and notebook output objects document prior measurements. Several tables disagree about the baseline run; see `DUPLICATE_AND_VERSION_ANALYSIS.md`.

### E. TinyML optimization

- **Binary model architecture/efficiency:** compact CNN contrasted with a larger CNN, CNN-LSTM, and ResNet; parameter counts, file sizes, inference timing, and throughput are computed in the long comparison notebook.
- **Binary pruning:** `Pruning,_Quantization_&Edgedeployment.ipynb` defines `prune_weights_safe`, then evaluates the pruned model.
- **QCE pruning:** compression notebook zeros small Conv1D/Dense kernel values, targeting 40% sparsity, then fine-tunes for five epochs.
- None of these notebooks alone proves an MCU-ready implementation. Unstructured zero weights do not necessarily reduce dense-kernel latency or binary model size without sparse-aware conversion/runtime support.

### F. Quantization and deployment

- The QCE compression notebook attempts baseline INT8 with representative examples and uses dynamic-range conversion for evidential and QC models. It evaluates exported files through the host `tf.lite.Interpreter`.
- The binary optimization notebook converts its pruned model to TensorFlow Lite and uses a host interpreter for a sample/test evaluation.
- Those main binary/QCE notebook paths remain host-side. The separate restored hardware folder has an ESP32-S3/TFLite Micro sketch, but it runs a fixed 30-record fixture and is not connected to the main binary CNN or QCE models. No exact board/library build manifest or saved serial log is present.
- Current saved QCE TFLite artifacts are `ECG_QCE_Project/checkpoints/compressed/{baseline_compressed,evidential_compressed,quality_conditioned_compressed}.tflite`.

### G. Experimental extensions

- Binary: noise, scale, shift, and stress tests; Smooth Grad-CAM; ordinary Grad-CAM; bootstrap confidence intervals; McNemar and DeLong tests; decision-curve analysis; ECE/Brier/sensitivity/specificity.
- QCE: continuous noise sweeps; matched degradation tiers; uncertainty versus quality/pathology effect sizes and Mann–Whitney tests; Grad-CAM stability versus uncertainty; compression feasibility.
- These are separate experimental analyses, not evidence of prospective validation.

### H. Results and visualizations

- QCE: `ECG_QCE_Project/results/tables/` contains 18 CSV tables; `results/figures/` contains 25 PNG figures. Data arrays and model checkpoints are in `ECG_QCE_Project/data/processed/` and `checkpoints/`.
- Binary: four `.keras` files and training/performance PNG/PDFs are stored in `binary_1dTinyML_CNN/`; notebook outputs contain additional tables and plots that are not all committed as standalone files.
- The existing files establish stored artifacts, not which source revision generated every value.

## Cross-cutting missing or unsupported components

- No current real-time streaming inference entry point.
- No complete raw-waveform-to-QCE-prediction function outside interactive notebook variables.
- No live sensor-to-classifier path; the separate hardware inference sketch only replays fixed records.
- No independent quality annotation source.
- No test suite for preprocessing, model signatures, class ordering, uncertainty outputs, or deployment quantization.
- No root dependency lock or run configuration tying source to artifacts.
