"""GIGI native SUDOKU versus independent SQLite CASE, with identical application rules."""
import json, sqlite3
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import numpy as np
from experiments.cycle_screening_c1.backends import Engine
from experiments.cycle_screening_c1.backends import request
from experiments.cycle_screening.core import Phase
from . import core

class Http(Engine):
    def call(self,path,body=None):
        req=Request(self.url+path,data=None if body is None else json.dumps(body,allow_nan=False).encode(),
                    headers={"Content-Type":"application/json","X-API-Key":self.key})
        try:
            with urlopen(req,timeout=120) as r: status,data=r.status,json.load(r)
        except HTTPError as r: status,data=r.code,json.load(r)
        self.calls+=1
        self.receipts.write(json.dumps(dict(sequence=self.calls,path=path,request=body,status=status,response=data),allow_nan=False)+"\n")
        self.receipts.flush()
        assert status in (200,201),(path,status,data)
        assert data!={"status":"ok"},"No execution evidence"
        return data

class Base:
    def decide(self,name,constraints):
        revision=core.latest(self.revisions(name))
        r=self.evaluate(name,revision,constraints)
        r["revision"]=revision
        return r

class SQLite(Base):
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""
          CREATE TABLE raw(kind TEXT,id INTEGER,payload TEXT,PRIMARY KEY(kind,id));
          CREATE TABLE evidence(name TEXT,revision INTEGER,id TEXT,q REAL,support REAL,release REAL,
                                PRIMARY KEY(name,revision,id));
        """)
    def load(self,kind,rows):
        with self.db:
            self.db.executemany("INSERT INTO raw VALUES(?,?,?)",[(kind,r["id"],json.dumps(r)) for r in rows])
    def raw(self,kind):
        return [json.loads(r[0]) for r in self.db.execute("SELECT payload FROM raw WHERE kind=? ORDER BY id",(kind,))]
    def put(self,name,revision,rows):
        with self.db:
            self.db.executemany("INSERT INTO evidence VALUES(?,?,?,?,?,?)",
                [(name,revision,r["id"],r["q"],r["support"],r["release"]) for r in rows])
    def revisions(self,name):
        return [r[0] for r in self.db.execute("SELECT DISTINCT revision FROM evidence WHERE name=?",(name,))]
    def evaluate(self,name,revision,constraints):
        expressions=[]; params=[]
        for field,op,value in constraints:
            assert field in ("q","support","release") and op in ("ge","le")
            comparator=">=" if op=="ge" else "<="
            expressions.append(f"CASE WHEN {field} IS NULL THEN 'unmeasured' WHEN {field} {comparator} ? THEN 'satisfied' ELSE 'failed' END")
            params.append(value)
        columns=", ".join(f"{s} AS f{i}" for i,s in enumerate(expressions))
        failures=" OR ".join(f"f{i}='failed'" for i in range(len(constraints)))
        missing=" OR ".join(f"f{i}='unmeasured'" for i in range(len(constraints)))
        sql=f"""WITH fields AS (SELECT id, {columns} FROM evidence WHERE name=? AND revision=?)
                SELECT *, CASE WHEN ({failures}) THEN 'failed' WHEN ({missing}) THEN 'unmeasured'
                ELSE 'satisfied' END FROM fields ORDER BY id"""
        rows=self.db.execute(sql,params+[name,revision]).fetchall()
        evidence={r[0]:dict(status=r[-1],fields={c[0]:r[i+1] for i,c in enumerate(constraints)}) for r in rows}
        states=[r["status"] for r in evidence.values()]
        verdict="sat" if "satisfied" in states else ("unknown" if not states or "unmeasured" in states else "unsat")
        return dict(verdict=verdict,evidence=evidence)
    def predict(self,model,times):
        return core.reference(model,times)
    def close(self): self.db.close()

class Gigi(Base):
    def __init__(self,engine):
        self.engine=engine
        self.create("c2_versions",{"id":"text","name":"text","revision":"integer"})
    def create(self,name,fields):
        self.engine.call("/v1/bundles",{"name":name,"schema":{"fields":fields,"keys":["id"]}})
    def load(self,kind,rows):
        name="c2_raw_"+kind
        self.create(name,{"id":"integer","payload":"text"})
        r=self.engine.call(f"/v1/bundles/{name}/insert",{"records":[{"id":r["id"],"payload":json.dumps(r)} for r in rows]})
        assert r.get("count",r.get("inserted"))==len(rows),r
    def raw(self,kind):
        r=self.engine.call(f"/v1/bundles/c2_raw_{kind}/query",{"limit":1000})
        assert not r.get("meta",{}).get("truncated")
        return sorted([json.loads(x["payload"]) for x in r["data"]],key=lambda r:r["id"])
    def put(self,name,revision,rows):
        bundle=f"c2_{name}_r{revision}"
        self.create(bundle,{"id":"text","q":"float","support":"float","release":"float"})
        r=self.engine.call(f"/v1/bundles/{bundle}/insert",{"records":rows})
        assert r.get("count",r.get("inserted"))==len(rows),r
        self.engine.call("/v1/bundles/c2_versions/insert",{"records":[dict(id=bundle,name=name,revision=revision)]})
    def revisions(self,name):
        r=self.engine.call("/v1/bundles/c2_versions/query",{"conditions":[{"field":"name","op":"eq","value":name}],"limit":1000})
        assert not r.get("meta",{}).get("truncated")
        return [x["revision"] for x in r["data"]]
    def evaluate(self,name,revision,constraints):
        req={"constraints":[dict(type="field",field=f,op=op,value=v,hard=True) for f,op,v in constraints],
             "expansion":{"allowed":True,"max_constraint_relaxations":1}}
        r=self.engine.call(f"/v1/bundles/c2_{name}_r{revision}/brain/sudoku",req)
        assert r["coverage"]==1.
        evidence={x["record"]["id"]:dict(status=x["status"],fields={f["field"]:f["status"] for f in x["fields"]}) for x in r["evidence"]}
        self.last_native=r
        return dict(verdict=r["verdict"],evidence=evidence)
    def predict(self,model,times):
        a,k=model["amplitude"],model["rate"]
        p=Phase(np.array([[-k,0.],[k,0.]]),np.zeros(2),np.zeros(2),float(max(times)))
        body=request([p],[abs(a),0.],[0.]+list(times))
        r=self.engine.forced(body)
        assert [s["time"] for s in r["samples"]]==[0.]+list(times)
        return np.sign(a)*np.array([s["state"][1] for s in r["samples"][1:]])
    def close(self): pass
