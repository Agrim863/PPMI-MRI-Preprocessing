#!/usr/bin/env python3
"""Run Clinica t1-linear in resumable small batches (one process per run)."""
import argparse,csv,json,glob,os,shutil,subprocess
from pathlib import Path

def output_exists(caps,sub,ses):
    p=caps/"subjects"/sub/ses/"t1_linear"
    return bool(list(p.glob("*_desc-Crop_res-1x1x1_T1w.nii.gz"))) if p.exists() else False

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--config",default="config/project.example.json")
    ap.add_argument("--batch-size",type=int)
    ap.add_argument("--n-procs",type=int)
    ap.add_argument("--keep-work",action="store_true")
    a=ap.parse_args(); cfg=json.loads(Path(a.config).read_text())
    bids=Path(cfg["bids_dir"]);caps=Path(cfg["caps_dir"]);work=Path(cfg["work_dir"])
    ses="ses-"+cfg.get("session","M00")
    size=a.batch_size or int(cfg.get("registration_batch_size",10))
    nprocs=a.n_procs or int(cfg.get("registration_n_procs",1))
    excluded=set(cfg.get("excluded_subjects",[]))
    t1s=sorted(bids.glob("sub-*/ses-*/anat/*_T1w.nii.gz"))
    pending=[]
    for p in t1s:
        sub=p.parts[-4]; session=p.parts[-3]
        sid=sub.removeprefix("sub-")
        if sid in excluded: print(f"EXCLUDED sub-{sid}");continue
        if not output_exists(caps,sub,session): pending.append((sub,session))
    print(f"{len(t1s)} T1w files found; {len(pending)} pending registration.")
    caps.mkdir(parents=True,exist_ok=True)
    for start in range(0,len(pending),size):
        batch=pending[start:start+size]; index=start//size+1
        tsv=work.parent/f"registration_batch_{index:02d}.tsv"
        tsv.parent.mkdir(parents=True,exist_ok=True)
        with tsv.open("w",newline="") as f:
            w=csv.writer(f,delimiter="\t");w.writerow(["participant_id","session_id"]);w.writerows(batch)
        if work.exists(): shutil.rmtree(work)
        work.mkdir(parents=True,exist_ok=True)
        cmd=["clinica","run","t1-linear",str(bids),str(caps),"-tsv",str(tsv),"-wd",str(work),"--n_procs",str(nprocs)]
        print(f"\nBATCH {index}: {len(batch)} subjects; command: {' '.join(cmd)}")
        result=subprocess.run(cmd)
        if result.returncode: print(f"WARNING batch {index} returned {result.returncode}; rerun to retry missing subjects.")
        if not a.keep_work and work.exists(): shutil.rmtree(work)
    outputs=list(caps.glob("subjects/sub-*/ses-*/t1_linear/*_desc-Crop_res-1x1x1_T1w.nii.gz"))
    print(f"Registered outputs present: {len(outputs)}")
if __name__=="__main__":main()
