# Clinica registration batching and recovery

The completed run used Clinica `t1-linear` with one subject process at a time (`--n_procs 1`) because ANTs registration is memory intensive. The 213-subject candidate manifest was split into ten batches. Working directories were isolated per batch and cleared between attempts.

## Standard batch run

```bash
clinica run t1-linear "$BIDS_DIR" "$CAPS_DIR" \
  -tsv "$BATCH_TSV" \
  -wd "$WORK_DIR" \
  --n_procs 1
```

The TSV has two columns: `participant_id` (for example `sub-3281`) and `session_id` (for example `ses-M00`).

## Recovery approach used

A batch that failed was not blindly rerun in the same work directory. The recovery helper processes pending subjects one at a time, creates a fresh temporary work directory for each attempt, and verifies the expected CAPS output before marking the subject complete. Patient `3869` was excluded after repeated invalid/missing BIDS NIfTI conversion output. A test recovery was performed for subject `5007`, followed by the remaining pending subjects.

The original helper files were named `run_registration_batch.py`, `run_conversion_batch.py`, and `recover_step4.py`. Their exact original source could not be verified; the scripts in this repository are functional reconstructions of the documented approach.

## Expected output

```
<CAPS_DIR>/subjects/sub-<ID>/ses-M00/t1_linear/
  *_desc-Crop_res-1x1x1_T1w.nii.gz
```

Do not delete a work directory while a Clinica/ANTs process is still running. Check process status and preserve logs before cleanup.
