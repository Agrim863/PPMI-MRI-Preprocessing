#!/usr/bin/env python3
"""Resize BET outputs to 128^3, clip negatives, min-max normalize to [0,1]."""
import argparse,json
from pathlib import Path
import nibabel as nib
import numpy as np
from scipy.ndimage import zoom

def fit_shape(data,target):
    # scipy zoom can differ by one voxel due to floating-point rounding.
    out=np.zeros(target,dtype=data.dtype)
    src_slices=tuple(slice(0,min(data.shape[i],target[i])) for i in range(3))
    dst_slices=tuple(slice(0,min(data.shape[i],target[i])) for i in range(3))
    out[dst_slices]=data[src_slices]
    return out

def resize_and_normalize(input_path,output_path,target_shape=(128,128,128)):
    img=nib.load(str(input_path)); data=img.get_fdata(dtype=np.float32)
    if data.ndim!=3: raise ValueError(f"Expected 3D NIfTI, got shape {data.shape}")
    src=np.asarray(data.shape[:3],dtype=float);dst=np.asarray(target_shape,dtype=float)
    factors=dst/src
    resized=zoom(data,factors,order=3)
    if resized.shape!=tuple(target_shape): resized=fit_shape(resized,tuple(target_shape))
    resized=np.clip(resized,0,None)
    vmin=float(resized.min());vmax=float(resized.max())
    if vmax>vmin: resized=(resized-vmin)/(vmax-vmin)
    else: resized=np.zeros_like(resized,dtype=np.float32)
    # Geometry correction used in the completed run: preserve the spatial
    # extent when mapping voxel indices from source dimensions to target.
    voxel_scale=(src-1)/(dst-1)
    new_affine=img.affine.copy()
    new_affine[:3,:3]=img.affine[:3,:3] @ np.diag(voxel_scale)
    header=img.header.copy();header.set_data_dtype(np.float32)
    out=nib.Nifti1Image(resized.astype(np.float32),new_affine,header)
    out.set_qform(new_affine,code=1);out.set_sform(new_affine,code=1)
    output_path.parent.mkdir(parents=True,exist_ok=True);nib.save(out,str(output_path))
    return resized.shape,float(resized.min()),float(resized.max())

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",default="config/project.example.json");ap.add_argument("--force",action="store_true")
    a=ap.parse_args();cfg=json.loads(Path(a.config).read_text())
    caps=Path(cfg["caps_dir"]);outroot=Path(cfg["output_dir"]);target=tuple(cfg.get("target_shape",[128,128,128]))
    inputs=sorted(caps.glob("subjects/sub-*/ses-*/t1_linear/*_brain.nii.gz"))
    if not inputs: raise SystemExit("No *_brain.nii.gz files found; run step 5 first.")
    for src in inputs:
        sub=next(p for p in src.parts if p.startswith("sub-"));ses=next(p for p in src.parts if p.startswith("ses-"))
        dst=outroot/sub/ses/f"{sub}_{ses}_{target[0]}x{target[1]}x{target[2]}.nii.gz"
        if dst.exists() and not a.force: print(f"SKIP {sub}/{ses}");continue
        shape,lo,hi=resize_and_normalize(src,dst,target)
        print(f"OK {sub}/{ses}: shape={shape}, range=[{lo:.4f},{hi:.4f}] -> {dst}")
if __name__=="__main__":main()
