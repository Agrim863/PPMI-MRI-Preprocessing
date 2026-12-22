# PPMI Parkinson's MRI preprocessing

Reconstructed, reproducible code for the PPMI T1-weighted MRI preprocessing workflow used in this project.

> **Provenance:** This repository is a reconstruction based on the recorded run configuration, workflow decisions, and the upstream project snapshot below. It is not claimed to be a byte-for-byte recovery of the deleted working directory. The upstream project was inspected at commit `bfc9abe376cfeac7fb54285145959ae04abb03c1`:
> [MethEthPro/mri-preprocessing](https://github.com/MethEthPro/mri-preprocessing/tree/bfc9abe376cfeac7fb54285145959ae04abb03c1).

## What the workflow does

1. Inventory DICOM series and prepare a candidate manifest.
2. Review/select one eligible T1-weighted series per subject.
3. Convert selected DICOM series to BIDS NIfTI using dcm2bids.
4. Add BIDS dataset metadata.
5. Run Clinica `t1-linear` in small, resumable batches.
6. Skull-strip registered T1 volumes with FSL BET (`-f 0.4 -g 0`).
7. Resize to 128×128×128, clip negative values, and min-max normalize to [0, 1], preserving spatial geometry in the affine.
8. Validate the final outputs and export a processing manifest.

## Project run facts recorded

- Dataset: PPMI; source data were organized into four downloaded ZIP batches.
- Extracted dataset: 218 subject folders; DICOM inventory: 242 series across 38,905 DICOM files.
- The metadata CSV available for this run contained `Subject ID`, `Sex`, `Age`, and `Description`; it did **not** contain visit or Image Data ID fields. Consequently, `ses-M00` is a BIDS processing-session label, not proof of a clinical baseline visit.
- Candidate selection: 213 subjects were provisionally selected; 194 had one eligible series and 19 had same-day MPRAGE / MPRAGE Repeat alternatives (the non-repeat series was provisionally preferred). Five ambiguous multi-series subjects were held out for manual review: `3510`, `40338`, `40533`, `40534`, `40541`.
- Subject `3869` was excluded from registration after repeated missing/invalid BIDS NIfTI conversion output.
- Final registration/output count recorded: 212 subjects.
- Example source DICOM layout: `PD/<subject>/<series-description>/<acquisition-date>/<Image-Data-ID>/...`.

The subject selection above is a record of the completed run, not a universal PPMI selection rule. Use the reviewed manifest that corresponds to the actual data access and cohort.

## Environment used

The completed run used Ubuntu Server 24.04.5 in a Hyper-V VM, Miniforge/Conda, Python 3.11.18, Clinica 0.12.0, ANTs 2.6.5, dcm2niix, dcm2bids 3.3.1, pydicom, nibabel, NumPy and SciPy. FSL BET was installed in a separate Conda environment and exposed through a small `~/bin/bet` wrapper. See [environment.yml](environment.yml) and [docs/environment.md](docs/environment.md).

## Folder layout

Configure paths in `config/project.json`. Example:

```
PPMI/
  data/PD/
    <subject>/
      <series description>/<date>/<image-data-id>/*.dcm
  metadata/
    idaSearch_10_23_2026.csv
  work/
  outputs/
    bids/
    caps/
    ppmi_128/
```

Never commit PPMI DICOMs, NIfTIs, participant-level metadata, manifests containing participant identifiers, clinical assessment data, or logs. The `.gitignore` excludes common data/output locations. Confirm that any storage or sharing location complies with the PPMI Data Use Agreement and your institution's requirements.

## Run order

Activate the environment and install external neuroimaging tools first. Then:

```bash
python scripts/01_inventory_dicom.py
# Review reports/series_inventory.csv and reports/manifest_candidates.csv.
# Create config/manifest_selected.csv from the candidate file after manual QC.
python scripts/02_convert_to_bids.py
python scripts/03_finalize_bids.py
python scripts/04_run_t1linear_batches.py
python scripts/05_skull_strip.py
python scripts/06_resize_normalize.py
python scripts/07_validate_outputs.py
```

The registration recovery helpers are documented in [docs/registration-recovery.md](docs/registration-recovery.md).

## Important scientific notes

- Series selection must be reviewed; a filename or series-description match alone is not a guarantee that an image is the intended T1-weighted acquisition.
- The project metadata CSV did not provide clinical visit identifiers. Do not describe `ses-M00` as verified baseline.
- The project did not establish diagnosis or clinical-score labels from the four-column metadata CSV. The optional label-building script from the upstream repository is **not** used here because its clinical CSV inputs were not part of this run's confirmed metadata.
- Keep a separate, access-controlled data dictionary and cohort manifest in approved research storage.

## License and attribution

The custom reconstruction in this repository is provided under the MIT License in [LICENSE](LICENSE). The upstream repository is separately attributed above; consult its repository for its licensing terms. PPMI data remain subject to PPMI's terms and are not included here.
