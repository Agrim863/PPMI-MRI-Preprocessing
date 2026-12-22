#!/usr/bin/env python3
"""Skull-strip Clinica registered T1 volumes with FSL BET."""
import argparse,json,subprocess
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",default="config/project.example.json");ap.add_argument("--force",action="store_true")
    a=ap.parse_args();cfg=json.loads(Path(a.config).read_text())
    caps=Path(cfg["caps_dir"]);frac=str(cfg.get("bet_fraction",0.4))
    inputs=sorted(caps.glob("subjects/sub-*/ses-*/t1_linear/*_desc-Crop_res-1x1x1_T1w.nii.gz"))
    if not inputs: raise SystemExit("No registered T1 files found; run step 4 first.")
    ok=failed=0
    for src in inputs:
        dst=src.with_name(src.name.replace("_desc-Crop_res-1x1x1_T1w.nii.gz","_brain.nii.gz"))
        if dst.exists() and not a.force: print(f"SKIP {dst.name}");ok+=1;continue
        cmd=["bet",str(src),str(dst),"-f",frac,"-g","0"]
        r=subprocess.run(cmd,text=True,capture_output=True)
        if r.returncode==0 and dst.exists(): print(f"OK {dst}");ok+=1
        else: print(f"FAIL {src}: {r.stderr[-1000:]}");failed+=1
    print(f"Skull stripping: {ok} succeeded/present; {failed} failed.")
    if failed: raise SystemExit(1)
if __name__=="__main__":main()
