# Execution Flow: ECG Input to Prediction

## Scope and evidence standard

This document traces the implementation found in the notebooks, Python modules, saved outputs, and the previous repository audit. It distinguishes:

- **Current code:** source files and notebooks present in the current workspace.
- **Saved-output evidence:** notebook output objects and CSV/checkpoint artifacts show that a stage ran at some point, but do not necessarily prove the current source produced that output.
- **Restored hardware evidence:** a separate `ECG_hardware/` component is now present and organized. Its current flow is summarized below and documented in [`ECG_hardware/docs/HARDWARE_ARCHITECTURE.md`](../ECG_hardware/docs/HARDWARE_ARCHITECTURE.md). It remains separate from the QCE and binary CNN paths.

The notebook `execution_count` field is only a per-kernel counter. It does not create a repository-wide chronology, and several cells retain outputs while their execution counter is `null`. Some notebook cells were also run out of source order. Accordingly, the evidence below identifies recorded cell order and outputs but does not claim that every current cell version generated the retained artifacts.

The principal thesis implementation remains a five-class, 12-lead QCE experiment. The binary-comparison and restored single-lead hardware experiments are separate tracks. Their scores and model weights must not be conflated with QCE.

## End-to-end flow at a glance

```mermaid
flowchart TD
    subgraph QCE["Current QCE research path (notebook-driven)"]
        A["PTB-XL metadata and WFDB records<br/>project_files/raw_data/"]
        B["Notebook1_preprocessing.ipynb<br/>single-superclass selection<br/>patient-level split"]
        C["WFDB read -> Butterworth bandpass<br/>Lead-II R-peaks -> 65 x 12 beat windows"]
        D["Train-derived per-lead normalization<br/>diagnosis LabelEncoder"]
        E["Synthetic quality augmentation<br/>clean / mild / severe; 3 copies per beat"]
        F["Notebook2.ipynb<br/>softmax CNN"]
        G["Notebook3.ipynb<br/>evidential CNN"]
        H["Notebook4_Qualityconditioning branch.ipynb<br/>quality head + FiLM + evidential head"]
        I["Notebook5_calibrationunderdegradation.ipynb<br/>test-set noise sweeps, ECE/Brier/uncertainty"]
        J["Notebook6_QualityvsPathology.ipynb<br/>matched clean/noisy x normal/abnormal analysis"]
        K["Explainability.ipynb<br/>Grad-CAM analysis"]
        L["Compression, Post-Compression Calibration,<br/>and Feasibility.ipynb"]
        M["Saved arrays, checkpoints,<br/>CSV tables, plots, TFLite files"]
        A --> B --> C --> D --> E
        D --> F
        E --> H
        D --> G
        F --> I
        G --> I
        H --> I
        G --> J
        H --> J
        F --> K
        G --> K
        H --> K
        F --> L
        G --> L
        H --> L
        I --> M
        J --> M
        K --> M
        L --> M
    end
    subgraph LEGACY["Separate legacy binary experiment"]
        P["project_files/ECG-Thesis-Data Preprocessing-DataCreation.ipynb"]
        Q["project_files/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb"]
        R["project_files/Pruning, robustness,<br/>and Grad-CAM notebooks/reports"]
        P --> Q --> R
    end
    subgraph HW["Restored, separate hardware experiments"]
        U["AD8232 + ESP32-S3 acquisition sketch"]
        V["record_ecg.py -> restricted CSV"]
        W["analyze_ecg.py / one-record preprocessing"]
        HW0["Separate 30-record model dataset"]
        HW1["65-sample normalization / split / augmentation"]
        HW2["Dense binary softmax model -> INT8 TFLite"]
        HW3["ecg_model.h + recorded_ecg.h"]
        X["ESP32-S3 TFLite Micro<br/>fixed-record replay"]
        U --> V --> W
        HW0 --> HW1 --> HW2 --> HW3 --> X
    end
```

The diagram shows documented relationships, not a fully automated launcher. The hardware acquisition path and model path are separate: acquisition writes a CSV, while firmware evaluates a fixed array of 30 records from a header. No sensor-to-inference connection is implemented.

