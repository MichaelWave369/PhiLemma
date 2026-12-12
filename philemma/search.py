"""Untrusted candidate generation. The checker must accept every result."""
from fractions import Fraction
from itertools import product, islice
from .algebra import add,scale,evaluate

def solve(target,premises):
    # Row reduction in monomial coefficient space; carry source coefficients.
    basis={}
    size=len(premises)
    for i,p in reversed(list(enumerate(premises))):
        row=dict(p); coeff={ (i,): Fraction(1) }
        while row:
            pivot=min(row)
            if pivot not in basis:
                factor=1/row[pivot]
                row=scale(row,factor)
                coeff={k:v*factor for k,v in coeff.items() if v*factor}
                basis[pivot]=(row,coeff); break
            b,c=basis[pivot]; factor=-row[pivot]
            row=add(row,scale(b,factor))
            for k,v in c.items(): coeff[k]=coeff.get(k,Fraction(0))+factor*v
            coeff={k:v for k,v in coeff.items() if v}
    row=dict(target); coeff=[Fraction(0)]*size
    while row:
        pivot=min(row)
        if pivot not in basis: return None
        b,c=basis[pivot]; factor=row[pivot]
        row=add(row,scale(b,-factor))
        for (i,),v in c.items(): coeff[i]+=factor*v
    return [str(c) for c in coeff]

def counterexample(target,assumptions,variables):
    values=(Fraction(0),Fraction(1),Fraction(-1),Fraction(2),Fraction(-2),Fraction(1,2),Fraction(-1,2))
    for point in islice(product(values,repeat=len(variables)),4096):
        if all(evaluate(p,point)==0 for p in assumptions) and evaluate(target,point)!=0:
            return dict(zip(variables,map(str,point)))
    return None
