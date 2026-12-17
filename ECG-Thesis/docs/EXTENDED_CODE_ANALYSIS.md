# Extended and Unlabelled Notebook Code Analysis

## Summary

Most notebooks are code-first Colab exports with few or no Markdown headings. The binary model-comparison notebook has 94 code cells and no Markdown; the binary preprocessing notebook has 39 code cells and three Markdown cells; the QCE preprocessing notebook has 23 code cells and only one Markdown heading. Substantial analysis therefore appears as trailing or continuation cells rather than clearly scoped experiments.

No source or notebook code was removed or altered during this analysis.

## Long binary comparison notebook

**File:** `binary_1dTinyML_CNN/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb`

### Core model sequence

1. Load train/test arrays from historical `/content/drive/MyDrive/ECG-Thesis/project_files/usable_data/`.
2. Train a baseline CNN with Conv1D(32) → BatchNorm → Conv1D(64) → max-pooling → Conv1D(128) → global average pooling → Dense(64) → Dropout(0.3) → sigmoid.
3. Train a compact TinyML CNN with Conv1D(16) → BatchNorm → Conv1D(32) → max-pooling → Conv1D(64) → BatchNorm → Conv1D(64) → global average pooling → Dense(32) → Dropout(0.3) → sigmoid.
4. Train CNN-LSTM and residual 1D CNN alternatives.
5. Evaluate, save plots/models, then add metric comparisons and efficiency analyses.

All four heads are binary sigmoid outputs. The TinyML name is an architecture label; it does not by itself establish measured MCU execution.

### Trailing experimental extensions

The notebook includes more than the four model training runs:

- Confusion matrices, classification reports, ROC/PR curves, sensitivity/specificity, thresholded predictions.
- An extended model efficiency routine that reports parameter counts, file size, latency and throughput; FLOPs/MACs may be skipped when `keras-flops` registration fails.
- A model comparison table and model-size/latency plots.
- McNemar paired prediction tests.
- Bootstrap accuracy confidence intervals (2,000 replicates).
- A custom DeLong ROC-AUC comparison implementation (`compute_midrank`, `fastDeLong`, `calc_pvalue`, `delong_roc_test`).
- Decision curve/net-benefit calculations at probability thresholds.
- Separate ECE/Brier analyses and sensitivity/specificity tables.
- Repeated latency benchmarks with different outputs.

These are multiple notebook-stage extensions, not a single unambiguous final results cell. Stored tables conflict across sections: a model comparison output reports TinyML accuracy 0.9826 and ResNet accuracy 0.9826, while one bootstrap section reports 0.9744 for TinyML and 0.9806 for ResNet. A separate earlier direct test cell reports TinyML 0.98165. These are stored results from different code paths/runs and should not be collapsed into one canonical number without investigation.

### Unlabelled code and execution-state hazards

- No Markdown headings describe the 94 code cells.
- Several model-saving/reloading and evaluation blocks repeat the same model-loading and prediction patterns.
- Cells are executed out of source order; e.g., training and model construction counters do not correspond to source order.
- Cell 43 stores a `FileNotFoundError` for the expected `usable_data/X_test.npy`; a later cell reloads data successfully in a different Colab state/path.
- Outputs include optimizer variable-loading warnings and an optional FLOPs registration error.
- The notebook saves Keras models using HDF5 in an earlier cell and later saves native `.keras` models; these represent separate serialization/version stages.

## Binary preprocessing notebook

**File:** `binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb`

### Purpose and hidden implementation stages

- Early cells mount Drive, inspect PTB-XL metadata and sample a record.
- `extract_label` chooses the first SCP code, not an aggregated diagnostic superclass.
- Markdown cells explain 0.5–40 Hz denoising and R-peak beat segmentation, but the code remains mixed with inspection/visualization.
- `bandpass_filter_multilead` applies a fourth-order Butterworth forward-backward filter on each of 12 leads.
- `segment_beats_multilead` extracts `(65,12)` windows around R-peaks found on Lead II.
- A later cell manually sets `NORM -> 0`, all other labels -> 1; samples at most 250 records in each class; loops over records and collects beats.
- Per-beat normalization calculates a separate mean/std for each lead of each beat.
- Beats are balanced after segmentation and then split with stratification at the beat level.
- Dataset arrays and sample CSVs are exported to `/content/drive/MyDrive/ECG-thesis/usable_data/`.

### Experimental and reproducibility issues

- The current path is `binary_1dTinyML_CNN/raw_data/`; the notebook uses a root `raw_data/` Colab directory. Exported `usable_data/` is absent locally.
- Selection and split operate at different units: records are selected first, beats are later split randomly. Multiple beats from one patient/record may occur on both sides of the split.
- The first-SCP-code label mapping is not equivalent to selecting exactly one diagnostic superclass as the QCE preprocessing does.
- The normalized per-beat data is stored in `X_norm` in a notebook cell; verify the downstream array `X` is actually replaced by `X_norm` before a clean rerun. The stored output alone does not establish that association.
- Error handling skips missing records, and historical outputs already show missing files.

## QCE preprocessing notebook

**File:** `Quality-Conditioned-Evidential-Model/Notebook1_preprocessing.ipynb`

### Stages embedded in one notebook

