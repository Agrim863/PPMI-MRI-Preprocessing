#!/usr/bin/env python3
"""Write minimal BIDS dataset metadata from the reviewed manifest."""
import argparse,csv,json
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--config",default="config/project.example.json")
    ap.add_argument("--manifest")
    a=ap.parse_args(); cfg=json.loads(Path(a.config).read_text())
    manifest=Path(a.manifest or cfg["manifest_csv"]); bids=Path(cfg["bids_dir"])
    bids.mkdir(parents=True,exist_ok=True)
    desc={"Name":"PPMI T1 MRI dataset","BIDSVersion":"1.8.0","DatasetType":"raw",
          "License":"Use subject to the PPMI Data Use Agreement",
          "Acknowledgements":"Data used in this project were obtained from the Parkinson's Progression Markers Initiative (PPMI)."}
    (bids/"dataset_description.json").write_text(json.dumps(desc,indent=2)+"\n")
    # The metadata CSV used in this project did not establish clinical visit
    # labels. Do not write a diagnosis column from an unverified source.
    subjects=set()
    with manifest.open(newline="") as f:
        for row in csv.DictReader(f): subjects.add(str(row["subject"]).strip())
    with (bids/"participants.tsv").open("w") as f:
        f.write("participant_id\n")
        for sub in sorted(subjects): f.write(f"sub-{sub}\n")
    print(f"Wrote BIDS metadata for {len(subjects)} participants in {bids}")
if __name__=="__main__":main()
