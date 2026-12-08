"""Common scientific checks and SciPy solver. No oracle labels are read here."""
import hashlib
import json
import math
import numpy as np
from scipy.linalg import expm

FAMILIES = ('units','clock','mass','currentness','identity','calibration','resolution','freeze')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def latest(rows):
    objects={}
    for row in sorted(rows,key=lambda r:(r['kind'],r['revision'])):
        if digest(json.loads(row['payload'])) != row['digest']:
            raise ValueError('stored payload hash differs')
        objects[row['kind']]=json.loads(row['payload'])
    return objects


def normalized_feed(source):
    factor={'mg_P/h':1.0,'ug_P/h':.001,'g_P/h':1000.,'mg_PO4/h':30.973761998/94.971361998}
    unit=source['unit']
    if unit in factor: return source['value']*factor[unit]
    if unit=='mg_P/L': return source['value']*source['flow_l_h']
    raise ValueError('unsupported input unit')


def check_units(o):
    return math.isclose(normalized_feed(o['source']),o['analysis']['feed_mg_h'],rel_tol=1e-11,abs_tol=1e-12)


def check_clock(o):
    a=o['analysis']; raw=o['source']; factor={'s':1/3600,'min':1/60,'h':1}[raw['time_unit']]
    times=[x*factor for x in raw['times']]
    return (a['origin']==raw['origin'] and len(a['times_h'])==len(times)
        and all(math.isclose(x,y,abs_tol=1e-12,rel_tol=1e-12) for x,y in zip(a['times_h'],times))
        and all(y>x for x,y in zip(a['times_h'],a['times_h'][1:]))
        and a['times_h'][0]==0 and a['times_h'][-1]==2*a['phase_h']
        and a['phase_h'] in a['times_h'])


def check_mass(o):
    a=o['analysis']['ledger']; evidence=o['source']['ledger']
    return (set(a)==set(evidence) and all(math.isclose(a[k],v,abs_tol=1e-10,rel_tol=1e-10) for k,v in evidence.items())
        and math.isclose(a['initial']+a['input'],a['remaining']+a['export']+a['withdrawal'],abs_tol=1e-10,rel_tol=1e-10))


def check_currentness(o):
    return o['prediction']['dependencies']=={k:digest(o[k]) for k in ('source','model','calibration','identities','solver')}


def check_identity(o):
    ids=o['identities']; seen=set()
    for cohort in ('A','B','R','validation','score'):
        group={ids['physical_ids'][name] for name in ids['cohorts'][cohort]}
        if len(group)!=len(ids['cohorts'][cohort]) or group & seen: return False
        seen |= group
    return True


def check_calibration(o):
    c=o['calibration']; a=o['analysis']; model=o['model']
    # Synthetic calibration records are labelled synthetic in the corpus.
    return (c['evidence_class']=='calibration' and set(c['conditions'])=={'A','B','R'}
        and c['material']==a['material'] and c['ph_range'][0]<=a['ph']<=c['ph_range'][1]
        and c['feed_range'][0]<=a['feed_mg_h']<=c['feed_range'][1]
        and all(math.isclose(c['decay_observations'][j],math.exp(-model['release_rate']*t),rel_tol=1e-10,abs_tol=1e-12)
                for j,t in enumerate(c['decay_times'])))


def check_resolution(o):
    s=o['solver']; h=o['source']['tracer']
    inferred=h['mean_h']**2/h['variance_h2']
    return (math.isclose(s['cells'],inferred,rel_tol=1e-10,abs_tol=1e-10) and s['states']==2*s['cells']
        and (s['backend']=='scipy' or s['states']<=32)
        and s['grid_delta_mg']<=s['error_budget_mg'] and s['step_delta_mg']<=s['error_budget_mg'])


def check_freeze(o):
    e=o['events']; p=o['prediction']
    # Logical event times are supplied benchmark evidence, not trusted clocks.
    return (p['frozen_at']<e['first_scored_outcome_at'] and e['parameter_fit_at']<=p['frozen_at']
        and e['structure_selected_at']<=p['frozen_at'] and e['scoring_rule_selected_at']<=p['frozen_at']
        and e['prediction_replaced_at']<=p['frozen_at'])


CHECKS={'units':check_units,'clock':check_clock,'mass':check_mass,'currentness':check_currentness,
        'identity':check_identity,'calibration':check_calibration,'resolution':check_resolution,'freeze':check_freeze}


def solve(o):
    """Same positive linear column surrogate in both arms; no model fitting.

    Every cell has mobile/retained P; well-mixed advective transfer, reversible
    retention, outlet export, and two constant input phases. Synthetic only.
    """
    n=o['solver']['cells']; m=2*n; a=o['analysis']; model=o['model']
    transfer=n/o['source']['tracer']['mean_h']
    adsorb=model['capture_rate']; release=model['release_rate']
    generator=np.zeros((m+2,m+2))
    for cell in range(n):
        mobile=2*cell; retained=mobile+1
        generator[mobile,mobile]=-transfer-adsorb
        generator[retained,mobile]=adsorb
        generator[mobile,retained]=release
        generator[retained,retained]=-release
        if cell+1<n: generator[mobile+2,mobile]=transfer
        else: generator[m+1,mobile]=transfer
    state=np.zeros(m+2); state[m]=1.
    samples=[]; previous=0.
    for time in a['times_h']:
        # Clock validator ensures the phase boundary is a requested point.
        generator[0,m]=a['feed_mg_h'] if previous<a['phase_h'] else 0.
        state=expm(generator*(time-previous))@state
        samples.append({'time_h':time,'outlet_mg_h':transfer*state[m-2],
                        'remaining_mg':float(state[:m].sum()),'export_mg':float(state[m+1])})
        previous=time
    balance=a['feed_mg_h']*a['phase_h']-samples[-1]['remaining_mg']-samples[-1]['export_mg']
    if not math.isfinite(balance) or abs(balance)>1e-8: raise ArithmeticError('solver mass balance')
    return {'samples':samples,'balance_mg':float(balance)}


def validate(rows):
    o=latest(rows)
    reasons=[]
    for name,check in CHECKS.items():
        if not check(o): reasons.append(name.upper())
    return reasons


def evaluate(rows):
    reasons=validate(rows)
    if reasons: return {'decision':'refuse','reasons':reasons,'scored_result':None}
    return {'decision':'accept','reasons':[],'scored_result':solve(latest(rows))}