## Stage-by-stage trace

### 1. Dataset loading and cohort selection

**Implementation:** `../Notebook1_preprocessing.ipynb`, cells 0–3 and 5.

- Cell 0 mounts Google Drive with `drive.mount('/content/drive')`.
- Cell 1 sets `RAW_BASE` to `/content/drive/MyDrive/ECG-Thesis/project_files/raw_data/` and output paths under `ECG_QCE_Project/`.
- Cell 2 reads `ptbxl_database.csv` and `scp_statements.csv`, maps SCP codes to diagnostic superclasses with `aggregate_diagnostic`, and retains records with exactly one superclass.
- Cell 3 sets `NUM_RECORDS_PER_CLASS = 600`, selects records, groups by patient, and performs train/validation/test splitting using `train_test_split`. Its saved output reports 1,981/425/425 patients and 2,059/438/438 records before later signal-read failures.
- Cell 5, `build_beat_dataset(meta_subset, base_path, verbose=True)`, reads each `filename_lr` with `wfdb.rdsamp`. It obtains each record's sampling frequency from the WFDB metadata and returns beat arrays, diagnostic labels, patient IDs, and ECG record IDs. Exceptions, absent peaks, and empty beat windows are counted/skipped.

**Inputs:** PTB-XL-style metadata, SCP statement mapping, low-resolution WFDB records.  
**Outputs:** metadata subsets by patient split; then arrays of filtered beat candidates, labels, patient IDs, and record IDs.  
**Next:** filtering, peak detection, and segmentation in the same notebook.

**Recorded output evidence:** cell 9 reports 2,036/432/432 processed records, 23/6/6 failed or skipped records, and 23,531/4,960/4,996 beats for train/validation/test. These are notebook output values, not a fresh run.

### 2. Filtering, peak detection, and beat segmentation

**Implementation:** `../Notebook1_preprocessing.ipynb`, cells 4–5.

- `bandpass_filter_multilead(signal, fs, lowcut=0.5, highcut=40, order=4)` builds a fourth-order Butterworth bandpass and applies `scipy.signal.filtfilt` separately to every lead.
- `build_beat_dataset` selects lead index 1 (Lead II), calls `neurokit2.ecg_peaks`, and uses `ECG_R_Peaks`.
- `segment_beats_multilead(ecg_signal, r_peaks, fs, pre=0.25, post=0.40)` slices every lead from `r - int(0.25*fs)` up to (but not including) `r + int(0.40*fs)`. Windows crossing signal boundaries are omitted.
- The stored dataset shape is `(N, 65, 12)`, consistent with 100 Hz records and the 0.65-second window.

**Inputs:** a WFDB record with its sampling rate.  
**Outputs:** filtered, multi-lead beat windows with the source record's diagnosis/patient identifiers.  
**Next:** global normalization and class-index encoding.

No separate, reusable preprocessing module exists in the current tree; these functions are notebook-local.

### 3. Normalization, label encoding, and saved splits

**Implementation:** `../Notebook1_preprocessing.ipynb`, cells 10–13.

- `compute_global_lead_stats(X_beats)` flattens time and beat dimensions and computes one mean and standard deviation per lead, with zero standard deviations replaced by 1.
- `normalize_beat_global` applies `(beat - means) / stds`. The cell comments specify that statistics are fit using training beats only and then applied unchanged to validation and test.
- `LabelEncoder` maps the five classes. Retained output shows `CD=0`, `HYP=1`, `MI=2`, `NORM=3`, `STTC=4`.
- Cells 12–13 save `X_*_clean.npy`, `y_diag_*_clean.npy`, `pid_*.npy`, and `label_encoder.pkl`; the clean-save code appears twice.

**Inputs:** raw filtered beats and labels from the preceding stage.  
**Outputs:** normalized clean train/validation/test arrays, integer diagnosis labels, patient IDs, and label encoder.  
**Next:** baseline and evidential training use the clean arrays; the QC model additionally uses augmented arrays.

The current notebook has saved outputs for cells 10–13, but their `execution_count` values are `null`. The outputs and corresponding files show that these steps ran at some time; the exact execution sequence and source revision are not recoverable from the counters.

