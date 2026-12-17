#include <Arduino.h>

#include <Chirale_TensorFlowLite.h>


#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"

#include "ecg_model.h"
#include "recorded_ecg.h"

// ============================================================
// SETTINGS
// ============================================================

// NUM_ECG_RECORDS and ECG_SAMPLES are defined in recorded_ecg.h.
// Keep a single source of truth for the recorded ECG dataset.

constexpr int TENSOR_ARENA_SIZE = 32 * 1024;

// ============================================================
// TFLITE OBJECTS
// ============================================================

const tflite::Model* model = nullptr;
tflite::MicroInterpreter* interpreter = nullptr;

TfLiteTensor* input = nullptr;
TfLiteTensor* output = nullptr;

alignas(16) uint8_t tensor_arena[TENSOR_ARENA_SIZE];

// Operators required by the exported ECG model:
// Reshape
// Shape
// StridedSlice
// Pack
// FullyConnected
// Softmax
tflite::MicroMutableOpResolver<6> resolver;

// ============================================================
// STATISTICS
// ============================================================

int correct_count = 0;

uint32_t total_inference_us = 0;
uint32_t min_inference_us = UINT32_MAX;
uint32_t max_inference_us = 0;

// ============================================================
// HELPERS
// ============================================================

const char* className(int label) {
  if (label == 0) return "NORMAL";
  return "ABNORMAL";
}

// ============================================================
// SETUP
// ============================================================

void setup() {

  Serial.begin(115200);
  delay(2000);

  Serial.println();
  Serial.println("============================================");
  Serial.println("ESP32-S3 ECG TinyML TEST");
  Serial.println("30 SYNTHETIC ECG RECORDS");
  Serial.println("============================================");

  // ----------------------------------------------------------
  // Register required operators
  // ----------------------------------------------------------

  if (resolver.AddReshape() != kTfLiteOk) {
    Serial.println("ERROR: AddReshape failed.");
    while (true) delay(1000);
  }

  if (resolver.AddShape() != kTfLiteOk) {
    Serial.println("ERROR: AddShape failed.");
    while (true) delay(1000);
  }

  if (resolver.AddStridedSlice() != kTfLiteOk) {
  Serial.println("ERROR: AddStridedSlice failed.");
  while (true) delay(1000);
  }

  if (resolver.AddPack() != kTfLiteOk) {
    Serial.println("ERROR: AddPack failed.");
    while (true) delay(1000);
  }

  if (resolver.AddFullyConnected() != kTfLiteOk) {
    Serial.println("ERROR: AddFullyConnected failed.");
    while (true) delay(1000);
  }

  if (resolver.AddSoftmax() != kTfLiteOk) {
    Serial.println("ERROR: AddSoftmax failed.");
    while (true) delay(1000);
  }

  Serial.println("Operators registered.");

  // ----------------------------------------------------------
  // Load model
  // ----------------------------------------------------------

  model = tflite::GetModel(ecg_model);

  if (model == nullptr) {
    Serial.println("ERROR: Could not load ECG model.");
    while (true) delay(1000);
  }

  Serial.println("Model loaded.");

  // ----------------------------------------------------------
  // Schema check
  // ----------------------------------------------------------

  Serial.print("Model schema version: ");
  Serial.println(model->version());

  Serial.print("Supported schema version: ");
  Serial.println(TFLITE_SCHEMA_VERSION);

  if (model->version() != TFLITE_SCHEMA_VERSION) {

    Serial.println("ERROR: Schema version mismatch.");

    while (true) delay(1000);
  }

  Serial.println("Schema check passed.");

  // ----------------------------------------------------------
  // Create interpreter
  // ----------------------------------------------------------

  static tflite::MicroInterpreter static_interpreter(
    model,
    resolver,
    tensor_arena,
    TENSOR_ARENA_SIZE
  );

  interpreter = &static_interpreter;

  // ----------------------------------------------------------
  // Allocate tensors
  // ----------------------------------------------------------

  Serial.println("Allocating tensor arena...");

  TfLiteStatus status = interpreter->AllocateTensors();

  if (status != kTfLiteOk) {

    Serial.println("ERROR: AllocateTensors() failed.");
    Serial.println("Check registered operators and tensor arena size.");

    while (true) delay(1000);
  }

  Serial.println("Tensor allocation successful.");

  // ----------------------------------------------------------
  // Get tensors
  // ----------------------------------------------------------

  input = interpreter->input(0);
  output = interpreter->output(0);

  // ----------------------------------------------------------
  // Print tensor information
  // ----------------------------------------------------------

  Serial.println();
  Serial.println("INPUT TENSOR");

  Serial.print("Type: ");
  Serial.println(input->type);

  Serial.print("Bytes: ");
  Serial.println(input->bytes);

  Serial.print("Scale: ");
  Serial.println(input->params.scale, 8);

  Serial.print("Zero point: ");
  Serial.println(input->params.zero_point);

  Serial.println();

  Serial.println("OUTPUT TENSOR");

  Serial.print("Type: ");
  Serial.println(output->type);

  Serial.print("Bytes: ");
  Serial.println(output->bytes);

  Serial.print("Scale: ");
  Serial.println(output->params.scale, 8);

  Serial.print("Zero point: ");
  Serial.println(output->params.zero_point);

  Serial.println();
  Serial.println("============================================");
  Serial.println("Starting 30 ECG inferences...");
  Serial.println("============================================");

  delay(1000);

  // ----------------------------------------------------------
  // Run all 30 records
  // ----------------------------------------------------------

  runAllRecords();

  // ----------------------------------------------------------
  // Final results
  // ----------------------------------------------------------

  printFinalResults();
}

