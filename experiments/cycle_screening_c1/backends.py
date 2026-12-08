"""Live transport and an independent SciPy evaluator of the paired request subset."""
import copy, hashlib, json, os, secrets, socket, subprocess, time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import numpy as np
from scipy.linalg import expm
from experiments.cycle_screening import core

class Refusal(ValueError): pass

class Engine:
    def __init__(self,binary,out):
        self.binary=Path(binary).resolve(); self.out=Path(out).resolve()
        self.out.mkdir(parents=True,exist_ok=True)
        self.key=secrets.token_hex(24); self.process=None; self.log=None
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0)); self.port=sock.getsockname()[1]
        self.url=f"http://127.0.0.1:{self.port}"
        self.receipts=(self.out/"http_receipts.jsonl").open("w",encoding="utf-8")
        self.calls=0; self.binary_sha256=hashlib.sha256(self.binary.read_bytes()).hexdigest()
    def __enter__(self):
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIGI_","TIGRIS_","AWS_"))}
        env.update(PORT=str(self.port),GIGI_API_KEY=self.key,GIGI_DATA_DIR=str(self.out/".runtime"))
        self.log=(self.out/"server.log").open("w",encoding="utf-8")
        self.process=subprocess.Popen([str(self.binary)],cwd=self.out,env=env,stdout=self.log,stderr=subprocess.STDOUT,
                                     creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
        try:
            deadline=time.monotonic()+90
            while time.monotonic()<deadline:
                assert self.process.poll() is None,"owned engine exited; see server.log"
                try:
                    with urlopen(self.url+"/v1/health",timeout=1) as r:
                        if r.status==200: return self
                except (URLError,TimeoutError): pass
                time.sleep(.1)
            raise TimeoutError("owned engine readiness")
        except BaseException:
            self.__exit__(None,None,None); raise
    def __exit__(self,*args):
        if self.process and self.process.poll() is None: self.process.kill(); self.process.wait(timeout=15)
        if self.log: self.log.close()
        self.receipts.close()
    def call(self,path,body=None):
        req=Request(self.url+path,data=None if body is None else json.dumps(body,allow_nan=False).encode(),
                    headers={"Content-Type":"application/json","X-API-Key":self.key})
        try:
            with urlopen(req,timeout=120) as r: status,data=r.status,json.load(r)
        except HTTPError as r: status,data=r.code,json.load(r)
        self.calls+=1
        self.receipts.write(json.dumps(dict(sequence=self.calls,path=path,request=body,status=status,response=data),allow_nan=False)+"\n")
        self.receipts.flush()
        if status==422:
            message=data.get("error","")
            if "conserve" in message: message="ledger: "+message
            raise Refusal(message)
        assert status==200 and isinstance(data,dict),(status,data)
        assert data!={"status":"ok"},"dispatcher executed nothing"
        return data
    def forced(self,body): return self.call("/v1/physics/forced-response",body)
    def trace(self,body): return self.call("/v1/physics/response-trace",body)

def request(phases, initial=None, observations=None):
    n=len(phases[0].b)
    if initial is None: initial=np.zeros(n)
    rows=[]; ends=[0.]
    for j,p in enumerate(phases):
        total=float(sum(p.b))
        allocation=p.b/total if total>0 else np.eye(n)[0]
        rows.append(dict(name=f"phase_{j}",duration=float(p.dwell),a=p.A.tolist(),
                         b=allocation.reshape(n,1).tolist(),c=[p.e.tolist()],d=[[0.]],
                         source=[0.]*n,offset=[0.],inputs=[total],export_rates=p.e.tolist()))
        ends.append(ends[-1]+float(p.dwell))
    return dict(model_id="C1-frozen-C0",model_revision="C0-386084c",clock_origin="declared-start",
                initial_state_source="planted-inventory",input_source="planted-schedule",time_unit="h",
                states=[dict(name=f"P_{i}",mass_unit="mg_P") for i in range(n)],
                inputs=[dict(name="feed",mass_unit="mg_P",time_unit="h")],
                outputs=[dict(name="outlet",mass_unit="mg_P",denominator="h")],
                initial_state=np.asarray(initial).tolist(),phases=rows,
                observation_times=ends if observations is None else list(observations))

class GigiMaps:
    def __init__(self,engine):
        self.engine=engine; self.cache={}; self.cache_hits=0
    def phase_map(self,p):
        key=json.dumps([p.A.tolist(),p.b.tolist(),p.e.tolist(),float(p.dwell)])
        if key in self.cache: self.cache_hits+=1; return self.cache[key]
        n=len(p.b)
        def propagate(initial,feed):
            x=initial.copy(); exported=0.; remaining=float(p.dwell)
            assert remaining>0
            while remaining>0:
                duration=min(remaining,100.)
                q=core.Phase(p.A,feed,p.e,duration)
                r=self.engine.forced(request([q],x))
                x=np.asarray(r["samples"][-1]["state"])
                exported+=r["ledger"]["exported_mg_p"]
                remaining-=duration
            return x,exported
        c,d=propagate(np.zeros(n),p.b)
        columns=[propagate(np.eye(n)[j],np.zeros(n)) for j in range(n)]
        M=np.column_stack([x for x,h in columns]); h=np.array([h for x,h in columns])
        self.cache[key]=(M,c,h,d)
        return M,c,h,d

def scipy_request(req):
    """Independent strict validator/evaluator for the declared paired subset.
    All state units and model/input clocks supported. One output, no hidden defaults.
    It is not a replacement implementation of GIGI's full REST schema.
    """
    mass={"mg_P":1.,"ug_P":.001,"g_P":1000.}
    seconds={"h":3600.,"min":60.,"s":1.}
    try:
        scales=np.array([mass[s["mass_unit"]] for s in req["states"]])
        clock=seconds[req["time_unit"]]
        inp=np.array([mass[s["mass_unit"]]/seconds[s["time_unit"]] for s in req["inputs"]])
        x=np.asarray(req["initial_state"],dtype=float)*scales
        times=np.asarray(req["observation_times"],dtype=float)
        if len(times)<2 or not np.all(np.isfinite(times)) or times[0]!=0 or np.any(np.diff(times)<=0):
            raise Refusal("observation clock must strictly increase from zero")
        if not np.all(np.isfinite(x)) or np.any(x<0): raise Refusal("nonnegative initial inventory required")
        models=[]; end=0.; n=len(x)
        for p in req["phases"]:
            A=np.asarray(p["a"],dtype=float); B=np.asarray(p["b"],dtype=float)
            source=np.asarray(p["source"]); u=np.asarray(p["inputs"])
            e=np.asarray(p["export_rates"],dtype=float)/clock
            if A.shape!=(n,n) or B.shape!=(n,len(inp)): raise Refusal("matrix dimensions")
            if any(not np.all(np.isfinite(v)) for v in (A,B,source,u,e)): raise Refusal("finite coefficients")
            if np.any((A-np.diag(np.diag(A)))<0) or np.any(np.diag(A)>0):
                raise Refusal("positive compartment generator required")
            if any(np.any(v<0) for v in (B,source,u,e)): raise Refusal("nonnegative forcing/export")
            if p["duration"]<=0: raise Refusal("positive duration")
            A=A*scales[:,None]/scales[None,:]/clock
            if np.any(abs(A.sum(0)+e)>1e-12*(abs(A).sum(0)+abs(e))): raise Refusal("ledger conservation")
            allocated=(B*scales[:,None]).sum(0)/clock
            if np.any(abs(allocated-inp)>1e-12*np.maximum(abs(allocated),inp)): raise Refusal("unit/input allocation")
            f=(B@u+source)*scales/clock
            G=np.zeros((n+2,n+2)); G[:n,:n]=A; G[:n,n]=f; G[n+1,:n]=e
            end+=p["duration"]
            models.append((p,G,float(inp@u+(source*scales).sum()/clock),end))
        if times[-1]!=end: raise Refusal("clock must cover full horizon")
    except (KeyError,TypeError,IndexError) as exc:
        raise Refusal("unsupported/incomplete paired request") from exc
    initial=float(sum(x)); exported=0.; incoming=0.; t=0.; samples=[]; phases=[]; cursor=0
    def sample(p):
        output=(np.asarray(p["c"])@(x/scales)+np.asarray(p["d"])@p["inputs"]+p["offset"]).tolist()
        return dict(time=float(t),state=(x/scales).tolist(),output=output,
                    ledger=dict(initial_mg_p=initial,input_mg_p=incoming,exported_mg_p=exported,
                                remaining_mg_p=float(sum(x)),balance_residual_mg_p=float(initial+incoming-exported-sum(x))))
    samples.append(sample(models[0][0])); cursor=1
    for k,(p,G,rate,end) in enumerate(models):
        start=t; before=float(sum(x)); ein=exported; iin=incoming
        while t<end:
            target=min(float(times[cursor]),end)
            dt=(target-t)*clock
            z=expm(G*dt)@np.r_[x,1.,0.]
            x=z[:n]; exported+=float(z[-1]); incoming+=rate*dt; t=target
            if times[cursor]==t:
                read=models[k+1][0] if t==end and k+1<len(models) else p
                samples.append(sample(read)); cursor+=1
        phases.append(dict(phase=p["name"],start=start,end=t,initial_mg_p=before,
                           input_mg_p=incoming-iin,exported_mg_p=exported-ein,remaining_mg_p=float(sum(x))))
    return dict(samples=samples,phases=phases,ledger=sample(models[-1][0])["ledger"])

def direct_cycles(engine,phases,count=48):
    """Full native phase sequences in 32-cycle batches, never reset carried P."""
    x=np.zeros(len(phases[0].b)); yields=[]; chunks=[]
    for start in range(0,count,32):
        cycles=min(32,count-start)
        r=engine.forced(request(phases*cycles,x))
        yields.extend(p["exported_mg_p"] for p in r["phases"][len(phases)-1::len(phases)])
        x=np.asarray(r["samples"][-1]["state"])
        chunks.append(dict(first_cycle=start+1,cycles=cycles,ending_state=x.tolist()))
    return np.asarray(yields),chunks
