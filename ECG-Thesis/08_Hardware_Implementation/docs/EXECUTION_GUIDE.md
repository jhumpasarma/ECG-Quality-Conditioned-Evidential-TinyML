# Execution Guide

## Safety and data handling

The data archive README says the single-lead records derive from real-patient or clinical ECGs, and its metadata contains patient identifiers and age fields. Keep the archive, raw CSV, recorded fixture, signal plots, output-bearing original notebooks, and derived model artifacts local-only until release permissions are verified. The nested `.gitignore` records these exclusions.

## Python acquisition and analysis

The commands below assume an authorized local recording, an installed Python environment, and execution from the `ECG_hardware` directory. They were not run during this audit.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python .\src\analysis\analyze_ecg.py
```

`requirements.txt` is unpinned and currently lists `pyserial`, pandas, NumPy, SciPy, and Matplotlib. The `analyze_ecg.py` command expects `ecg_rest_01.csv` in the current working directory. Running the recording script requires an ESP32 serial device at the hardcoded COM5/115200 settings:

```powershell
python .\src\acquisition\record_ecg.py
```

The script writes to `ecg_rest_01.csv` in the current directory and opens it for writing. Do not run it where it could overwrite the existing restricted recording; make a separate backup and change the output destination locally first.

## Single-record notebook

Open `notebooks/01_single_recording_preprocessing.ipynb` in a Colab-compatible environment, install its listed dependencies, and provide an authorized CSV through the upload widget. The organized copy converts the malformed prose cell to Markdown but otherwise preserves the processing sequence. It has no model or inference stage.

## Model training and conversion notebook

`notebooks/02_single_lead_training_int8_conversion.ipynb` is a Colab/Google Drive workflow. Its expected Drive archive path and filename do not match the local ZIP path/name. Do not upload the restricted archive to a cloud notebook service without explicit data authorization. A local, reproducible command cannot be established until the dataset path and runtime dependencies are resolved. The original notebook's setup cell requests TensorFlow, scikit-learn, pandas, NumPy, and Matplotlib without pinned versions.

## ESP32-S3 firmware

The `.ino` files can be opened in Arduino IDE with an ESP32-S3 board configuration and the libraries referenced by the sketch. Exact CLI build commands cannot be established because board package/library versions and a build manifest are absent. The acquisition sketch and inference sketch are separate programs; do not interpret the inference sketch as live sensor deployment.

## Reproduction status

See [TEST_REPORT.md](./TEST_REPORT.md) for checks completed without executing notebooks or firmware. Reproducing report-stated on-device timing requires the specified hardware and an archived serial capture; neither can be substituted by a host interpreter run.
