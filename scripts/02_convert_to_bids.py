#!/usr/bin/env python3
"""Convert manually selected DICOM series to BIDS with dcm2bids."""
import argparse,csv,json,os,shutil,subprocess
from pathlib import Path

PASSES=[
    ["*T1*"],
    ["*MPRAGE*","*FSPGR*","*mprage*","*SPGR*"],
    ["*MP-RAGE*","*3D*"],
]

def write_config(path,patterns):
    payload={"descriptions":[{"datatype":"anat","suffix":"T1w","criteria":{"SeriesDescription":p}} for p in patterns]}
    path.write_text(json.dumps(payload,indent=2))

def expected(out,sub,ses):
    return out/f"sub-{sub}"/f"ses-{ses}"/"anat"/f"sub-{sub}_ses-{ses}_T1w.nii.gz"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--config",default="config/project.example.json")
    ap.add_argument("--manifest")
    a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text())
    manifest=Path(a.manifest or cfg["manifest_csv"])
    out=Path(cfg["bids_dir"]); out.mkdir(parents=True,exist_ok=True)
    session=cfg.get("session","M00")
    with manifest.open(newline="") as f: rows=list(csv.DictReader(f))
    remaining={}
    for r in rows:
        sub=str(r["subject"]).strip()
        d=Path(r["dicom_dir"])
        if not d.is_dir(): print(f"SKIP sub-{sub}: missing DICOM directory {d}");continue
        if expected(out,sub,session).is_file(): print(f"DONE sub-{sub}: output exists");continue
        remaining[sub]=r
    config_path=Path(cfg.get("bids_config_path",str(Path.home()/"ppmi_bids_config.json")))
    for pass_no,patterns in enumerate(PASSES,1):
        if not remaining: break
        write_config(config_path,patterns)
        print(f"PASS {pass_no}: {patterns}; {len(remaining)} subjects pending")
        failed={}
        for sub,r in remaining.items():
            tmp=out/"tmp_dcm2bids"/f"sub-{sub}_ses-{session}"
            if tmp.exists(): shutil.rmtree(tmp)
            cmd=["dcm2bids","-d",r["dicom_dir"],"-p",sub,"-s",session,"-c",str(config_path),"-o",str(out),"--force_dcm2bids"]
            res=subprocess.run(cmd,text=True,capture_output=True)
            if expected(out,sub,session).is_file():
                print(f"OK sub-{sub}")
            else:
                print(f"NO T1w output for sub-{sub}; exit={res.returncode}")
                if res.stderr: print(res.stderr[-1200:])
                failed[sub]=r
        remaining=failed
    print(f"Conversion complete: {len(rows)-len(remaining)} selected rows produced output; {len(remaining)} pending.")
    if remaining: print("Review SeriesDescription/configuration for:",", ".join(remaining))
if __name__=="__main__":main()
