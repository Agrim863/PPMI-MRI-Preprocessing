#!/usr/bin/env python3
"""Retry pending Clinica t1-linear subjects one at a time in isolated workdirs."""
import argparse,csv,json,shutil,subprocess
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",default="config/project.example.json")
    ap.add_argument("--subjects",help="Optional comma-separated subject IDs, e.g. 5007,5010")
    ap.add_argument("--keep-work",action="store_true");a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text());bids=Path(cfg["bids_dir"]);caps=Path(cfg["caps_dir"])
    workroot=Path(cfg["work_dir"]).parent/"recovery_work";workroot.mkdir(parents=True,exist_ok=True)
    session="ses-"+cfg.get("session","M00");excluded=set(cfg.get("excluded_subjects",[]))
    wanted=set(a.subjects.split(",")) if a.subjects else None
    tsvs=[]
    for p in sorted(bids.glob(f"sub-*/{session}/anat/*_T1w.nii.gz")):
        sub=p.parts[-4];sid=sub.removeprefix("sub-")
        if sid in excluded or (wanted is not None and sid not in wanted):continue
        outdir=caps/"subjects"/sub/session/"t1_linear"
        if list(outdir.glob("*_desc-Crop_res-1x1x1_T1w.nii.gz")) if outdir.exists() else False:continue
        tsvs.append((sub,session))
    print(f"{len(tsvs)} subjects pending one-at-a-time recovery.")
    failed=[]
    for sub,ses in tsvs:
        wd=workroot/sub
        if wd.exists():shutil.rmtree(wd)
        wd.mkdir(parents=True)
        tsv=workroot/f"{sub}.tsv"
        with tsv.open("w") as f:f.write("participant_id\tsession_id\n"+f"{sub}\t{ses}\n")
        cmd=["clinica","run","t1-linear",str(bids),str(caps),"-tsv",str(tsv),"-wd",str(wd),"--n_procs","1"]
        print(f"\nRECOVER {sub}")
        r=subprocess.run(cmd)
        outdir=caps/"subjects"/sub/ses/"t1_linear"
        success=bool(list(outdir.glob("*_desc-Crop_res-1x1x1_T1w.nii.gz"))) if outdir.exists() else False
        if success:print(f"SUCCESS {sub}")
        else:print(f"FAILED {sub} (return code {r.returncode})");failed.append(sub)
        if not a.keep_work and wd.exists():shutil.rmtree(wd)
    print(f"Recovery finished. Failed: {failed}")
if __name__=="__main__":main()
