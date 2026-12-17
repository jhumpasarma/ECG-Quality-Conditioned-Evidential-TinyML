// ==========================================
// ESP32-S3 + AD8232
// RAW ECG DATA ACQUISITION
// Sampling frequency: 250 Hz
// AD8232 OUTPUT -> GPIO 4
// ==========================================

const int ECG_PIN = 4;

const unsigned long SAMPLE_INTERVAL_US = 4000;

unsigned long nextSampleTime;

void setup() {

  Serial.begin(115200);

  // 12-bit ADC
  analogReadResolution(12);

  // ADC input range
  analogSetAttenuation(ADC_11db);

  delay(2000);

  nextSampleTime = micros();
}

void loop() {

  unsigned long currentTime = micros();

  if ((long)(currentTime - nextSampleTime) >= 0) {

    nextSampleTime += SAMPLE_INTERVAL_US;

    int ecgValue = analogRead(ECG_PIN);

    // Send:
    // timestamp, ECG value

    Serial.print(currentTime);
    Serial.print(",");
    Serial.println(ecgValue);
  }
}