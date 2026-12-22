#!/usr/bin/env python3
"""Convert a subset of rows from a selected manifest, useful for controlled retries."""
import argparse,csv,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--manifest",required=True);p.add_argument("--config",default="config/project.example.json")
p.add_argument("--subjects",required=True,help="Comma-separated subject IDs")
a=p.parse_args()
wanted=set(a.subjects.split(","))
with open(a.manifest,newline="") as f:rows=list(csv.DictReader(f))
tmp=Path(a.manifest).with_name("manifest_retry_tmp.csv")
selected=[r for r in rows if r["subject"] in wanted]
if not selected:raise SystemExit("No requested subjects found in manifest.")
with tmp.open("w",newline="") as f:
 w=csv.DictWriter(f,fieldnames=selected[0].keys());w.writeheader();w.writerows(selected)
try:raise SystemExit(subprocess.run([sys.executable,"scripts/02_convert_to_bids.py","--config",a.config,"--manifest",str(tmp)]).returncode)
finally:tmp.unlink(missing_ok=True)