### 4. Signal-quality labels and quality-conditioned input

**Implementation:** `../Notebook1_preprocessing.ipynb`, cells 14–18; training use in `../Notebook4_Qualityconditioning branch.ipynb`, cells 1 and 6–7.

`make_quality_variant(beat, severity, rng)` leaves the diagnostic label unchanged and constructs three targets:

| Quality class | Perturbation in notebook source |
|---|---|
| 0, clean | Copy of the normalized beat |
| 1, mild | Gaussian noise with standard deviation 0.05 |
| 2, severe | Gaussian noise with standard deviation 0.15, random amplitude scale in 0.7–1.3, and circular time shift in −5…5 samples |

`build_quality_augmented_set(X, y_diag, seed)` makes all three variants of each beat, repeats its diagnostic label, assigns the quality label, and shuffles the result. It is called for train with seed 42 and validation with seed 123; the test set remains clean in this preprocessing path.

**Important reproducibility detail:** the helper calls `np.random.normal` without passing the local `default_rng`. Thus the seed passed to `build_quality_augmented_set` controls the permutation and scale/shift draws, but does not by itself control the Gaussian noise draws.

**Important modeling detail:** quality labels are generated from these synthetic transformations. They are not independent human-annotated signal-quality labels, and this stage is not a separate raw-signal quality gate.

**Recorded evidence:** cells 16–17 have outputs despite null execution counters; the output says train shape `(70593, 65, 12)`, validation shape `(14880, 65, 12)`, and equal counts for the three synthetic quality labels. `Notebook4` cell 1 successfully loads the saved augmented arrays according to its output.

### 5. Feature extraction and diagnostic architectures

**Implementations:** `../ECG_QCE_Project/src/model_backbone.py`, `../ECG_QCE_Project/src/evidential_layer.py`, and `../Notebook2.ipynb` / `../Notebook3.ipynb` / `../Notebook4_Qualityconditioning branch.ipynb`.

There is no hand-engineered feature-extraction stage between preprocessing and classification. Feature extraction is the learned CNN forward pass:

1. `Conv1D(16, kernel=5, ReLU, same)` → batch normalization.
2. `Conv1D(32, kernel=3, ReLU, same)` → batch normalization → `MaxPooling1D(2)`.
3. `Conv1D(64, kernel=3, ReLU, same)` → batch normalization.
4. `Conv1D(64, kernel=3, ReLU, same)` → batch normalization.
5. `GlobalAveragePooling1D(name="shared_features")`.

The baseline head in the current notebook-written helper is Dense(64, ReLU) → Dropout(0.3) → Dense(5, softmax). Its output is a five-class probability vector.

The evidential head is Dense(64, ReLU) → Dropout(0.3) → `EvidentialLayer`. The layer applies a Dense projection, `softplus`, then adds 1, yielding Dirichlet concentrations `alpha >= 1`.

The quality-conditioned model attaches a quality head to the shared feature vector: Dense(16, ReLU) → Dense(3, softmax). The predicted quality probabilities feed two Dense projections (`film_gamma`, initialized with zero kernel/one bias; `film_beta`, initialized with zero kernel/zero bias). The diagnostic feature is `features * gamma + beta`, followed by Dense(64, ReLU) → Dropout(0.3) → evidential head. The Keras model returns `[alpha, quality_probs]`.

**Outputs:** baseline softmax probabilities; evidential alpha; or QC alpha plus quality probabilities.  
**Next:** training losses and then class decision/uncertainty derivation.

#### Module writer collision and baseline mismatch

