#!/usr/bin/env python3
"""Run one explicitly named Clinica batch TSV with a fresh work directory."""
import argparse,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--bids",required=True);p.add_argument("--caps",required=True)
p.add_argument("--tsv",required=True);p.add_argument("--work",required=True)
p.add_argument("--n-procs",type=int,default=1);p.add_argument("--keep-work",action="store_true")
a=p.parse_args(); work=Path(a.work)
if work.exists(): shutil.rmtree(work)
work.mkdir(parents=True)
cmd=["clinica","run","t1-linear",a.bids,a.caps,"-tsv",a.tsv,"-wd",str(work),"--n_procs",str(a.n_procs)]
print("Running:", " ".join(cmd))
try: raise SystemExit(subprocess.run(cmd).returncode)
finally:
    if not a.keep_work and work.exists(): shutil.rmtree(work)
