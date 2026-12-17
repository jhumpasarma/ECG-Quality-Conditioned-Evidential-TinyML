# ==========================================================
# STAGE 2 - RAW ECG ANALYSIS
# AD8232 + ESP32-S3
# ==========================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal


# ==========================================================
# 1. LOAD DATA
# ==========================================================

FILE_NAME = "ecg_rest_01.csv"

df = pd.read_csv(FILE_NAME)

print("\n======================================")
print("ECG DATA LOADED")
print("======================================")

print("Number of samples:", len(df))
print("Columns:", list(df.columns))


# ==========================================================
# 2. EXTRACT SIGNAL
# ==========================================================

time_us = df["timestamp_us"].values
ecg_raw = df["ecg_raw"].values.astype(float)

# Convert microseconds to seconds
time = (time_us - time_us[0]) / 1_000_000


# ==========================================================
# 3. CALCULATE SAMPLING INFORMATION
# ==========================================================

time_difference = np.diff(time)

mean_interval = np.mean(time_difference)

sampling_frequency = 1 / mean_interval

duration = time[-1]


print("\n======================================")
print("SAMPLING INFORMATION")
print("======================================")

print(f"Recording duration: {duration:.3f} seconds")
print(f"Mean sample interval: {mean_interval*1000:.4f} ms")
print(f"Estimated sampling frequency: {sampling_frequency:.3f} Hz")


# ==========================================================
# 4. RAW SIGNAL STATISTICS
# ==========================================================

print("\n======================================")
print("RAW ECG STATISTICS")
print("======================================")

print(f"Minimum ADC value: {np.min(ecg_raw):.2f}")
print(f"Maximum ADC value: {np.max(ecg_raw):.2f}")
print(f"Mean ADC value: {np.mean(ecg_raw):.2f}")
print(f"Median ADC value: {np.median(ecg_raw):.2f}")
print(f"Standard deviation: {np.std(ecg_raw):.2f}")
print(
    f"Peak-to-peak amplitude: "
    f"{np.max(ecg_raw)-np.min(ecg_raw):.2f}"
)


# ==========================================================
# 5. CHECK INITIAL TRANSIENT
# ==========================================================

print("\n======================================")
print("INITIAL TRANSIENT CHECK")
print("======================================")

threshold = 150

large_values = np.where(ecg_raw > threshold)[0]

print(
    f"Samples above {threshold} ADC: "
    f"{len(large_values)}"
)

if len(large_values) > 0:

    print(
        "Initial high-amplitude samples detected."
    )

    print(
        "These will be excluded from the "
        "preliminary ECG morphology analysis."
    )


# ==========================================================
# 6. REMOVE INITIAL TRANSIENT
# ==========================================================

# Remove first 1 second for analysis.
# This does NOT modify the original CSV.

start_seconds = 1.0

start_index = int(start_seconds * sampling_frequency)

analysis_time = time[start_index:]
analysis_ecg = ecg_raw[start_index:]


# ==========================================================
# 7. STATISTICS AFTER INITIAL TRANSIENT
# ==========================================================

print("\n======================================")
print("ECG STATISTICS AFTER INITIAL TRANSIENT")
print("======================================")

print(f"Samples analyzed: {len(analysis_ecg)}")
print(f"Minimum: {np.min(analysis_ecg):.2f}")
print(f"Maximum: {np.max(analysis_ecg):.2f}")
print(f"Mean: {np.mean(analysis_ecg):.2f}")
print(f"Median: {np.median(analysis_ecg):.2f}")
print(f"Standard deviation: {np.std(analysis_ecg):.2f}")
print(
    f"Peak-to-peak: "
    f"{np.max(analysis_ecg)-np.min(analysis_ecg):.2f}"
)


# ==========================================================
# 8. PLOT ENTIRE RAW SIGNAL
# ==========================================================

plt.figure(figsize=(12, 5))

plt.plot(
    time,
    ecg_raw,
    linewidth=0.8
)

plt.xlabel("Time (seconds)")
plt.ylabel("ADC amplitude")

plt.title(
    "Raw ECG Signal - Complete Recording"
)

plt.grid(True)

plt.tight_layout()

plt.savefig(
    "01_raw_ecg_full.png",
    dpi=300
)

plt.show()


# ==========================================================
# 9. PLOT FIRST 10 SECONDS
# ==========================================================

first_10_seconds = time <= 10

plt.figure(figsize=(12, 5))

plt.plot(
    time[first_10_seconds],
    ecg_raw[first_10_seconds],
    linewidth=0.8
)

plt.xlabel("Time (seconds)")
plt.ylabel("ADC amplitude")

plt.title(
    "Raw ECG Signal - First 10 Seconds"
)

plt.grid(True)

plt.tight_layout()

plt.savefig(
    "02_raw_ecg_first_10s.png",
    dpi=300
)

plt.show()


# ==========================================================
# 10. PLOT 10-SECOND STABLE REGION
# ==========================================================

stable_start = 10
stable_end = 20

stable_region = (
    (time >= stable_start) &
    (time <= stable_end)
)

plt.figure(figsize=(12, 5))

plt.plot(
    time[stable_region],
    ecg_raw[stable_region],
    linewidth=0.9
)

plt.xlabel("Time (seconds)")
plt.ylabel("ADC amplitude")

plt.title(
    "Raw ECG Signal - Stable 10-Second Region"
)

plt.grid(True)

plt.tight_layout()

plt.savefig(
    "03_raw_ecg_stable_region.png",
    dpi=300
)

plt.show()


# ==========================================================
# 11. BASIC FREQUENCY-DOMAIN ANALYSIS
# ==========================================================

frequencies, power = signal.periodogram(
    analysis_ecg,
    fs=sampling_frequency
)

plt.figure(figsize=(12, 5))

plt.semilogy(
    frequencies,
    power
)

plt.xlim(0, 60)

plt.xlabel("Frequency (Hz)")
plt.ylabel("Power")

plt.title(
    "Frequency Spectrum of Raw ECG"
)

plt.grid(True)

plt.tight_layout()

plt.savefig(
    "04_ecg_frequency_spectrum.png",
    dpi=300
)

plt.show()


# ==========================================================
# 12. FINAL SUMMARY
# ==========================================================

print("\n======================================")
print("STAGE 2 COMPLETE")
print("======================================")

print("Generated files:")

print("01_raw_ecg_full.png")
print("02_raw_ecg_first_10s.png")
print("03_raw_ecg_stable_region.png")
print("04_ecg_frequency_spectrum.png")

print("\nNext step:")
print("ECG preprocessing and filtering.")

print("======================================")