- `Notebook2.ipynb` cell 3 (`execution_count=4`) uses `%%writefile` to overwrite `ECG_QCE_Project/src/model_backbone.py` with a baseline-only builder. Cell 5 (`execution_count=6`) instantiates the model; cell 4 (`execution_count=9`) trains it. This is evidence that the builder cell was run before training, despite appearing after the training cell in notebook source order.
- `Notebook4_Qualityconditioning branch.ipynb` cell 2 also overwrites that same file, this time with baseline, evidential, and QC builders. It then reloads the module and constructs the QC model.
- `Notebook3.ipynb` imports `build_evidential_model` from that module. Its saved output reports a successful fresh build with 26,293 parameters, so a compatible module existed at that point. The notebook set does not establish one safe global run order for these file-writing cells.
- The saved `baseline_final.keras` configuration and `baseline_metrics.csv` parameter count do not match the current notebook-written baseline source. The Keras config has a `valid` convolution stack and Dense(32) head; the current notebook-written builder uses same padding, additional normalization, and Dense(64). `baseline_metrics.csv` reports 23,669 parameters, while the current evidential builder reports 26,293. Treat baseline comparisons as run/source ambiguous until reconciled.

### 6. Training and validation

#### Softmax baseline

**Implementation:** `../Notebook2.ipynb`, cells 2–5 and 4 (fit).

- Loads clean `X_train`, `X_val`, `X_test` and diagnosis labels from `data/processed`; one-hot encodes the labels.
- Compiles with Adam at learning rate 0.001, categorical cross-entropy, and accuracy.
- Calls `model.fit` with clean training data, clean validation data, batch size 64, maximum 500 epochs, `ModelCheckpoint` on `val_accuracy`, `EarlyStopping` on `val_loss` with patience 15 and restored best weights, and `ReduceLROnPlateau` on `val_loss`.
- Although the fit cell is source cell 4, its saved execution counter (9) is later than model construction in cell 5 (counter 6).

#### Evidential model

**Implementation:** `../Notebook3.ipynb`, cell 8 custom training loop.

- Uses clean train/validation arrays, one-hot labels, batch size 32, maximum 100 epochs, Adam 0.001, and shuffle seed 42 for the training dataset.
- Uses `evidential_loss`: expected squared-error term (including Dirichlet variance) plus KL regularization, with KL weight annealed to `lam_max=0.3`.
- Computes validation diagnostic accuracy from `alpha_to_probs(alpha)`; saves the best weights by validation accuracy and early-stops after 15 non-improving epochs.
- Reloads the best weights before test evaluation.

#### Quality-conditioned model

**Implementation:** `../Notebook4_Qualityconditioning branch.ipynb`, cells 6–7.

- Uses quality-augmented train and validation sets with diagnostic and quality one-hot targets, batch size 32, and shuffle seed 42.
- Trains with `joint_loss = evidential_loss + 0.3 * categorical_crossentropy(quality_target, quality_probs)`, Adam 0.001, and maximum 100 epochs.
- Selects/saves weights based on validation diagnostic accuracy, with patience 15. It also tracks quality accuracy on the synthetically augmented validation set.

**Saved training evidence:** baseline fit cell has a retained output; evidential and QC custom-loop cells have epoch-log outputs and resulting checkpoint files. Current output artifacts do not contain a complete run manifest or a globally ordered training transcript.

### 7. Prediction and uncertainty

**Implementations:** `../ECG_QCE_Project/src/losses.py`; test-time code in QCE notebooks; there is no standalone current `predict_ecg.py` or equivalent.

- Softmax baseline: `model.predict(X)` → class probabilities → `argmax` for the diagnostic class. The baseline does not provide an evidential uncertainty measure.
- Evidential: `model.predict(X)` → alpha; `alpha_to_probs(alpha)` returns `alpha / sum(alpha)`; predicted class is `argmax` of these mean probabilities.
- Evidential uncertainty: `uncertainty_from_alpha(alpha)` returns `K / S`, where `K` is number of classes and `S` is the row-wise sum of alpha. This is described in the source as Dirichlet vacuity.
- QC: `qc_model.predict(X)` returns `(alpha, quality_probs)`. Diagnostic prediction is `argmax(alpha / sum(alpha))`; the quality estimate is `argmax(quality_probs)`. The model uses quality probabilities to condition features before the diagnostic head, but the test-time notebook does not implement a separate reject/abstain threshold or a live quality-triggered preprocessing policy.

**Input constraint:** these notebook predictions consume already preprocessed, normalized `(N, 65, 12)` beats. There is no current, packaged function that takes a raw waveform through filtering, segmentation, normalization, and classification in one call.

