# Hardware Validation Report

## Scope and method

This report records static, read-only checks of the organized copies. No notebook cells, Python experiment, Arduino build, serial capture, or board inference was executed.

## Checks and outcomes

| Check | Outcome |
|---|---|
| Python syntax: organized `src/analysis/analyze_ecg.py` | Passed static `ast.parse`. |
| Python syntax: organized `src/acquisition/record_ecg.py` | Passed static `ast.parse`. |
| Organized preprocessing notebook code cells | Passed static parsing after excluding notebook shell-magics; the original malformed prose cell is represented as Markdown in the organized copy. |
| Organized model/conversion notebook code cells | Passed static parsing after excluding notebook shell-magics. |
| Original notebook preservation | Original root notebooks were not edited; byte-identical copies are under `archive/originals/notebooks/`. |
| Notebook copy privacy | Cached outputs and execution counts were cleared from organized copies; original output-bearing notebooks remain local and ignored. |
| TFLite/header identity | Parsed C-header bytes are 5,288 bytes and byte-identical to `ecg_single_lead_int8.tflite`. |
| Source/copy integrity | SHA-256 matched for 11 currently verifiable source/organized-copy pairs and two exact original-notebook archive copies. The DOCX reports exist only under `docs/reports/`; their earlier source locations cannot be verified against separate originals. |
| Documentation links | Relative Markdown links passed across 19 updated entry-point and hardware documents. |
| Notebook inventory count | 48 notebooks found outside `venv/`, including source, organized, refined, and hardware archive copies. |
| Embedded sample fixture | Header contains `(30, 65, 1)` data and 30 binary labels; it matches the archive's original `X`, not the notebook's per-record-normalized `X_normalized`. |
| Firmware build | Not run: Arduino board/library versions and build manifest are absent. |
| Hardware inference | Not run: no board connected or serial log captured in this session. |
| Notebook runtime / metrics | Not run: saved outputs were inspected only. |
| Automated unit tests | None are present; no new runtime test harness was introduced. |
| Public-data exclusions | Nested `.gitignore` excludes raw ECG files/archive, output-bearing originals, waveform plots, patient-derived fixture, local venv, and model artifacts pending release review. |

## Validation blockers

1. The notebook's training and firmware fixture preprocessing differ.
2. The Colab ZIP path/name does not match the local archive.
3. The current firmware replays 30 fixed records rather than reading a live ADC stream.
4. No board build configuration or saved serial measurements are available.
5. Data and model redistribution permissions are not established by the files inspected.

Static checks do not validate clinical performance, model correctness on unseen patients, or board-level timing.
