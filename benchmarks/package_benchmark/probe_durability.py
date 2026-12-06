"""Independent minimal live reproducer: one transaction insert, one ordinary insert.

No failed transactions, rollback controls, 80-package records, or solver calls.
Uses a fresh isolated process/database. A failure is recorded, not hidden.
"""
import argparse
import json
from pathlib import Path
from .run import Engine
from .stores import GigiStore
from .fixtures import row
from .freeze import file_hash


def main():
    p=argparse.ArgumentParser(); p.add_argument('--binary',type=Path,required=True); p.add_argument('--output',type=Path,required=True); args=p.parse_args()
    out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    engine=Engine(args.binary.resolve(),out)
    result={'binary_sha256':file_hash(args.binary),'before':{},'after':{},'scope':'abrupt owned-process termination after acknowledged writes, no manual snapshot'}
    try:
        engine.start()
        with (out/'http_receipts.jsonl').open('w',encoding='utf-8') as receipt:
            for atomic in [True,False]:
                store=GigiStore(engine.url,engine.key,'probe_'+str(atomic).lower(),receipt)
                record=row('only-case','source',1,{'measurement':123.})
                store.put('only-case',[record],atomic=atomic)
                result['before'][str(atomic)]=len(store.read('only-case'))
            engine.stop(); engine.start()
            for atomic in [True,False]:
                store=GigiStore(engine.url,engine.key,'probe_'+str(atomic).lower(),receipt,create=False)
                result['after'][str(atomic)]=len(store.read('only-case'))
    finally:
        engine.stop()
        (out/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
