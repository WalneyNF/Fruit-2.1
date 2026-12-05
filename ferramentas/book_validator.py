"""Validador Polyglot estrutural, sem alterar originais."""
import argparse, hashlib, struct, json
from pathlib import Path
def validate(path):
    path=Path(path); sha=hashlib.sha256(); prev=-1; count=bad=zero=duplicates=0; last=None
    with path.open("rb") as f:
        while raw:=f.read(16):
            sha.update(raw)
            if len(raw)!=16: return {"file":str(path),"valid":False,"error":"registro truncado"}
            k,m,w,_=struct.unpack(">QHHI",raw); count+=1
            bad+=k<prev; zero+=w==0; duplicates+=(k,m)==last; prev=k; last=(k,m)
    return {"file":str(path),"valid":bad==0,"records":count,"descending_keys":bad,"zero_weights":zero,"adjacent_duplicates":duplicates,"sha256":sha.hexdigest()}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("files",nargs="+");a=p.parse_args();r=[validate(x) for x in a.files];print(json.dumps(r,indent=2));raise SystemExit(not all(x["valid"] for x in r))
