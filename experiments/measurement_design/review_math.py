"""Algebra checks for the review; does not change the frozen planner objective."""
import argparse,json
from pathlib import Path
import numpy as np
def ambiguity(pi):
    return sum(np.sqrt(pi[i]*pi[j]) for i in range(len(pi)) for j in range(i+1,len(pi)))
def calculation(pi,q):
    joint=pi[:,None]*q; mass=joint.sum(axis=0)
    expected=sum(mass[k]*ambiguity(joint[:,k]/mass[k]) for k in range(len(mass)) if mass[k]>0)
    h2=1-np.sqrt(q)@np.sqrt(q).T
    identity=sum(np.sqrt(pi[i]*pi[j])*h2[i,j] for i in range(len(pi)) for j in range(i+1,len(pi)))
    native_score=1-np.sum((pi@np.sqrt(q))**2)
    pair_score=sum(2*pi[i]*pi[j]*h2[i,j] for i in range(len(pi)) for j in range(i+1,len(pi)))
    return ambiguity(pi)-expected,identity,native_score,pair_score
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    rng=np.random.default_rng(20261206);errors=[]
    for n in [2,3,5,16]:
        for _ in range(25):
            pi=rng.dirichlet(np.ones(n));q=rng.dirichlet(np.ones(6),size=n)
            direct,identity,spread,pair=calculation(pi,q)
            assert abs(direct-identity)<1e-12
            assert abs(spread-pair)<1e-12
            assert direct>=-1e-12
            errors.append(max(abs(direct-identity),abs(spread-pair)))
    rare=np.array([.7,.2,.1]); q=np.eye(3)
    direct,identity,spread,pair=calculation(rare,q)
    assert abs(direct-spread)>.1,"The two objectives were falsely conflated"
    equal=calculation(np.array([.5,.5]),np.array([[.905,.095],[.095,.905]]))
    assert abs(equal[0]-equal[2])<1e-12
    out=dict(passed=True,scope="algebra/numerical review, not an implemented new selection policy",
        random_cases=100,max_identity_error=max(errors),seed=20261206,
        unequal_three_model_example=dict(prior=rare.tolist(),consumed_ambiguity=direct,current_spread=spread),
        equal_prior_xor=dict(consumed_ambiguity=equal[0],current_spread=equal[2]))
    args.output.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out))
if __name__=="__main__":main()
