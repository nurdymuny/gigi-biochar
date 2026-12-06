"""Execute a frozen paired 80-package benchmark against SQLite and live GIGI."""
import argparse
import datetime
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import secrets
import socket
import sqlite3
import subprocess
import sys
import time
from urllib.request import urlopen
from urllib.error import URLError
import numpy
import scipy
from .common import canonical,digest,evaluate,validate,FAMILIES
from .fixtures import row
from .freeze import file_hash,ROOT,HERE
from .stores import SQLiteStore,GigiStore


def equivalent(a,b):
    if isinstance(a,dict) and isinstance(b,dict): return a.keys()==b.keys() and all(equivalent(a[k],b[k]) for k in a)
    if isinstance(a,list) and isinstance(b,list): return len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    if isinstance(a,(float,int)) and isinstance(b,(float,int)): return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9)
    return a==b


class Engine:
    def __init__(self,binary,directory):
        self.binary=binary; self.directory=directory; self.key=secrets.token_hex(24); self.process=None
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); self.port=sock.getsockname()[1]
        self.url=f'http://127.0.0.1:{self.port}'
    def start(self):
        env={k:v for k,v in os.environ.items() if not k.startswith(('GIGI_','TIGRIS_','AWS_'))}
        env.update(PORT=str(self.port),GIGI_API_KEY=self.key,GIGI_DATA_DIR=str(self.directory/'database'))
        self.log=(self.directory/'engine.log').open('a',encoding='utf-8')
        self.process=subprocess.Popen([str(self.binary)],env=env,cwd=self.directory,stdout=self.log,stderr=subprocess.STDOUT,
                                      creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        deadline=time.monotonic()+60
        while True:
            if self.process.poll() is not None: raise RuntimeError('owned engine exited; see engine.log')
            try:
                with urlopen(self.url+'/v1/health',timeout=1) as r:
                    if r.status==200: return
            except (URLError,TimeoutError): pass
            if time.monotonic()>deadline: raise TimeoutError('engine readiness')
            time.sleep(.2)
    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try: self.process.wait(timeout=10)
            except subprocess.TimeoutExpired: self.process.kill(); self.process.wait(timeout=10)
        if hasattr(self,'log'): self.log.close()


def collect(store,packages,atomic):
    outcomes={}
    for package in packages:
        case=package['case_id']
        try:
            store.put(case,package['records'],atomic=atomic)
            outcome=evaluate(store.read(case))
            store.save_decision(case,outcome)
        except Exception as error:
            outcome={'decision':'operational_failure','reasons':[],'scored_result':None,
                     'error':f'{type(error).__name__}: {error}'}
        outcomes[case]=outcome
    return outcomes


def score(outcomes,oracle):
    counts={'caught':0,'corrupted_denominator':40,'false_refusals':0,'valid_denominator':40,
            'accepted_valid':0,'accepted_corrupted':0,'wrong_reason_refusals':0,'operational_failures':0}
    families={f:{'caught':0,'false_refusals':0,'operational_failures':0,'invalid':5,'valid':5} for f in FAMILIES}
    for case,truth in oracle.items():
        result=outcomes[case]; family=families[truth['family']]
        if result['decision']=='operational_failure': counts['operational_failures']+=1; family['operational_failures']+=1
        elif truth['valid']:
            if result['decision']=='refuse': counts['false_refusals']+=1; family['false_refusals']+=1
            else: counts['accepted_valid']+=1
        elif result['decision']=='refuse' and result['reasons']==truth['expected_reasons'] and result['scored_result'] is None:
            counts['caught']+=1; family['caught']+=1
        elif result['decision']=='refuse': counts['wrong_reason_refusals']+=1
        else: counts['accepted_corrupted']+=1
    return dict(counts,by_family=families)


def mutations(stores,packages,oracle,out):
    source=(HERE/'common.py').read_text(encoding='utf-8')
    controls=[]
    for family in FAMILIES:
        assert source.count('if not check(o):')==1
        mutant=source.replace('if not check(o):',f"if name != {family!r} and not check(o):")
        path=out/(family+'_mutant.py'); path.write_text(mutant,encoding='utf-8')
        namespace={'__name__':'mutated_scientific_validator'}
        exec(compile(mutant,str(path),'exec'),namespace)
        for arm,store in stores.items():
            targeted=[p for p in packages if oracle[p['case_id']]['family']==family]
            baseline=[]; exposed=[]; valid=[]
            for p in targeted:
                rows=store.read(p['case_id']); truth=oracle[p['case_id']]
                reasons=validate(rows); removed=namespace['validate'](rows)
                if truth['valid']: valid.append(reasons==[] and removed==[])
                else:
                    baseline.append(reasons==truth['expected_reasons'])
                    exposed.append(removed==[])
            result={'arm':arm,'removed_check':family,'baseline_rejected':sum(baseline),
                    'invalid_now_eligible':sum(exposed),'valid_still_eligible':sum(valid),
                    'behavioral_gate_fails_after_removal':len(exposed)==5 and all(exposed) and all(baseline) and len(valid)==5 and all(valid),
                    'mutated_source_sha256':file_hash(path),
                    'scope':'eligibility validator, before the solver; no compiler/import error counts'}
            controls.append(result)
    return controls


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gigi-repo',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    p.add_argument('--corpus',type=Path,default=HERE/'frozen_v2'); args=p.parse_args()
    out=args.output.resolve()
    if out.exists(): raise FileExistsError('Use a new output directory; never overwrite a run')
    manifest=json.loads((args.corpus/'manifest.json').read_text())
    for name,sha in manifest['files'].items():
        if file_hash(ROOT/name)!=sha: raise RuntimeError('Frozen input/code changed: '+name)
    out.mkdir(parents=True)
    packages=json.loads((args.corpus/'packages.json').read_text())
    report={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'manifest_sha256':file_hash(args.corpus/'manifest.json'),'environment':{'python':sys.version,'platform':platform.platform(),
                'numpy':numpy.__version__,'scipy':scipy.__version__,'sqlite':sqlite3.sqlite_version},'runs':{}}
    repo=args.gigi_repo.resolve()
    report['gigi_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    target=Path(os.environ.get('CARGO_TARGET_DIR',repo/'target')).resolve()
    env=dict(os.environ,CARGO_TARGET_DIR=str(target),CARGO_BUILD_JOBS='2',CARGO_PROFILE_DEV_DEBUG='0')
    with (out/'build.log').open('w',encoding='utf-8') as log:
        subprocess.run(['cargo','build','--locked','--bin','gigi-stream'],cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1200)
    binary=target/'debug'/('gigi-stream.exe' if os.name=='nt' else 'gigi-stream')
    report['binary_sha256']=file_hash(binary); report['binary_mtime_ns']=binary.stat().st_mtime_ns
    engine=Engine(binary,out); open_sql=[]
    try:
        engine.start()
        with (out/'http_receipts.jsonl').open('w',encoding='utf-8') as receipts:
            initial_stores={}
            all_outcomes={}
            for run,atomic in [('primary',True),('clean_replay',True),('without_atomic_batch',False)]:
                stores={'sqlite':SQLiteStore(out/(run+'.sqlite')),
                        'gigi':GigiStore(engine.url,engine.key,'benchmark_'+run,receipts)}
                open_sql.append(stores['sqlite'])
                all_outcomes[run]={}
                # Alternate arm order; primary GIGI first, replay SQLite first.
                for arm in (['gigi','sqlite'] if run!='clean_replay' else ['sqlite','gigi']):
                    outcomes=collect(stores[arm],packages,atomic)
                    all_outcomes[run][arm]=outcomes
                    (out/(run+'_'+arm+'.json')).write_text(json.dumps(outcomes,indent=2)+'\n',encoding='utf-8')
                    print(run,arm,'completed',len(outcomes),'packages',flush=True)
                if run=='primary': initial_stores=stores
            # Oracle opened only after all workflows have emitted their decisions.
            oracle=json.loads((args.corpus/'oracle.json').read_text())
            assert len(packages)==80 and len(oracle)==80 and sum(t['valid'] for t in oracle.values())==40
            for run,arms in all_outcomes.items(): report['runs'][run]={arm:score(results,oracle) for arm,results in arms.items()}
            report['paired_discordant_cases']=[case for case in oracle if not equivalent(all_outcomes['primary']['gigi'][case],all_outcomes['primary']['sqlite'][case])]
            report['clean_replay_equivalent']={arm:equivalent(all_outcomes['primary'][arm],all_outcomes['clean_replay'][arm]) for arm in initial_stores}
            report['atomic_batch_ablation_equivalent']={arm:equivalent(all_outcomes['primary'][arm],all_outcomes['without_atomic_batch'][arm]) for arm in initial_stores}
            mutation_dir=out/'mutations'; mutation_dir.mkdir()
            report['validator_mutations']=mutations(initial_stores,packages,oracle,mutation_dir)
            report['rollback_controls']=[]
            for arm,store in initial_stores.items():
                for atomic in [True,False]:
                    case='rollback-'+str(atomic); planted=row(case,'source',1,{'planted':'must disappear on rollback'})
                    remaining=store.rollback_probe(case,planted,atomic)
                    report['rollback_controls'].append({'arm':arm,'atomic':atomic,'remaining_rows':remaining,'expected':0 if atomic else 1,'pass':remaining==(0 if atomic else 1)})
            # Restart/reopen actual databases, then read and re-evaluate without writes.
            initial_stores['sqlite'].close(); open_sql.remove(initial_stores['sqlite'])
            engine.stop(); engine.start()
            report['restart_details']={}
            for run in all_outcomes:
                reopened={'sqlite':SQLiteStore(out/(run+'.sqlite')),'gigi':GigiStore(engine.url,engine.key,'benchmark_'+run,receipts,create=False)}
                open_sql.append(reopened['sqlite'])
                report['restart_details'][run]={}
                for arm,store in reopened.items():
                    reread={}; record_count=0; missing=[]; record_match=True
                    for package in packages:
                        case=package['case_id']
                        try:
                            rows=store.read(case); record_count+=len(rows)
                            if not rows: missing.append(case)
                            record_match &= equivalent(sorted(rows,key=lambda r:r['rid']),sorted(package['records'],key=lambda r:r['rid']))
                            reread[case]=evaluate(rows)
                        except Exception as error:
                            record_match=False
                            reread[case]={'decision':'operational_failure','reasons':[],'scored_result':None,'error':f'{type(error).__name__}: {error}'}
                    stored=store.decisions()
                    report['restart_details'][run][arm]={'records_returned':record_count,'expected_records':sum(len(p['records']) for p in packages),
                        'missing_cases':missing,'records_equal':record_match,'decisions_equal':equivalent(stored,all_outcomes[run][arm]),
                        'recomputed_equal':equivalent(reread,all_outcomes[run][arm]),'replay_scores':score(reread,oracle)}
            report['restart_equivalent']={arm:all(report['restart_details']['primary'][arm][k] for k in ['records_equal','decisions_equal','recomputed_equal']) for arm in initial_stores}
            report['detection_difference_gigi_minus_sqlite']=report['runs']['primary']['gigi']['caught']/40-report['runs']['primary']['sqlite']['caught']/40
            report['comparison_eligible']=all(report['runs']['primary'][arm]['false_refusals']==0 and report['runs']['primary'][arm]['operational_failures']==0 for arm in initial_stores)
            report['overall_acceptance']=all(report['restart_equivalent'].values()) and all(c['behavioral_gate_fails_after_removal'] for c in report['validator_mutations']) and all(c['pass'] for c in report['rollback_controls']) and all(report['clean_replay_equivalent'].values())
            report['completed']=True
    finally:
        engine.stop()
        for store in open_sql: store.close()
        report['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report['runs']['primary'],indent=2),flush=True)
    assert all(c['behavioral_gate_fails_after_removal'] for c in report['validator_mutations']), 'validator mutation controls failed'
    assert all(c['pass'] for c in report['rollback_controls']), 'rollback controls failed'
    assert all(report['restart_equivalent'].values()), 'restart mismatch'
    assert all(report['clean_replay_equivalent'].values()), 'clean replay mismatch'


if __name__=='__main__': main()
