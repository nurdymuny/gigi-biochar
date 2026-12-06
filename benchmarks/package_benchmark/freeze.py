"""Freeze corpus, separate oracle, protocol and evaluator before arm execution."""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
from .fixtures import write,SEED

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def file_hash(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(); p.add_argument('--directory',type=Path,default=HERE/'frozen_v2'); args=p.parse_args()
    write(args.directory)
    paths=sorted(HERE.glob('*.py'))+[HERE/'DESIGN.md',HERE/'requirements.txt',HERE/'protocol_snapshot.txt']
    paths += [args.directory/'packages.json',args.directory/'oracle.json']
    manifest={'version':'v2','seed':SEED,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'corrupted':40,'valid':40,'absolute_tolerance':1e-9,'relative_tolerance':1e-9,
              'files':{str(f.relative_to(ROOT)).replace('\\','/'):file_hash(f) for f in paths}}
    (args.directory/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Frozen. Manifest SHA256:',file_hash(args.directory/'manifest.json'))


if __name__=='__main__': main()
