# Inference and Deployment

## ESP32-S3 inference implementation

`firmware/esp32_s3/inference/ECG_TinyML_ESP32.ino`:

1. Loads `ecg_model` with `tflite::GetModel`.
2. Checks the model schema version.
3. Registers Reshape, Shape, StridedSlice, Pack, FullyConnected, and Softmax.
4. Allocates a 32 KiB tensor arena.
5. Reads the input/output tensors and their quantization parameters.
6. Iterates through `NUM_ECG_RECORDS` samples in `recorded_ecg.h`.
7. Quantizes each 65-sample input, invokes TFLite Micro, dequantizes two outputs, compares predicted and stored labels, and records timing counters.

The sketch performs all 30 fixture inferences from `setup()` and does not sample the ADC. `firmware/esp32_s3/acquisition/preliminary_recording.ino` is a separate acquisition sketch; no serial, buffer, segmentation, normalization, or live-inference handoff connects the two.

## Hardware/software boundary

The inference sketch includes `Chirale_TensorFlowLite.h` and TensorFlow Lite Micro headers. No Arduino CLI project file, PlatformIO manifest, library version, build log, or board-specific memory report is included. The report names ESP32-S3; the available source does not establish a reproducible board package/toolchain version.

## Input pipeline gap

The model expects 65-sample normalized records. The acquisition firmware emits raw ADC samples. The folder has no implemented firmware-side beat detector, 65-sample window selector, normalization routine, or quality gate. As a result, the current evidence supports fixed-record replay on the board, not end-to-end real-time cardiac abnormality detection.

## Required follow-up before claiming deployment

- Align training and embedded input preprocessing.
- Obtain an independent, authorized evaluation set and keep it separate from the 30-record fixture.
- Implement and test a documented sensor-to-window-to-model path if live inference is intended.
- Record board model, Arduino core, library versions, build configuration, serial output, and repeated timing measurements.
- Assess model and data release permissions before publishing the TFLite file or any ECG-derived artifacts.