1. Drive mount and absolute path setup.
2. PTB-XL superclass aggregation and exact-one-superclass filtering.
3. Sample up to 600 records/class and patient-level split.
4. WFDB loading, filtering, Lead-II peaks, multilead beat extraction.
5. Train-only global per-lead standardization and label encoding.
6. Clean dataset export.
7. Visual inspection of signals/quality variants.
8. Synthetic clean/mild/severe quality augmentation for train and validation.
9. Dataset-summary and plotting cells.

### Unlabelled or repeated code

- Only one Markdown heading exists (“Detailed Visual: All 12 Leads Comparison”), unrelated to the full pipeline structure.
- Helper definitions are distributed among code cells and copied again in a later uncounted cell; `make_quality_variant` is duplicated.
- Clean array export is duplicated in cells 12 and 13.
- One cell includes fallback loading and normalization for plotting, which depends on what has already run in the interactive namespace.
- Cells after extraction retain outputs while `execution_count` is null, preventing exact chronology reconstruction.
- The seeded local `default_rng` does not seed `np.random.normal` inside the quality noise helpers.

## QCE model-definition and training notebooks

### `Notebook2.ipynb`

- Defines the softmax baseline and calibration helpers in notebook code.
- A `%%writefile` cell overwrites `ECG_QCE_Project/src/model_backbone.py` with a baseline-only model definition.
- The source order puts `.fit()` before model instantiation, but recorded execution counters show model construction precedes fit. A clean “Run All” is therefore unsafe.
- Model training, evaluation, and result export are mixed with plots and module writing.

### `Notebook3.ipynb`

- Defines `EvidentialLayer`, Dirichlet KL, evidential loss, alpha-to-probabilities, and uncertainty helpers in cells that write Python files.
- Includes a synthetic toy MLP experiment for intuitive uncertainty checks before the ECG model training.
- Runs ECG training in a custom GradientTape loop because the loss depends on the epoch/annealing coefficient.
- Includes a reload/rebuild step to get a fresh model from the mutable helper module.
- Saves both “best” and “final” weights; current copies are byte-identical.

### `Notebook4_Qualityconditioning branch.ipynb`

- Rewrites the shared model module with baseline, evidential, and quality-conditioned model builders.
- Builds an explicit dual-output network and a joint loss.
- Trains and validates diagnostic and synthetic quality tasks together.
- Current saved “best” and “final” QC weights are byte-identical.
- Several explanations live in code comments rather than notebook Markdown.

## QCE evaluation extensions

### `Notebook5_calibrationunderdegradation.ipynb`

- Contains model loading, duplicate degradation function definitions, continuous pure-noise sweep, combined severity definitions, a quality-branch diagnostic, and plot generation.
- Some later cells have null execution counters even though the earlier sweep has outputs.
- “Calibration” means computing ECE/Brier across degraded inputs; there is no code applying temperature scaling or another post-hoc calibrator.

### `Notebook6_QualityvsPathology.ipynb`

- Creates a four-group clean/noisy by normal/abnormal comparison.
- Uses the model's evidential uncertainty as the outcome and derives effect sizes/p-values.
- Normal/abnormal grouping is an analysis grouping of the five-class test data, not a second trained binary classifier.
- Small number of code cells, but relies on model loading, preprocessing output, class encoding, and the perturbation helper.

### QCE `Explainability.ipynb`

- Generalized Grad-CAM handles softmax, evidential, and quality-conditioned outputs.
- Includes per-class heatmap displays and a separate five-example degradation stability experiment.
- A later setup/reload cell is positioned after the analysis cells in source but has an earlier execution count, showing session-state reuse.
- Outputs/summary tables should be treated as example analysis, not a comprehensive explanation-validation protocol.

### QCE compression notebook

- Holds pruning, fine-tuning, converter fallback, host-side interpreter, model comparison, latency measurement, and results aggregation in ten cells.
- Most cells lack execution counters, but their saved outputs and matching TFLite files show an earlier run.
- TFLite input dtype/quantization and QC output ordering need explicit validation before trusting model comparisons.
- The notebook uses `%%writefile`-provided source modules and relative state, not an independent converter script.

## Duplicate code within and across notebooks

- Binary robustness notebook defines `shift_signal` once with `np.roll` and later redefines it using edge padding; later code resolves to the latter definition.
- Binary model comparison repeats load/predict/metric/latency blocks and has multiple result tables.
- Binary preprocessing and QCE preprocessing each implement 0.5–40 Hz filtering and 65×12 beat segmentation independently, with different label-selection and split policy.
- QCE preprocessing duplicates clean-array saving and quality helper implementations.
- QCE training notebooks write different versions of the same model-builder file.
- QCE Notebook5 contains degradation implementations overlapping with `ECG_QCE_Project/src/perturbations.py`.

## Research code that appears meaningful but is poorly labelled

- Binary model-comparison cells after the initial four models implement statistical significance tests and clinical decision curve analysis.
- Binary robustness includes a later “realistic” stochastic perturbation recipe distinct from the fixed noise/scale/shift tests.
- QCE preprocessing's quality labeling is a key methodological step but mostly sits in code cells without a named section.
- QCE model-building code documents FiLM identity initialization in a docstring/comment but not in an architecture README.
- The QCE compression notebook reports tuning/conversion outputs without executed-cell metadata and without associating a source hash/configuration to those artifacts.

## What should be retained for later curation

Do not delete or merge these notebooks during organization. First identify canonical runs, then preserve each notebook as an immutable original while creating reviewed, clearly sectioned copies only after approval. Keep the two binary-vs-QCE preprocessing protocols and their outputs separated.
