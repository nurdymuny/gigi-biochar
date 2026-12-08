"""Independent NumPy/SciPy finite Bayesian design and expected-outcome scoring."""
import itertools
import numpy as np
from scipy.special import entr

class Reference:
    def __init__(self,request):
        self.request=request
        self.models=sorted({p["model_id"] for p in request["particles"]})
        self.index=np.array([self.models.index(p["model_id"]) for p in request["particles"]])
        self.weights=np.array([p["weight"] for p in request["particles"]],dtype=float)
        self.weights/=self.weights.sum()
        self.experiments={e["id"]:e for e in request["experiments"]}
        self.spent=0; self.seen=set()
        for event in request["observations"]:
            e=self.experiments[event["experiment_id"]]
            k=e["outcomes"].index(event["outcome"])
            raw=self.weights*np.asarray(e["likelihoods"])[:,k]
            mass=raw.sum()
            if mass<request["min_predictive_probability"]: raise ValueError("unsupported observation")
            self.weights=raw/mass; self.spent+=e["cost"]; self.seen.add(e["id"])
        self.remaining=request["budget"]-self.spent
        self.eligible=sorted(e["id"] for e in request["experiments"]
                             if e["available"] and e["likelihoods"] is not None and e["id"] not in self.seen)
        self.cache={}
    def cost(self,plan): return sum(self.experiments[i]["cost"] for i in plan)
    def joint(self,plan):
        plan=tuple(plan)
        shapes=[len(self.experiments[i]["outcomes"]) for i in plan]
        events=list(itertools.product(*(range(n) for n in shapes)))
        joint=np.tile(self.weights[:,None],(1,len(events)))
        for j,name in enumerate(plan):
            table=np.asarray(self.experiments[name]["likelihoods"],dtype=float)
            joint*=table[:,[event[j] for event in events]]
        return joint
    def metrics(self,plan,target=None):
        joint=self.joint(plan)
        masses=joint.sum(axis=0); good=masses>0
        masses=masses[good]; joint=joint[:,good]
        model_joint=np.stack([joint[self.index==i].sum(axis=0) for i in range(len(self.models))])
        posterior=model_joint/masses
        prior=np.bincount(self.index,weights=self.weights,minlength=len(self.models))
        entropy=float(np.sum(entr(prior))/np.log(2))
        after=float(np.dot(masses,np.sum(entr(posterior),axis=0))/np.log(2))
        maxp=posterior.max(axis=0); confident=maxp>=self.request["resolution_probability"]
        result=dict(information_bits=max(0.,entropy-after),expected_entropy_bits=after,
            model_brier=float(np.dot(masses,1-np.sum(posterior**2,axis=0))),
            resolution_probability=float(masses[confident].sum()),
            wrong_confident_probability=float(np.dot(masses[confident],1-maxp[confident])),
            cost=self.cost(plan),selected=list(plan))
        if target is not None:
            target=np.asarray(target)
            mean=(target@joint)/masses
            result["release_72h_mse_mg2"]=float(np.sum(joint*(target[:,None]-mean[None,:])**2))
        return result
    def gain(self,plan):
        plan=tuple(sorted(plan))
        if plan not in self.cache: self.cache[plan]=self.metrics(plan)["information_bits"]
        return self.cache[plan]
    def feasible(self):
        plans=[()]
        for n in range(1,min(self.request["max_batch_size"],len(self.eligible))+1):
            plans.extend(p for p in itertools.combinations(self.eligible,n) if self.cost(p)<=self.remaining)
        return sorted(plans)
    def best(self,plans):
        winner=(); gain=0.; cost=0
        for plan in sorted(set(tuple(sorted(p)) for p in plans)):
            score=self.gain(plan); c=self.cost(plan)
            if score>gain+1e-12 or (abs(score-gain)<=1e-12 and c<cost):
                winner,gain,cost=plan,score,c
        return winner
    def recommend(self,plan):
        prior=np.bincount(self.index,weights=self.weights,minlength=len(self.models))
        if max(prior)>=self.request["resolution_probability"] or self.gain(plan)<=self.request["min_information_bits"]:
            return ()
        return tuple(plan)
    def exhaustive(self): return self.recommend(self.best(self.feasible()))
    def complete_greedy(self,seed=()):
        plan=tuple(seed)
        while len(plan)<self.request["max_batch_size"]:
            candidates=[]
            for name in self.eligible:
                if name in plan or self.cost(plan)+self.experiments[name]["cost"]>self.remaining: continue
                added=tuple(sorted(plan+(name,)))
                rate=(self.gain(added)-self.gain(plan))/self.experiments[name]["cost"]
                candidates.append((rate,name,added))
            if not candidates: break
            candidates.sort(key=lambda r:(-r[0],r[1]))
            if candidates[0][0]<=1e-12: break
            plan=candidates[0][2]
        return plan
    def greedy(self):
        return self.recommend(self.best([self.complete_greedy()]+[p for p in self.feasible() if len(p)==1]))
    def strong(self):
        seeds=[p for p in self.feasible() if len(p)<=2]
        return self.recommend(self.best([self.complete_greedy(p) for p in seeds]+seeds))
    def uniform(self,target=None):
        plans=self.feasible()
        maximal=[p for p in plans if not any(set(p)<set(q) for q in plans)]
        assert maximal
        values=[self.metrics(p,target) for p in maximal]
        result={k:float(np.mean([r[k] for r in values])) for k in values[0] if k!="selected"}
        result.update(method="uniform_over_maximal_feasible_batches",batches=len(maximal))
        return result

    def spread(self,plan):
        joint=self.joint(plan)
        prior=np.bincount(self.index,weights=self.weights,minlength=len(self.models))
        model_joint=np.stack([joint[self.index==i].sum(axis=0) for i in range(len(self.models))])
        good=prior>0
        coordinates=np.sqrt(model_joint[good]/prior[good,None])
        barycenter=prior[good]@coordinates
        return float(np.clip(1-barycenter@barycenter,0,1))
    def geometry(self):
        plan=()
        while len(plan)<self.request["max_batch_size"]:
            remaining=[i for i in self.eligible if i not in plan]
            blocks=sorted(p for n in (1,2) for p in itertools.combinations(remaining,n))
            best=plan; best_rate=1e-12; best_cost=0
            for block in blocks:
                added=tuple(sorted(plan+block)); c=self.cost(block)
                if len(added)>self.request["max_batch_size"] or self.cost(added)>self.remaining: continue
                rate=(self.spread(added)-self.spread(plan))/c
                if rate>best_rate+1e-12 or (rate>1e-12 and abs(rate-best_rate)<=1e-12 and c<best_cost):
                    best,best_rate,best_cost=added,rate,c
            if best==plan: break
            plan=best
        return self.recommend(plan)
