"""Static privacy check: fail if app code imports networking modules."""
import pathlib, sys
bad=("import socket","import urllib","import requests","http.client","urlopen")
hits=[]
for p in pathlib.Path("gestly").rglob("*.py"):
    for i,line in enumerate(p.read_text().splitlines(),1):
        if any(b in line for b in bad): hits.append(f"{p}:{i}:{line.strip()}")
print("\n".join(hits) if hits else "OK: no networking imports in gestly/")
sys.exit(1 if hits else 0)
