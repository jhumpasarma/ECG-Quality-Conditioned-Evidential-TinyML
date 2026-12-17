# Model Conversion

## Source model

The notebook defines a Keras sequential network:

1. Input `(65, 1)`.
2. Flatten to 65 features.
3. Dense 16 with ReLU.
4. Dense 8 with ReLU.
5. Dense 2 with softmax.

It trains on a separate binary, single-lead dataset. The Keras checkpoint and float TFLite model are written to the notebook's Google Drive path; neither is included in this hardware folder. The local INT8 TFLite file is 5,288 bytes.

## Conversion steps in the notebook

1. Convert the Keras model to float TFLite.
2. Define a representative dataset from up to 100 training examples.
3. Set `tf.lite.Optimize.DEFAULT`.
4. Restrict supported operations to `TFLITE_BUILTINS_INT8`.
5. Set both inference input and output types to `tf.int8`.
6. Inspect input/output tensor shapes, data types, scales, and zero points.
7. Serialize the TFLite bytes to a C header for firmware inclusion.

Stored notebook output reports a float TFLite size of 7,844 bytes and an INT8 size of 5,288 bytes. It reports input quantization `(scale=0.0202088337, zero_point=-59)` and output quantization `(scale=0.00390625, zero_point=-128)`.

## Artifact identity

The organized `models/ecg_single_lead_int8.tflite` and `firmware/esp32_s3/inference/ecg_model.h` were byte-compared during migration. The header's parsed byte array is exactly 5,288 bytes and identical to the `.tflite` file. This verifies file identity, not model accuracy or successful board execution.

## Important preprocessing discrepancy

The training notebook fits on `X_normalized`, where each 65-sample record is normalized independently. Its fixture-generation cell writes original `X` to `recorded_ecg.h`. Direct comparison confirms the header contains the archive's original `X`, not `X_normalized`. The firmware quantizes these fixture values but does not apply the training notebook's per-record normalization. This mismatch must be resolved before interpreting embedded results as evaluation of the same input pipeline.

## Reproducibility limits

The notebook expects a Google Drive ZIP path/name different from the archive present locally. TensorFlow and scikit-learn are missing from the local `requirements.txt`; the local virtual environment does not contain the runtime dependencies. No standalone conversion script or pinned environment is included. Do not treat the saved outputs as a fresh conversion run.