### 8. Evaluation and calibration

**Implementations:** test-evaluation cells in `Notebook2.ipynb` (7–11), `Notebook3.ipynb` (11–12), and `Notebook4_Qualityconditioning branch.ipynb` (9–10); shared metrics in `../ECG_QCE_Project/src/metrics.py`.

The test notebooks calculate accuracy, macro precision/recall/F1, classification reports, confusion matrices, and calibration metrics. `evaluate_calibration` reports:

- ECE: bins maximum predicted confidence and compares mean confidence with accuracy.
- Multiclass Brier score: mean sum of squared differences from one-hot targets.
- Macro one-vs-rest ROC-AUC.

The notebooks save CSV metrics, prediction/alpha/uncertainty arrays, and confusion-matrix plots. The QCE processed dataset summary gives 4,996 clean test beats with 425 test patients; model test outputs use the same test beat count.

**Calibration distinction:** the project evaluates calibration; it does not implement a post-hoc calibration transform such as temperature scaling. A lower ECE in a table is not evidence that a fitted calibrator was applied.

### 9. Robustness and quality/pathology analysis

**Implementation:** `../ECG_QCE_Project/src/perturbations.py`; `../Notebook5_calibrationunderdegradation.ipynb`; `../Notebook6_QualityvsPathology.ipynb`.

- `apply_degradation` makes a copy of the input and can add Gaussian noise, apply a random scale, and circularly shift the time axis with `np.roll`.
- Notebook5 loads the three models and clean test set. Its continuous sweep uses noise standard deviations `[0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30]`, with scale and shift disabled for that sweep. It collects accuracy, ECE, Brier, mean evidential uncertainty, and the fraction classified as non-clean by the quality head.
- Notebook5 also defines clean/mild/severe combined tiers. Notebook6 uses a severe combined recipe (noise 0.15, scale 0.7–1.3, maximum shift 5) and compares clean/noisy with normal/abnormal groups. It calculates effect sizes and Mann–Whitney p-values.
- Explainability uses `compute_gradcam` in `Explainability.ipynb`; it computes gradients at the last Conv1D layer and interpolates the heatmap to beat length. Its QC stability experiment uses five sampled examples, correlated clean/noisy heatmaps, and compares uncertainty change.

These are synthetic perturbation analyses of the retained test array, not independent acquisition-device noise tests or clinical validation. Circular shifting wraps edge samples to the opposite end of the beat.

### 10. Pruning and TensorFlow Lite conversion

**Implementation:** cells 1–8 in `Compression, Post-Compression Calibration, and Feasibility.ipynb`.

1. Cell 0 loads the baseline Keras model and constructs evidential/QC models from current source, loading the respective best weights.
2. `magnitude_prune(model, sparsity=0.4)` clones each model and zeroes weights below the 40th percentile of absolute kernel magnitude in every Conv1D/Dense layer. `compute_sparsity` measures zeros in those kernels. This is unstructured weight zeroing, not a structured channel-pruning procedure.
3. Cell 2 fine-tunes the pruned baseline and evidential models for five epochs on clean training data, and the QC model for five epochs on the quality-augmented data. Learning rate is 0.0001 and batch size is 32.
4. `convert_tflite` uses `tf.lite.TFLiteConverter.from_keras_model` and `Optimize.DEFAULT`. It attempts INT8 conversion for the baseline using up to 200 representative examples and allows built-in/non-INT8 fallback ops. It forces dynamic-range quantization for evidential and QC models (`try_int8=False`); the notebook comment says INT8 broke the softplus evidence computation.
5. `tflite_predict` creates a TensorFlow Lite `Interpreter`, allocates tensors, sets each input tensor, invokes one beat at a time, and collects output tensors. `evaluate_tflite` derives diagnostic probabilities/uncertainty and compares pre/post conversion.
6. `measure_latency` times tensor assignment plus `interpreter.invoke` for one input over 100 repeats. It does not time model loading/allocation and does not specify an ESP32 device.
7. The notebook writes `pre_vs_post_compression.csv`, `latency_feasibility.csv`, `master_results_table.csv`, `compression_overhead.csv`, and plots.

