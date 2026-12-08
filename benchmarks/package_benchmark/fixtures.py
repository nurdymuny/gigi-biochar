"""Deterministic corpus construction; expected labels live only in oracle.json."""
import copy
from pathlib import Path
import json
import math
import random
from .common import canonical, digest, FAMILIES

SEED=20261206


def base(variant):
    feed=1.+.25*variant; duration=1.+.25*variant
    n=[2,4,8,12,20][variant]; release=.3+.1*variant
    units=['mg_PO4/h','ug_P/h','mg_P/L','g_P/h','mg_P/h']
    conversions=[30.973761998/94.971361998,.001,2.,1000.,1.]
    factor=[3600.,60.,1.,60.,3600.][variant]
    ledger={'initial':1.+variant/10,'input':feed*duration,'withdrawal':.1+.02*variant,
            'export':.2+.02*variant,'remaining':0.}
    ledger['remaining']=ledger['initial']+ledger['input']-ledger['withdrawal']-ledger['export']
    source={'unit':units[variant],'value':feed/conversions[variant],'flow_l_h':2.,
            'origin':'start-001','time_unit':['s','min','h','min','s'][variant],
            'times':[t*duration*factor for t in [0.,.2,1.,1.4,2.]],'ledger':ledger,
            'tracer':{'mean_h':1.,'variance_h2':1./n},'revision_note':'initial'}
    analysis={'feed_mg_h':feed,'origin':source['origin'],'times_h':[t*duration for t in [0.,.2,1.,1.4,2.]],
              'phase_h':duration,'ledger':copy.deepcopy(ledger),'material':'lot-fixture', 'ph':6.5}
    model={'capture_rate':.4+.1*variant,'release_rate':release,'revision_note':'initial'}
    calibration={'evidence_class':'calibration','origin':'synthetic_planted_records','conditions':['A','B','R'],
                 'material':'lot-fixture','ph_range':[6.,7.],'feed_range':[0.,100000.],
                 'decay_times':[0.,1.,2.], 'decay_observations':[math.exp(-release*t) for t in [0.,1.,2.]],'revision_note':'initial'}
    identities={'cohorts':{k:[k+'-01'] for k in ['A','B','R','validation','score']},
                'physical_ids':{k+'-01':k+'-physical' for k in ['A','B','R','validation','score']},'revision_note':'initial'}
    solver={'cells':n,'states':2*n,'backend':'scipy','grid_delta_mg':1e-5,'step_delta_mg':1e-6,
            'error_budget_mg':1e-4,'revision_note':'initial'}
    events={'first_scored_outcome_at':100.,'parameter_fit_at':10.,'structure_selected_at':10.,
            'scoring_rule_selected_at':10.,'prediction_replaced_at':20.}
    objects=dict(source=source,analysis=analysis,model=model,calibration=calibration,identities=identities,solver=solver,events=events)
    objects['prediction']={'frozen_at':20.,'dependencies':{k:digest(objects[k]) for k in ['source','model','calibration','identities','solver']}}
    return objects


def corrupt(o,family,v):
    a=o['analysis']
    if family=='units': a['feed_mg_h'] *= [2.,1000.,.5,1000.,1/60][v]
    elif family=='clock':
        if v==0: a['origin']='start-002'
        elif v==1: a['phase_h']*=2
        elif v==2: a['times_h'][2]=a['times_h'][1]
        elif v==3: a['times_h'].pop(2)
        else: a['times_h']=[t/3600 for t in a['times_h']]
    elif family=='mass': a['ledger'][['export','withdrawal','initial','input','remaining'][v]]=0.
    elif family=='identity':
        ids=o['identities']
        if v<3: ids['cohorts']['score']=ids['cohorts'][['A','B','validation'][v]][:]
        else:
            alias='different-label'; ids['physical_ids'][alias]=ids['physical_ids'][['A-01','R-01'][v-3]]
            ids['cohorts']['score']=[alias]
    elif family=='calibration':
        c=o['calibration']
        if v==0: c['evidence_class']='scenario'
        elif v==1: c['conditions'].remove('R')
        elif v==2: c['material']='other-lot'
        elif v==3: a['ph']=8.
        else: c['feed_range']=[0.,.1]
    elif family=='resolution':
        s=o['solver']
        if v==0: s['cells']-=1; s['states']=2*s['cells']
        elif v==1: s['states']-=1
        elif v==2: s['grid_delta_mg']=.1
        elif v==3: s['step_delta_mg']=.1
        else: s['backend']='native_gigi'
    elif family=='freeze':
        if v==0: o['prediction']['frozen_at']=110.
        else: o['events'][['parameter_fit_at','structure_selected_at','scoring_rule_selected_at','prediction_replaced_at'][v-1]]=110.
    elif family!='currentness': raise ValueError(family)
    # Keep dependencies current except in the explicitly stale family.
    if family!='currentness':
        o['prediction']['dependencies']={k:digest(o[k]) for k in ['source','model','calibration','identities','solver']}


def rows_for(case_id,objects,older=None):
    rows=[]
    for kind,payload in objects.items():
        revision=2 if older and kind in older else 1
        if revision==2:
            rows.append(row(case_id,kind,1,older[kind]))
        rows.append(row(case_id,kind,revision,payload))
    return rows


def row(case,kind,revision,payload):
    return {'rid':digest([case,kind,revision]),'case_id':case,'kind':kind,'revision':revision,
            'payload':canonical(payload),'digest':digest(payload)}


def make():
    rng=random.Random(SEED); corpus=[]; oracle={}
    ids=[f'p-{rng.getrandbits(64):016x}' for _ in range(80)]; assert len(set(ids))==80
    for family in FAMILIES:
        for variant in range(5):
            original=base(variant)
            for valid in (True,False):
                case=ids.pop(); objects=copy.deepcopy(original); older={}
                if family=='currentness':
                    kind=['source','model','calibration','identities','solver'][variant]
                    older[kind]=copy.deepcopy(objects[kind])
                    if kind=='source':
                        objects[kind]['ledger']['input']+=.1; objects[kind]['ledger']['remaining']+=.1
                        objects['analysis']['ledger']=copy.deepcopy(objects[kind]['ledger'])
                    elif kind=='model': objects[kind]['capture_rate']*=1.2
                    elif kind=='calibration': objects[kind]['ph_range']=[5.9,7.1]
                    elif kind=='identities': objects[kind]['physical_ids']['score-01']='new-score-physical'
                    else: objects[kind]['revision_note']='new-solver-build'
                    if valid: objects['prediction']['dependencies'][kind]=digest(objects[kind])
                elif not valid: corrupt(objects,family,variant)
                corpus.append({'case_id':case,'records':rows_for(case,objects,older)})
                oracle[case]={'family':family,'variant':variant,'valid':valid,
                              'expected_reasons':[] if valid else [family.upper()]}
    rng.shuffle(corpus)
    return corpus,oracle


def write(directory):
    directory=Path(directory)
    if directory.exists(): raise FileExistsError('Never overwrite an existing corpus')
    directory.mkdir(parents=True)
    corpus,oracle=make()
    (directory/'packages.json').write_text(canonical(corpus)+'\n',encoding='utf-8',newline='\n')
    (directory/'oracle.json').write_text(canonical(oracle)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    import sys
    write(sys.argv[1])
