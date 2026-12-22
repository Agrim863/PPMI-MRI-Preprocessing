#!/usr/bin/env python3
"""Inventory DICOM series and write reviewable candidates; never auto-select silently."""
import argparse, csv, json, os
from collections import defaultdict
from pathlib import Path
import pydicom

def read_config(path):
    with open(path) as f: return json.load(f)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--config",default="config/project.example.json")
    args=ap.parse_args()
    cfg=read_config(args.config)
    root=Path(cfg["dicom_root"])
    reports=Path(cfg["reports_dir"]); reports.mkdir(parents=True,exist_ok=True)
    meta_path=Path(cfg["metadata_csv"])
    meta={}
    if meta_path.exists():
        with meta_path.open(newline="",encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                sid=str(row.get("Subject ID","")).strip()
                if sid: meta[sid]=row
    # Group by the containing series directory. PPMI downloads often place a
    # series folder (e.g. I301422) below subject/description/date.
    series=defaultdict(lambda: {"files":0,"description":"","date":"","image_id":"","subject":""})
    dicom_count=0
    for file in root.rglob("*"):
        if not file.is_file() or file.suffix.lower() not in {".dcm",".ima",""}: continue
        try:
            ds=pydicom.dcmread(str(file),stop_before_pixels=True,force=True,specific_tags=[
                "PatientID","SeriesDescription","SeriesInstanceUID","StudyDate",
                "AcquisitionDate","SeriesDate","StudyDescription","SOPClassUID"
            ])
            if not getattr(ds,"SeriesInstanceUID",None): continue
            # Subject folder is the first directory below the configured root.
            rel=file.relative_to(root)
            subject=rel.parts[0] if len(rel.parts)>1 else str(getattr(ds,"PatientID",""))
            series_dir=file.parent
            key=(subject,str(ds.SeriesInstanceUID))
            rec=series[key]; rec["files"]+=1; rec["subject"]=subject
            rec["description"]=str(getattr(ds,"SeriesDescription","")).strip()
            rec["date"]=str(getattr(ds,"AcquisitionDate",getattr(ds,"SeriesDate",getattr(ds,"StudyDate",""))))
            rec["image_id"]=series_dir.name
            rec["dicom_dir"]=str(series_dir)
            dicom_count+=1
        except Exception:
            continue
    rows=[]
    for rec in series.values():
        desc=rec["description"].lower()
        rec["t1_candidate"]=bool(any(k in desc for k in ("mprage","mp-rage","spgr","fspgr","t1")))
        rows.append(rec)
    rows.sort(key=lambda x:(x["subject"],x["date"],x["description"]))
    inventory=reports/"series_inventory.csv"
    fields=["subject","image_id","date","description","files","t1_candidate","dicom_dir"]
    with inventory.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    # Candidates are deliberately not final manifest selections. Human review
    # is needed to disambiguate repeat scans and non-T1 series.
    cand=reports/"manifest_candidates.csv"
    with cand.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["subject","dicom_dir","series_description","acquisition_date","image_data_id","selection_note"])
        w.writeheader()
        for r in rows:
            if r["t1_candidate"]:
                w.writerow({"subject":r["subject"],"dicom_dir":r["dicom_dir"],"series_description":r["description"],
                            "acquisition_date":r["date"],"image_data_id":r["image_id"],"selection_note":"REVIEW: confirm T1w suitability and repeat status"})
    print(f"Scanned {dicom_count:,} DICOM files; found {len(rows)} series.")
    print(f"Inventory: {inventory}\nCandidates for manual review: {cand}")
    if meta and len(meta)!=len({r["subject"] for r in rows}):
        print(f"Note: metadata CSV has {len(meta)} unique Subject IDs; DICOM inventory has {len({r['subject'] for r in rows})} subject folders.")

if __name__=="__main__": main()