**What the saved evidence establishes:** cells 1–3 have output objects despite null execution counters. Those outputs report approximately 40% kernel sparsity and successful exports: baseline INT8, evidential dynamic-range, and QC dynamic-range, at 40.87/45.11/51.98 KiB. Cells 6–8 also retain table outputs, and three compressed QCE `.tflite` files are currently present. Thus the stage ran at some point; the null counters mean its exact position in the notebook's execution history is unavailable.

**Inference caveats in the conversion notebook:** `tflite_predict` casts the input to the interpreter input dtype but does not explicitly apply the input tensor's quantization scale/zero point. The QC evaluator also selects `outs[1]` for diagnostic alpha because the notebook observed output ordering different from Keras. Confirm input dtype/quantization and output ordering against the actual TFLite signatures before relying on these evaluations.

### 11. Current final inference boundary

The current QCE implementation ends at notebook evaluation and host-side TFLite evaluation. It does not include:

- A live-signal inference service or command-line prediction script.
- A current acquisition-to-QCE connection.
- A single `raw ECG -> filter -> segment -> normalize -> predict` API.
- A clinical decision threshold, alert policy, or abstention policy.
- A current TensorFlow Lite Micro firmware path.

Consequently, repository evidence supports five-class beat-level experimental predictions and an offline TFLite evaluation, not an end-to-end real-time cardiac monitoring product.

## Separate legacy binary and restored hardware paths

### Legacy binary comparison

`../project_files/ECG-Thesis-Data Preprocessing-DataCreation.ipynb` and `../project_files/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb` form a separate older track. The saved `.keras` configurations in `../project_files/` show CNN, TinyML CNN, CNN-LSTM, and ResNet models with one sigmoid output. The preprocessing/comparison notebooks use their own data paths and exports. A stored `FileNotFoundError` in the comparison notebook refers to `project_files/usable_data/X_test.npy`. The source and outputs do not establish that this binary task feeds the five-class QCE checkpoints.

The pruning notebook `../project_files/Pruning,_Quantization_&Edgedeployment.ipynb` has source code, and `../model_pruned_final.h5` exists, but this does not prove which dataset/model version produced that file. Do not use its reports as evidence for QCE compression.

### Restored hardware execution path

The hardware files are now present under `../ECG_hardware/`. The acquisition sketch samples an AD8232 output on GPIO 4 at a nominal 250 Hz and writes timestamps and ADC values over serial. `record_ecg.py` reads COM5/115200 into `ecg_rest_01.csv`; `analyze_ecg.py` produces statistics and four plots. The single-record notebook separately filters and normalizes that CSV.

The independent model notebook trains a 30-record, 65-sample binary softmax classifier and exports fully INT8 TFLite. `ecg_model.h` is byte-identical to the local 5,288-byte `.tflite` file. Firmware registers six TFLite Micro operators, allocates a 32 KiB arena, and runs all 30 records from `recorded_ecg.h`; the main inference sketch does not read the ADC.

The notebook trains with per-record-normalized `X_normalized`, while its fixture export writes original `X`. The 30-record fixture includes records from training, validation, and test. The hardware report claims 30/30 and timing values but no serial capture is present. The data README describes patient/clinical ECGs, while notebook/firmware text calls the data synthetic. See [hardware results](../ECG_hardware/docs/HARDWARE_RESULTS.md) and [migration report](../ECG_hardware/docs/MIGRATION_REPORT.md).

## Execution order and commands

### What order is evidenced

There is no repository-level orchestrator or single script. The strongest available evidence is:

