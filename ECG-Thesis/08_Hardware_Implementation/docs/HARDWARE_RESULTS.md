# Hardware Results and Evidence

## Evidence categories

### Acquisition output

The local CSV contains 16,635 timestamped ADC rows. Its timestamps correspond to about 66.5 seconds at approximately 250 Hz. The acquisition report describes this recording as an AD8232/ESP32-S3 capture and identifies a startup transient. The four saved plots visualize this same restricted signal; they are excluded from public staging.

### Saved notebook outputs

The model notebook's saved output reports:

- 30 inputs of shape `(65, 1)`, with 15 labels per class.
- Split sizes of 18 training, 6 validation, and 6 test records.
- Host test accuracy 1.0 and F1 1.0 on six records.
- A 5,288-byte fully INT8 TFLite model.
- Five printed host INT8 examples classified correctly.

These are saved notebook outputs, not freshly reproduced results. The notebook cells for this workflow have no execution counts, and the organized copies have cached outputs cleared to protect ECG data.

### Report-stated embedded results

The document `docs/reports/ESP32-S3 Deployment and Embedded Validation of Single-Lead ECG TinyML Model.docx` reports 30/30 correct, 100% accuracy, mean inference time 114.47 microseconds, minimum 98 microseconds, maximum 369 microseconds, and a 32 KiB tensor arena. It also reports approximately 105.69 microseconds after excluding the first invocation. The firmware contains logic to calculate these quantities, but there is no captured serial log or build record in the folder. These values therefore remain attributed to the report; they are not independently verified measurements.

The firmware replays all 30 records in `recorded_ecg.h`, including records used for training, validation, and test. Its 30-record result is not an independent holdout result. In addition, the embedded fixture contains the original `X`, while the notebook trains with `X_normalized`.

## Interpretation boundary

The available material documents a board-oriented inference implementation and report claims. It does not establish an independently reproducible hardware benchmark, real-time sensor-to-prediction pipeline, clinical performance, or validation of the quality-conditioned/evidential model.
