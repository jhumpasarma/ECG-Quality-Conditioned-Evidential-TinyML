# Quantisation and Optimisation

## Implemented optimisation

The model notebook applies TensorFlow Lite post-training quantization using `tf.lite.Optimize.DEFAULT`, a representative sample of up to 100 augmented training records, INT8 built-in operators, and INT8 input/output tensors. Saved output reports a 5,288-byte INT8 artifact.

The firmware uses the tensor quantization scale and zero point to convert float fixture values to `int8_t`, clamps values to the signed INT8 range, invokes the interpreter, and dequantizes the two output scores.

## Not implemented

- No pruning code or sparsity-based optimization was found.
- No QAT experiment is present.
- No memory benchmark beyond the fixed 32 KiB tensor-arena allocation is present.
- No comparison table of float versus INT8 accuracy on the same independent holdout is saved.
- No power measurement or board energy profile is present.

## Evidence and caveats

The notebook saves tensor metadata and host INT8 predictions for five examples. The Arduino sketch records per-call time and aggregates min/mean/max counters, but no captured serial output accompanies it. The deployment report states 5,288-byte model size and timing measurements; these are report-stated results, not independently verified in this audit.

The fixture's preprocessing differs from the training preprocessing: the header contains `X`, whereas training uses `X_normalized`. The full 30-record embedded loop also includes the records partitioned into training, validation, and test subsets. Resolve both issues before presenting the embedded run as an independent accuracy evaluation.

## Terminology

The notebook's conversion is full-integer TFLite quantization. It does not by itself establish resource usage, latency, or power on a microcontroller. The firmware's use of TensorFlow Lite Micro is a separate embedded implementation step.
