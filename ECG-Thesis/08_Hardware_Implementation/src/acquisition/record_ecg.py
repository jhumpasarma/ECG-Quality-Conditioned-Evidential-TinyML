import serial
import csv
import time

# ==========================================
# SETTINGS
# ==========================================

PORT = "COM5"
BAUD_RATE = 115200

RECORDING_TIME = 60

OUTPUT_FILE = "ecg_rest_01.csv"


# ==========================================
# CONNECT TO ESP32
# ==========================================

print("Connecting to ESP32...")

ser = serial.Serial(
    PORT,
    BAUD_RATE,
    timeout=1
)

time.sleep(2)

print("ESP32 connected.")
print()

print("Recording settings:")
print("Sampling rate: 250 Hz")
print("Duration: 60 seconds")
print()

input("Press ENTER to start recording...")


# ==========================================
# RECORD ECG
# ==========================================

print()
print("================================")
print("RECORDING STARTED")
print("================================")
print("Sit still and relax.")
print("Keep the electrodes and wires still.")
print()


start_time = time.time()

sample_count = 0


with open(
    OUTPUT_FILE,
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "timestamp_us",
        "ecg_raw"
    ])

    while time.time() - start_time < RECORDING_TIME:

        line = ser.readline().decode(
            "utf-8",
            errors="ignore"
        ).strip()

        if not line:
            continue

        parts = line.split(",")

        if len(parts) != 2:
            continue

        try:

            timestamp = int(parts[0])
            ecg_value = int(parts[1])

            writer.writerow([
                timestamp,
                ecg_value
            ])

            sample_count += 1

        except ValueError:
            continue


# ==========================================
# FINISH
# ==========================================

ser.close()

elapsed = time.time() - start_time

print()
print("================================")
print("RECORDING COMPLETED")
print("================================")

print(f"Duration: {elapsed:.2f} seconds")
print(f"Samples recorded: {sample_count}")
print(f"File: {OUTPUT_FILE}")

print("================================")