"""Two real storage adapters. Scientific acceptance always lives in common.py."""
from contextlib import contextmanager
import json
import sqlite3
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from .common import canonical,digest

FIELDS=('rid','case_id','kind','revision','payload','digest')


class SQLiteStore:
    def __init__(self,path):
        self.connection=sqlite3.connect(path)
        self.connection.execute('PRAGMA foreign_keys=ON')
        self.connection.execute('PRAGMA journal_mode=WAL')
        self.connection.executescript('''
            CREATE TABLE IF NOT EXISTS cases(case_id TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS records(
              rid TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(case_id),kind TEXT NOT NULL,
              revision INTEGER NOT NULL CHECK(revision>0),payload TEXT NOT NULL CHECK(json_valid(payload)),
              digest TEXT NOT NULL CHECK(length(digest)=64),UNIQUE(case_id,kind,revision));
            CREATE TABLE IF NOT EXISTS decisions(case_id TEXT PRIMARY KEY REFERENCES cases(case_id),payload TEXT NOT NULL CHECK(json_valid(payload)));
        ''')
    def put(self,case,rows,atomic=True):
        with self.connection:
            self.connection.execute('INSERT INTO cases VALUES(?)',(case,))
        if atomic:
            with self.connection:
                for row in rows: self._insert(row)
        else:
            for row in rows:
                with self.connection: self._insert(row)
        if sorted(self.read(case),key=lambda r:r['rid']) != sorted(rows,key=lambda r:r['rid']): raise RuntimeError('SQLite readback mismatch')
    def _insert(self,row):
        self.connection.execute('INSERT INTO records VALUES(?,?,?,?,?,?)',tuple(row[k] for k in FIELDS))
    def read(self,case):
        return [dict(zip(FIELDS,r)) for r in self.connection.execute('SELECT rid,case_id,kind,revision,payload,digest FROM records WHERE case_id=?',(case,))]
    def save_decision(self,case,decision):
        with self.connection:
            self.connection.execute('INSERT INTO decisions VALUES(?,?)',(case,canonical(decision)))
    def decisions(self):
        return {k:json.loads(v) for k,v in self.connection.execute('SELECT case_id,payload FROM decisions')}
    def rollback_probe(self,case,row,atomic):
        with self.connection: self.connection.execute('INSERT INTO cases VALUES(?)',(case,))
        try:
            if atomic:
                with self.connection:
                    self._insert(row)
                    if self.connection.execute('UPDATE records SET revision=revision+1 WHERE rid=?',('missing',)).rowcount!=1:
                        raise LookupError('record not found')
            else:
                with self.connection: self._insert(row)
                if self.connection.execute('UPDATE records SET revision=revision+1 WHERE rid=?',('missing',)).rowcount!=1:
                    raise LookupError('record not found')
        except LookupError: pass
        else: raise AssertionError('planted missing update did not fail')
        return len(self.read(case))
    def close(self): self.connection.close()


class GigiStore:
    def __init__(self,url,key,bundle,receipts,create=True):
        self.url=url; self.key=key; self.bundle=bundle; self.receipts=receipts
        if create:
            self.call('/v1/bundles',{'name':bundle,'schema':{'fields':{k:('integer' if k=='revision' else 'text') for k in FIELDS},'keys':['rid']}})
            self.call('/v1/bundles',{'name':bundle+'_decisions','schema':{'fields':{'case_id':'text','payload':'text'},'keys':['case_id']}})
    def call(self,path,body=None,allowed=(200,201)):
        req=Request(self.url+path,data=canonical(body).encode() if body is not None else None,
                    headers={'Content-Type':'application/json','X-API-Key':self.key})
        try:
            with urlopen(req,timeout=60) as response: status,data=response.status,json.load(response)
        except HTTPError as error: status,data=error.code,json.load(error)
        self.receipts.write(canonical({'path':path,'request':body,'status':status,'response':data})+'\n')
        self.receipts.flush()
        if status not in allowed: raise RuntimeError(f'{status} {path}: {data}')
        return data
    def put(self,case,rows,atomic=True):
        if atomic:
            result=self.call(f'/v1/bundles/{self.bundle}/transaction',{'ops':[{'op':'insert','record':r} for r in rows]})
            if result.get('status')!='committed' or result.get('ops')!=len(rows): raise RuntimeError('transaction did not execute')
        else:
            for row in rows: self.call(f'/v1/bundles/{self.bundle}/insert',{'records':[row]})
        if sorted(self.read(case),key=lambda r:r['rid']) != sorted(rows,key=lambda r:r['rid']): raise RuntimeError('GIGI readback mismatch')
    def read(self,case):
        data=self.call(f'/v1/bundles/{self.bundle}/query',{'conditions':[{'field':'case_id','op':'eq','value':case}],'limit':100})
        if not isinstance(data.get('data'),list) or len(data['data'])>=100: raise RuntimeError('missing/truncated rows')
        return data['data']
    def save_decision(self,case,decision):
        self.call(f'/v1/bundles/{self.bundle}_decisions/insert',{'records':[{'case_id':case,'payload':canonical(decision)}]})
        data=self.call(f'/v1/bundles/{self.bundle}_decisions/query',{'conditions':[{'field':'case_id','op':'eq','value':case}],'limit':2})
        if data.get('data')!=[{'case_id':case,'payload':canonical(decision)}]: raise RuntimeError('decision readback failed')
    def decisions(self):
        data=self.call(f'/v1/bundles/{self.bundle}_decisions/query',{'limit':1000})
        if len(data.get('data',[]))>=1000: raise RuntimeError('decision query may be truncated')
        return {r['case_id']:json.loads(r['payload']) for r in data['data']}
    def rollback_probe(self,case,row,atomic):
        first={'op':'insert','record':row}
        failure={'op':'increment','key':{'rid':'missing'},'field':'revision','amount':1.}
        if atomic:
            result=self.call(f'/v1/bundles/{self.bundle}/transaction',{'ops':[first,failure]},allowed=(409,))
        else:
            self.call(f'/v1/bundles/{self.bundle}/insert',{'records':[row]})
            result=self.call(f'/v1/bundles/{self.bundle}/transaction',{'ops':[failure]},allowed=(409,))
        if 'record not found' not in result.get('error',''): raise RuntimeError('wrong failed-write control')
        return len(self.read(case))
    def close(self): pass
