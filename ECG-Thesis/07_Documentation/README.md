# Documentation

This section links to the repository's research inventory, execution notes, and migration records. The root [README](../README.md) is the publication-facing project overview.

- [Complete notebook inventory](../docs/COMPLETE_NOTEBOOK_INVENTORY.md)
- [Research component map](../docs/RESEARCH_COMPONENT_MAP.md)
- [Notebook execution order](../docs/NOTEBOOK_EXECUTION_ORDER.md)
- [Refined notebook reading copies and execution order](../docs/NOTEBOOK_EXECUTION_ORDER.md#refined-notebook-copies-and-reading-order)
- [Execution flow](../docs/EXECUTION_FLOW.md)
- [Extended code analysis](../docs/EXTENDED_CODE_ANALYSIS.md)
- [Duplicate and version analysis](../docs/DUPLICATE_AND_VERSION_ANALYSIS.md)
- [Proposed repository structure](../docs/PROPOSED_REPOSITORY_STRUCTURE.md)
- [Notebook migration log](../docs/NOTEBOOK_MIGRATION_LOG.md)

The inventory and execution reports describe the notebook paths before migration where noted. The migration log maps historical source paths to organized copies and records that the original-notebook archive is missing from the current workspace snapshot.

## Separate hardware prototype

The restored hardware experiment is documented separately because its single-lead softmax model is not connected to the main QCE/evidential workflow:

- [Hardware file inventory](../ECG_hardware/docs/HARDWARE_FILE_INVENTORY.md)
- [Hardware architecture](../ECG_hardware/docs/HARDWARE_ARCHITECTURE.md)
- [Model conversion](../ECG_hardware/docs/MODEL_CONVERSION.md)
- [Quantisation and optimisation](../ECG_hardware/docs/QUANTISATION_AND_OPTIMISATION.md)
- [Inference and deployment](../ECG_hardware/docs/INFERENCE_AND_DEPLOYMENT.md)
- [Hardware results](../ECG_hardware/docs/HARDWARE_RESULTS.md)
- [Execution guide](../ECG_hardware/docs/EXECUTION_GUIDE.md)
- [Test report](../ECG_hardware/docs/TEST_REPORT.md)
- [Migration report](../ECG_hardware/docs/MIGRATION_REPORT.md)

The hardware directory contains patient-derived ECG assets. Review its migration and test reports, and keep restricted assets local until redistribution permissions are confirmed.
