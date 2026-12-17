# Notebook Migration Log

## Scope and preservation

The historical migration record states that 14 original notebooks were placed in `08_Original_Notebooks_Archive/` and descriptive copies were organized into the numbered research sections. In the current workspace snapshot, the archive directory is absent; the original notebook files cannot be located here for re-verification. The organized and refined copies remain in their numbered research sections.

The original source locations below document the paths before migration. SHA-256 values are retained from the prior migration record; they are historical values, not hashes recomputed against the missing archive files in this workspace. The research audit documents under `docs/` describe the pre-migration layout where applicable.

## Verification

- 14 organized source copies and 14 refined copies are present in the numbered research sections.
- `08_Original_Notebooks_Archive/` is absent from the current workspace, so the 14 archive paths recorded below are not verified as present.
- SHA-256 values and notebook cell/output counts below come from the earlier migration record; archive-to-copy hashes could not be rechecked in this workspace.
- The original source folders named in the table are not present at the repository root.
- Notebooks were not executed as part of this file-organization task.

## Notebook mapping

| Original location before migration | Organized copy | Archive path recorded (currently absent) | SHA-256 in prior migration record | Cells / code / markdown / outputs recorded then |
|---|---|---|---|---:|
| `binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb` | [01_binary_data_preprocessing.ipynb](../01_Binary_Classification/01_binary_data_preprocessing.ipynb) | `08_Original_Notebooks_Archive/binary_1dTinyML_CNN/ECG-Thesis-Data Preprocessing-DataCreation.ipynb` | `487D0492EDA260038758ECC6FE298080E51560D360A0E4CFB270224C76E1DAC0` | 42 / 39 / 3 / 34 |
| `binary_1dTinyML_CNN/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb` | [02_binary_model_comparison_and_training.ipynb](../01_Binary_Classification/02_binary_model_comparison_and_training.ipynb) | `08_Original_Notebooks_Archive/binary_1dTinyML_CNN/BaselinevsTinyMLModelvsCNN-LSTMvsResNet.ipynb` | `E2C0361AC46AD8B8E098F8F651C1124C62B70BC7641161B6F9FE8FE857A281B9` | 94 / 94 / 0 / 106 |
| `Quality-Conditioned-Evidential-Model/Notebook1_preprocessing.ipynb` | [01_qce_preprocessing_and_quality_augmentation.ipynb](../02_Quality_Conditioned_Learning/01_qce_preprocessing_and_quality_augmentation.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Notebook1_preprocessing.ipynb` | `FC5883F45064DE1988A38CF9CB7C25D3E598500FE0D424DF4E5BA907BD80794A` | 24 / 23 / 1 / 20 |
| `Quality-Conditioned-Evidential-Model/Notebook4_Qualityconditioning branch.ipynb` | [02_quality_conditioned_model_training.ipynb](../02_Quality_Conditioned_Learning/02_quality_conditioned_model_training.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Notebook4_Qualityconditioning branch.ipynb` | `E2D2EFD084A954E8A6840A9ED1563E1B895ED5F6A65D9F03244FD6D622DCA45D` | 11 / 11 / 0 / 14 |
| `Quality-Conditioned-Evidential-Model/Notebook3.ipynb` | [01_evidential_model_training.ipynb](../03_Evidential_Learning/01_evidential_model_training.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Notebook3.ipynb` | `38042E6435637A760985943B96472C90F354F675C16E2F3BE40648A8B94CDDB4` | 14 / 14 / 0 / 19 |
| `Quality-Conditioned-Evidential-Model/Compression, Post-Compression Calibration, and Feasibility.ipynb` | [01_qce_pruning_and_tflite_conversion.ipynb](../04_TinyML_Optimisation/01_qce_pruning_and_tflite_conversion.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Compression, Post-Compression Calibration, and Feasibility.ipynb` | `5DA1698D52B71A75E837206D51FA92879FACC72A892035E5F2A47A7F02884BCF` | 10 / 10 / 0 / 12 |
| `binary_1dTinyML_CNN/Pruning,_Quantization_&Edgedeployment.ipynb` | [02_binary_pruning_and_tflite_experiment.ipynb](../04_TinyML_Optimisation/02_binary_pruning_and_tflite_experiment.ipynb) | `08_Original_Notebooks_Archive/binary_1dTinyML_CNN/Pruning,_Quantization_&Edgedeployment.ipynb` | `C891EE468415B3E3EC71AE2A8818A639BC28660C598500164BC13E4541B3818F` | 16 / 16 / 0 / 24 |
| `Quality-Conditioned-Evidential-Model/Notebook2.ipynb` | [01_qce_baseline_training_and_evaluation.ipynb](../05_Model_Evaluation/01_qce_baseline_training_and_evaluation.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Notebook2.ipynb` | `248C366D3AE3F3292F2428DFA2BF00649013D8F6EC87F456E6B0B649EE3F3844` | 14 / 14 / 0 / 16 |
| `Quality-Conditioned-Evidential-Model/Notebook5_calibrationunderdegradation.ipynb` | [02_qce_calibration_under_degradation.ipynb](../05_Model_Evaluation/02_qce_calibration_under_degradation.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Notebook5_calibrationunderdegradation.ipynb` | `59C28CD18F2B0311629EB6137028AA37DDE5DC9C421C4B01BE4E01D117FC50B2` | 14 / 14 / 0 / 13 |
| `binary_1dTinyML_CNN/Robustness_testing.ipynb` | [01_binary_robustness_tests.ipynb](../06_Experimental_Extensions/01_binary_robustness_tests.ipynb) | `08_Original_Notebooks_Archive/binary_1dTinyML_CNN/Robustness_testing.ipynb` | `4C8A5DBAB8C0C186FA6B61A23BB9C7D3CC1DDAF73D337469572E802A2B7033A5` | 16 / 16 / 0 / 16 |
| `binary_1dTinyML_CNN/ExplainabilityusingGradCAM.ipynb` | [02_binary_gradcam_explainability.ipynb](../06_Experimental_Extensions/02_binary_gradcam_explainability.ipynb) | `08_Original_Notebooks_Archive/binary_1dTinyML_CNN/ExplainabilityusingGradCAM.ipynb` | `BDCBD141A1487BF8A15E6C7F5F3F5497E011F3CD6B8A69F283EE89110BAA2964` | 12 / 12 / 0 / 17 |
| `binary_1dTinyML_CNN/RobustnessTesting -2.ipynb` | [03_binary_gradcam_robustness.ipynb](../06_Experimental_Extensions/03_binary_gradcam_robustness.ipynb) | `08_Original_Notebooks_Archive/binary_1dTinyML_CNN/RobustnessTesting -2.ipynb` | `DA88D613B7A825E6AEF64665D3050DD66CA8FB8665D6C44D3A50141891A2E89A` | 10 / 10 / 0 / 11 |
| `Quality-Conditioned-Evidential-Model/Notebook6_QualityvsPathology.ipynb` | [04_qce_quality_vs_pathology.ipynb](../06_Experimental_Extensions/04_qce_quality_vs_pathology.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Notebook6_QualityvsPathology.ipynb` | `45FF8BADDDEE4A57571A130376A9DAD617943B9D02CAB7EBF828569F10E32174` | 7 / 7 / 0 / 7 |
| `Quality-Conditioned-Evidential-Model/Explainability.ipynb` | [05_qce_gradcam_explainability.ipynb](../06_Experimental_Extensions/05_qce_gradcam_explainability.ipynb) | `08_Original_Notebooks_Archive/Quality-Conditioned-Evidential-Model/Explainability.ipynb` | `CAB98CBA4CFAE2B0B3BAFCE50365B6864819A5362BABE78CFA46FB4BC12B27D6` | 10 / 10 / 0 / 10 |

## Organization notes

- Each notebook has one primary destination to avoid creating new, ambiguous duplicate implementations. Cross-cutting topics remain described in the approved component map and notebook inventory.
- The filenames communicate a primary topic, not a claim that the notebook is independently reproducible or that its numeric prefix establishes a verified global execution order. Use [NOTEBOOK_EXECUTION_ORDER.md](NOTEBOOK_EXECUTION_ORDER.md) and [EXECUTION_FLOW.md](EXECUTION_FLOW.md) for documented dependency evidence and caveats.
- No methodology, result, or execution dependency was changed as part of the migration.

## Refined reading copies

On 2026-12-12, a separate `refined/` reading copy was created for each of the 14 organized notebooks. The organized source copies remain in place. The archive originals are absent from this workspace snapshot, so their current preservation cannot be confirmed. Refined copies add an objective, purpose, input/dependency description, preprocessing/model/procedure/evaluation notes, stage headings adjacent to relevant code, interpretation/limitations/next-stage sections, and concise comments at selected complex functions.

The refined notebook links and branch-aware dependency order are maintained in [NOTEBOOK_EXECUTION_ORDER.md](NOTEBOOK_EXECUTION_ORDER.md). Code-cell order, execution counts, and saved outputs were preserved. The two QCE preprocessing cells containing bare `pip install wfdb` and `pip install neurokit2` were corrected to `%pip install ...` in the refined copy only; the original strings were invalid Python syntax, and the change does not alter the research algorithm. No notebook was executed.

Verification after refinement:

- 14 refined copies were created in the corresponding research sections.
- All 290 code cells passed static Python compilation after removing notebook shell/magic commands; no notebook code was executed.
- Original organized code cells, Markdown, saved outputs, and execution counts were checked against each refined copy. The only code differences are explanatory `# Research note:` comments and the two documented `%pip` syntax repairs.
- Relative links between refined notebooks resolve.
- The SHA-256 values above are retained as historical migration evidence; only organized and refined files are currently available for local verification.
