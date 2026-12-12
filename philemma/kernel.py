"""Small certificate checker; no proof search or external execution."""
from fractions import Fraction
from .algebra import add, scale, evaluate, CompileError, MAX_BITS

def rational(s):
    if not isinstance(s,str) or len(s)>2500:
        raise CompileError('invalid certificate rational')
    try: q=Fraction(s)
    except (ValueError,ZeroDivisionError) as exc: raise CompileError('invalid rational') from exc
    if str(q)!=s or max(q.numerator.bit_length(),q.denominator.bit_length())>MAX_BITS:
        raise CompileError('noncanonical or oversized rational')
    return q

def check_proof(target,premises,certificate):
    if not isinstance(certificate,list) or len(certificate)!=len(premises):
        return False
    result={}
    for p,c in zip(premises,certificate):
        result=add(result,scale(p,rational(c)))
    return result==target

def check_witness(target, assumptions, witness, variables):
    if not isinstance(witness,dict) or set(witness)!=set(variables): return False
    values=[rational(witness[v]) for v in variables]
    return all(evaluate(p,values)==0 for p in assumptions) and evaluate(target,values)!=0
