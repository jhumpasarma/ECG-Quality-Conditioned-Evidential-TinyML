# Hardware Architecture

## Scope

The folder contains an ECG acquisition branch and a separate single-lead model deployment experiment. The model path is not a continuation of the main repository's quality-conditioned/evidential model path.

## Acquisition branch

`firmware/esp32_s3/acquisition/preliminary_recording.ino` configures an ESP32-S3 ADC input on GPIO 4, uses a 12-bit ADC setting and 11 dB attenuation, and schedules samples at 4,000 microsecond intervals. It writes timestamp and ADC values over serial.

`src/acquisition/record_ecg.py` reads the serial stream at 115200 baud from COM5 and writes timestamp/value pairs to `ecg_rest_01.csv`. `src/analysis/analyze_ecg.py` loads that CSV, derives sampling information, excludes an initial one-second interval for some statistics, and saves four plots. The single-record notebook separately removes 10 samples before filtering.

## Model and embedded branch

The training notebook reads arrays of shape `(30, 65, 1)` and binary labels, independently normalizes each record, creates an 18/6/6 split, augments training data, and trains a small dense softmax classifier. It converts the model to INT8 TFLite and serializes the artifact as `ecg_model.h`.

The ESP32-S3 inference sketch loads that model through TensorFlow Lite Micro, registers six operators, allocates a 32 KiB tensor arena, and loops over 30 embedded records from `recorded_ecg.h`. It times each `Invoke()` call using `micros()` and counts predictions. This is prerecorded fixture inference, not live-stream inference.

## Actual flow

```mermaid
flowchart LR
  subgraph acquisition["Acquisition and offline analysis"]
    A["AD8232"] --> B["ESP32-S3 ADC firmware"]
    B --> C["Serial timestamp, ADC"]
    C --> D["Python recorder"]
    D --> E["Restricted CSV"]
    E --> F["Analysis plots"]
    E --> G["Single-signal preprocessing"]
  end
  subgraph model["Separate model conversion and embedded replay"]
    H["30-record dataset"] --> I["Normalize / split / augment"]
    I --> J["Dense binary classifier"]
    J --> K["INT8 TFLite"]
    K --> L["Embedded C array"]
    M["Compiled-in 30-record fixture"] --> N["TFLite Micro on ESP32-S3"]
    L --> N
    N --> O["Prediction and timer counters"]
  end
```

## Integration boundary

No source import, checkpoint path, shared preprocessing function, or documented model handover connects this branch to the main binary CNN or the five-class quality-conditioned evidential models. The artifact is a distinct two-class softmax model. The 30-record fixture is not generated from the acquisition CSV, and the current firmware does not read the sensor.

## Hardware evidence

Two experiment reports describe AD8232/ESP32-S3 acquisition and embedded validation. The source code supports the stated board target and measures on-device invocation time, but no serial capture, board configuration manifest, or build log is present. See [HARDWARE_RESULTS.md](./HARDWARE_RESULTS.md) for how reported measurements are qualified.
