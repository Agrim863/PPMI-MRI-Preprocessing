# Cohort and series selection record

This document records the selection decisions used in the completed processing run. It is not a substitute for the access-controlled subject-level manifest or the source PPMI download records.

## Source inventory

- Four downloaded ZIP batches were extracted into the PPMI PD directory.
- 218 subject folders were present.
- The DICOM inventory contained 242 MRI series and 38,905 DICOM files.
- The available search/export CSV had the columns `Subject ID`, `Sex`, `Age`, and `Description`. It did not provide Visit or Image Data ID columns. The series inventory therefore came from DICOM headers and the on-disk folder hierarchy.

## Provisional selection

- 213 subjects were provisionally selected for the registration cohort.
- 194 subjects had one eligible T1 candidate.
- 19 subjects had same-day MPRAGE / MPRAGE Repeat alternatives; the non-repeat acquisition was provisionally selected.
- Five subjects were held out for manual review because their multiple candidate series were ambiguous: `3510`, `40338`, `40533`, `40534`, `40541`.
- Subject `3869` was later excluded from registration after repeated missing/invalid BIDS NIfTI conversion output.
- The completed registration run recorded 212 valid outputs.

## Reconstructing the review manifest

1. Run `scripts/01_inventory_dicom.py`.
2. Review `reports/series_inventory.csv` and `reports/manifest_candidates.csv` locally.
3. For each participant, inspect series description, acquisition date, image-data folder, number of files, and image quality / sequence identity as permitted by the study protocol.
4. Resolve repeat acquisitions and ambiguous participants manually. Do not infer a clinical baseline visit from the folder date.
5. Save the selected rows as `config/manifest_selected.csv` in the local working copy. This participant-level file is intentionally ignored by Git.
6. Confirm excluded/held-out subjects in the local project configuration before running conversion and registration.

The `ses-M00` session name used by the BIDS conversion is a processing label. The metadata supplied for this run did not establish that the selected scan was clinically collected at baseline.
