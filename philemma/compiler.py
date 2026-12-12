"""Source validation, dependency linking, receipt generation, and replay."""
from __future__ import annotations
import hashlib
import json
import keyword
import re
from . import __version__
from .algebra import CompileError, equation, canonical
from .kernel import check_proof, check_witness
from .search import solve, counterexample

SCHEMA='philemma.package.v1'
VERIFIED={'verified','conditional'}
IDENT=re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,63}\Z')

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def require(condition,message):
    if not condition: raise CompileError(message)

def identifier(v):
    return isinstance(v,str) and IDENT.fullmatch(v) and not keyword.iskeyword(v)

def exact_keys(o, keys, label):
    require(isinstance(o,dict) and set(o)==set(keys),f'invalid fields: {label}')

def prepare(source):
    exact_keys(source, ('schema','module','variables','lemmas'),'source')
    require(source['schema']=='philemma.source.v1' and identifier(source['module']),'invalid source schema or module')
    variables=source['variables']
    require(isinstance(variables,list) and 1<=len(variables)<=6 and all(identifier(v) for v in variables) and len(set(variables))==len(variables),'invalid variables')
    require(isinstance(source['lemmas'],list) and 1<=len(source['lemmas'])<=128,'invalid lemma count')
    entries={}
    for item in source['lemmas']:
        exact_keys(item,('id','assumptions','claim','depends_on'),'lemma')
        name=item['id']
        require(identifier(name) and name not in entries,'invalid or duplicate lemma ID')
        deps=item['depends_on']
        require(isinstance(deps,list) and len(deps)<=32 and all(identifier(d) for d in deps) and len(set(deps))==len(deps),'invalid dependencies')
        assumptions=item['assumptions']
        require(isinstance(assumptions,list) and len(assumptions)<=32,'invalid assumptions')
        entries[name]=(item,[equation(e,variables) for e in assumptions],equation(item['claim'],variables))
    order=[]; visiting=set(); visited=set()
    def visit(name):
        require(name in entries,f'unknown dependency: {name}')
        require(name not in visiting,f'dependency cycle: {name}')
        if name in visited:return
        visiting.add(name)
        for dep in entries[name][0]['depends_on']:visit(dep)
        visiting.remove(name);visited.add(name);order.append(name)
    for name in entries: visit(name)
    return variables,entries,order

def context(name,entries,receipts):
    item,assumptions,target=entries[name]
    deps=item['depends_on']
    links=[{'id':d,'sha256':digest(receipts[d])} for d in deps]
    blockers=[]
    premises=list(assumptions)
    for d in deps:
        _,required,claim=entries[d]
        if receipts[d]['status'] not in VERIFIED or any(p not in assumptions for p in required):
            blockers.append(d)
        else: premises.append(claim)
    base={'id':name,'statement_sha256':digest(item),'assumptions':[canonical(p) for p in assumptions],
          'claim':canonical(target),'dependencies':links,'blocked_by':blockers}
    return base,assumptions,target,premises

def compile_source(source):
    variables,entries,order=prepare(source)
    receipts={}
    for name in order:
        base,assumptions,target,premises=context(name,entries,receipts)
        certificate=None; witness=None
        if base['blocked_by']:status='blocked'
        else:
            certificate=solve(target,premises)
            if certificate is not None:
                require(check_proof(target,premises,certificate),'candidate certificate rejected')
                status='conditional' if assumptions else 'verified'
            else:
                witness=counterexample(target,assumptions,variables)
                if witness is not None:
                    require(check_witness(target,assumptions,witness,variables),'candidate witness rejected')
                    status='refuted'
                else:status='unresolved'
        receipts[name]={**base,'status':status,'certificate':certificate,'witness':witness}
    body={'schema':SCHEMA,'compiler':__version__,'domain':'rational-polynomial-equalities','source':source,
          'source_sha256':digest(source),'receipts':list(receipts.values())}
    return {**body,'package_sha256':digest(body)}

def verify_package(package,expected_source=None):
    exact_keys(package,('schema','compiler','domain','source','source_sha256','receipts','package_sha256'),'package')
    require(package['schema']==SCHEMA and package['compiler']==__version__ and package['domain']=='rational-polynomial-equalities','unsupported package')
    require(package['package_sha256']==digest({k:v for k,v in package.items() if k!='package_sha256'}),'package digest mismatch')
    source=package['source']
    require(package['source_sha256']==digest(source),'source digest mismatch')
    if expected_source is not None:require(digest(expected_source)==digest(source),'expected source mismatch')
    variables,entries,order=prepare(source)
    records=package['receipts']
    require(isinstance(records,list) and len(records)==len(order),'receipt count mismatch')
    receipts={}
    for name,record in zip(order,records):
        base,assumptions,target,premises=context(name,entries,receipts)
        exact_keys(record,(*base,'status','certificate','witness'),'receipt')
        require(all(record[k]==v for k,v in base.items()),f'receipt context mismatch: {name}')
        status=record['status'];cert=record['certificate'];witness=record['witness']
        if base['blocked_by']:
            require(status=='blocked' and cert is None and witness is None,'blocked lemma cannot be promoted')
        elif status in VERIFIED:
            require(status==('conditional' if assumptions else 'verified') and witness is None and check_proof(target,premises,cert),'invalid proof certificate or status')
        elif status=='refuted':
            require(cert is None and check_witness(target,assumptions,witness,variables),'invalid counterexample')
        else:
            require(status=='unresolved' and cert is None and witness is None,'invalid unresolved receipt')
        receipts[name]=record
    return True

def affected(source,changed):
    _,entries,order=prepare(source)
    require(changed in entries,'unknown changed lemma')
    impacted={changed}
    for name in order:
        if any(d in impacted for d in entries[name][0]['depends_on']):impacted.add(name)
    return [n for n in order if n in impacted]