// ============================================================
// LOOP
// ============================================================

void loop() {
  // All 30 records were processed in setup().
  delay(1000);
}

// ============================================================
// RUN ALL 30 ECG RECORDS
// ============================================================

void runAllRecords() {

  for (int record = 0; record < NUM_ECG_RECORDS; record++) {

    Serial.println();
    Serial.print("Record ");
    Serial.print(record + 1);
    Serial.print("/");
    Serial.println(NUM_ECG_RECORDS);

    // --------------------------------------------------------
    // Put 65 ECG samples into INT8 input tensor
    // --------------------------------------------------------

    for (int i = 0; i < ECG_SAMPLES; i++) {

      float sample = ecg_data[record][i];

      // Use the REAL quantization parameters stored in
      // the TensorFlow Lite tensor.
      int32_t q = lround(
        sample / input->params.scale
        + input->params.zero_point
      );

      // Clamp to signed INT8 range.
      if (q > 127) q = 127;
      if (q < -128) q = -128;

      input->data.int8[i] = (int8_t)q;
    }

    // --------------------------------------------------------
    // Inference timing
    // --------------------------------------------------------

    uint32_t start_us = micros();

    TfLiteStatus status = interpreter->Invoke();

    uint32_t elapsed_us = micros() - start_us;

    if (status != kTfLiteOk) {

      Serial.println("ERROR: Invoke() failed.");
      continue;
    }

    // --------------------------------------------------------
    // Timing statistics
    // --------------------------------------------------------

    total_inference_us += elapsed_us;

    if (elapsed_us < min_inference_us)
      min_inference_us = elapsed_us;

    if (elapsed_us > max_inference_us)
      max_inference_us = elapsed_us;

    // --------------------------------------------------------
    // Read INT8 outputs
    // --------------------------------------------------------

    int8_t raw_normal = output->data.int8[0];
    int8_t raw_abnormal = output->data.int8[1];

    // --------------------------------------------------------
    // Dequantize
    // --------------------------------------------------------

    float normal_score =
      (raw_normal - output->params.zero_point)
      * output->params.scale;

    float abnormal_score =
      (raw_abnormal - output->params.zero_point)
      * output->params.scale;

    // --------------------------------------------------------
    // Prediction
    // --------------------------------------------------------

    int predicted_class =
      (normal_score >= abnormal_score) ? 0 : 1;

    int actual_class = ecg_labels[record];

    if (predicted_class == actual_class)
      correct_count++;

    // --------------------------------------------------------
    // Print result
    // --------------------------------------------------------

    Serial.print("Actual: ");
    Serial.print(className(actual_class));

    Serial.print(" | Predicted: ");
    Serial.print(className(predicted_class));

    Serial.print(" | Normal: ");
    Serial.print(normal_score, 4);

    Serial.print(" | Abnormal: ");
    Serial.print(abnormal_score, 4);

    Serial.print(" | Time: ");
    Serial.print(elapsed_us);

    Serial.println(" us");
  }
}

// ============================================================
// FINAL RESULTS
// ============================================================

void printFinalResults() {

  Serial.println();
  Serial.println("============================================");
  Serial.println("FINAL EMBEDDED RESULTS");
  Serial.println("============================================");

  float accuracy =
    (100.0f * correct_count) / NUM_ECG_RECORDS;

  float mean_time =
    (float)total_inference_us / NUM_ECG_RECORDS;

  Serial.print("Correct: ");
  Serial.print(correct_count);
  Serial.print("/");
  Serial.println(NUM_ECG_RECORDS);

  Serial.print("Embedded accuracy: ");
  Serial.print(accuracy, 2);
  Serial.println("%");

  Serial.print("Mean inference time: ");
  Serial.print(mean_time, 2);
  Serial.println(" us");

  Serial.print("Minimum inference time: ");
  Serial.print(min_inference_us);
  Serial.println(" us");

  Serial.print("Maximum inference time: ");
  Serial.print(max_inference_us);
  Serial.println(" us");

  Serial.print("Model size: ");
  Serial.print(ecg_model_len);
  Serial.println(" bytes");

  Serial.print("Tensor arena allocated: ");
  Serial.print(TENSOR_ARENA_SIZE);
  Serial.println(" bytes");

  Serial.println("============================================");
}