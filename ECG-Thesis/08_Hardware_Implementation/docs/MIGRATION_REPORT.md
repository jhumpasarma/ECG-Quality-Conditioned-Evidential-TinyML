# Hardware Migration Report

## Migration principles

- Existing source files were preserved; organized copies were created for files whose source locations are still present in the current tree.
- Current files under `docs/reports/` are the only DOCX instances found in the recursive inventory. Their earlier source locations cannot be independently verified, so they are not claimed as confirmed copies.
- Exact copies of both original notebooks are preserved under `archive/originals/notebooks/`.
- Organized notebook copies retain code order and experimental logic, add research-oriented Markdown, correct one prose cell's type, and have cached outputs cleared to avoid redistributing ECG traces.
- Restricted ECG datasets, patient-derived sample fixtures, model artifacts pending release review, and plots remain local-only. A nested `.gitignore` records exclusions.
- No files were uploaded to GitHub and no commits or branch operations were performed.

## Source-to-organized mapping

| Source path found in the current tree | Organized copy / preservation status |
|---|---|
| `ECG_Preprocessing_single_signal.ipynb` | `notebooks/01_single_recording_preprocessing.ipynb` |
| `Preprocessing_30_ECG_signals_TFLITE_ESP32_Model.ipynb` | `notebooks/02_single_lead_training_int8_conversion.ipynb` |
| Same two original notebooks | Exact copies under `archive/originals/notebooks/` |
| `record_ecg.py` | `src/acquisition/record_ecg.py` |
| `analyze_ecg.py` | `src/analysis/analyze_ecg.py` |
| `preliminary_recording/preliminary_recording.ino` | `firmware/esp32_s3/acquisition/preliminary_recording.ino` |
| `ECG_TinyML_ESP32.ino` | `firmware/esp32_s3/inference/ECG_TinyML_ESP32.ino` |
| `ecg_model.h` | `firmware/esp32_s3/inference/ecg_model.h` |
| `recorded_ecg.h` | `firmware/esp32_s3/inference/recorded_ecg.h` (restricted and ignored) |
| `ecg_single_lead_int8.tflite` | `models/ecg_single_lead_int8.tflite` (local-only pending release review) |
| Four root PNG plots | `results/acquisition_plots/` (local-only waveform outputs) |
| `docs/reports/ESP32-S3 Deployment and Embedded Validation of Single-Lead ECG TinyML Model.docx` | Current report location; no distinct original copy found |
| `docs/reports/Preliminary Experimental Evaluation of ECG Signal Acquisition Using AD8232 and ESP32-S3.docx` | Current report location; no distinct original copy found |

The following source files remain at the hardware root and were not copied: `ecg_rest_01.csv`, `_ecg_30_single_lead_recording.zip`, `requirements.txt`, and the `venv/` directory. The CSV and ZIP are restricted local data; the virtual environment is not a reproducible dependency lock.

## Checksums and preservation

The model header's embedded byte sequence was parsed and compared with the standalone TFLite model: both are 5,288 bytes and byte-identical. The original notebooks were used as copy sources; their organized copies were edited separately. Hash checks confirm the currently available source/copy pairs and exact notebook archive copies match. The reports in `docs/reports/` have no distinct source copies available for comparison.

## Remaining work / caution

The organized tree is additive for source/copy pairs still visible in the tree. Because no Git repository or earlier inventory snapshot is available, the pre-organization paths of the DOCX reports cannot be established. Do not publish the restricted data, fixture, waveform plots, output-bearing notebooks, or model artifacts until data/model release rights are confirmed.