1. **Preprocessing:** `Notebook1_preprocessing.ipynb` cells 0–9 have execution counters and outputs. Cells 10–20 have saved outputs for normalization, label encoding, clean-array saving, augmentation, and summary but null counters.
2. **Baseline:** in `Notebook2.ipynb`, cell 3 writes the helper; cell 5 constructs the model (counter 6); cell 4 fits it (counter 9); cells 7–11 evaluate/save (counters 52–56). The model construction cell occurs after the fit cell in source order but was executed before it. This notebook is not a reliable clean-kernel “Run All” pipeline in current source order.
3. **Evidential:** `Notebook3.ipynb` writes evidential layer/loss helpers, builds the model from `src/model_backbone.py`, and the saved build output reports 26,293 parameters. The training loop (cell 8, counter 8), best-weight restore, test evaluation, and export (cells 10–12) have saved outputs/counters.
4. **Quality-conditioned:** `Notebook4_Qualityconditioning branch.ipynb` loads the augmented arrays, overwrites/reloads `src/model_backbone.py`, defines the joint loss, trains (cell 7), evaluates (cell 9), and exports weights/metrics (cell 10).
5. **Robustness/calibration:** `Notebook5_calibrationunderdegradation.ipynb` loads the three models and test set, runs the noise sweep (cell 6, counter 16), and saves the degradation table. `Notebook6_QualityvsPathology.ipynb` builds matched groups, computes uncertainties/statistics, and saves results. `Explainability.ipynb` runs Grad-CAM analyses and saves a five-example summary.
6. **Compression:** outputs and TFLite artifacts show pruning, conversion, host evaluation, and size/latency table generation occurred at some point. Its conversion/evaluation cells have null counters, so their exact chronology cannot be recovered.

There is no evidence that one global sequence ran these notebooks in that order. In particular, two notebooks write different versions of the same `src/model_backbone.py`; a full clean rerun requires resolving that collision first.

### Exact commands present in the repository

There are **no repository-established shell commands** for running the QCE preprocessing, training, evaluation, calibration, pruning, conversion, or inference stages. No current `train.py`, `evaluate.py`, `predict.py`, `main()` entry point, Makefile, or QCE dependency manifest is present. The notebooks mount a pre-existing Google Drive directory, so their hard-coded `/content/drive/MyDrive/ECG-Thesis/...` paths are not portable commands.

The only explicit dependency-install commands found in the QCE preprocessing notebook are in cells 21–22:

```text
pip install wfdb
pip install neurokit2
```

They are notebook/Colab cell commands, not a complete pinned environment specification. The notebook also calls `drive.mount('/content/drive')`.

For hardware acquisition/analysis commands and limitations, see [`ECG_hardware/docs/EXECUTION_GUIDE.md`](../ECG_hardware/docs/EXECUTION_GUIDE.md). The direct Python commands are `python .\src\acquisition\record_ecg.py` and `python .\src\analysis\analyze_ecg.py` when run from the hardware directory, but recording uses hard-coded COM5 and may overwrite the existing CSV. No reproducible Arduino CLI command can be established because board/library versions and a build manifest are absent.

**Reproducible execution is currently blocked** until the project supplies a canonical model source, a consistent notebook cell order, an environment manifest, and a verified local/Colab data layout.

## Results that validate stages (stored, not reproduced)

| Stage | Retained evidence |
|---|---|
| Cohort/split and beat preparation | Notebook output: 23,531 train, 4,960 validation, and 4,996 test beats; 12 leads and 65 samples per beat in `ECG_QCE_Project/results/tables/dataset_summary.csv` |
| Evidential model build | `Notebook3.ipynb` output: 26,293 parameters |
| Evidential test evaluation | Notebook output / `evidential_metrics.csv`: accuracy 0.6958, macro-F1 0.6957; saved alpha, probability, and uncertainty arrays |
| QC model build/evaluation | Notebook output: 27,896 parameters; accuracy 0.6799, macro-F1 0.6805; quality-branch validation accuracy 0.9956 |
| Calibration/robustness | `calibration_under_degradation.csv`, `calibration_matched_distribution.csv`, `quality_vs_pathology_stats.csv`, and plots |
| Compression | Compression notebook outputs show about 40% kernel sparsity and successful TFLite conversion; `pre_vs_post_compression.csv`, `latency_feasibility.csv`, and three compressed TFLite files |
| Baseline provenance | Conflicting evidence: `baseline_metrics.csv` reports accuracy 0.6803 and 23,669 parameters, while `calibration_under_degradation.csv` reports clean baseline accuracy 0.7444 and the saved baseline Keras config differs from the current notebook-written builder |

Treat all entries as retained outputs. None were rerun as part of this trace.
