#!/usr/bin/env python3
"""Validate final normalized NIfTI volumes and export a local QC CSV."""
import argparse,csv,json
from pathlib import Path
import nibabel as nib
import numpy as np

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",default="config/project.example.json");a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text());root=Path(cfg["output_dir"]);target=tuple(cfg.get("target_shape",[128,128,128]))
    rows=[]
    for p in sorted(root.glob("sub-*/ses-*/*_128x128x128.nii.gz")):
        try:
            img=nib.load(str(p));arr=img.get_fdata(dtype=np.float32)
            finite=bool(np.isfinite(arr).all());lo=float(np.nanmin(arr));hi=float(np.nanmax(arr))
            ok=arr.shape==target and finite and lo>=-1e-5 and hi<=1.00001
            rows.append({"file":str(p),"shape":"x".join(map(str,arr.shape)),"min":lo,"max":hi,"finite":finite,"valid":ok})
        except Exception as e:
            rows.append({"file":str(p),"shape":"","min":"","max":"","finite":False,"valid":False,"error":str(e)})
    report=Path(cfg["reports_dir"]);report.mkdir(parents=True,exist_ok=True)
    out=report/"final_output_qc.csv"
    if rows:
        with out.open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
    valid=sum(bool(r["valid"]) for r in rows)
    print(f"Found {len(rows)} final volumes; {valid} passed QC; {len(rows)-valid} failed.")
    print(f"QC report: {out}")
    if valid!=len(rows): raise SystemExit(1)
if __name__=="__main__":main()
