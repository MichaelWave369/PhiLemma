"""Bounded exact Q-polynomial arithmetic. Expressions are data, never executed."""
from __future__ import annotations
import ast
from fractions import Fraction

MAX_TERMS = 2048
MAX_BITS = 4096
MAX_DEGREE = 32

class CompileError(ValueError):
    pass

def checked(p):
    p = {m: c for m, c in p.items() if c}
    if len(p) > MAX_TERMS or any(sum(m) > MAX_DEGREE or max(c.numerator.bit_length(), c.denominator.bit_length()) > MAX_BITS for m, c in p.items()):
        raise CompileError('polynomial resource limit exceeded')
    return p

def add(a, b):
    out = dict(a)
    for m,c in b.items():
        out[m] = out.get(m, Fraction(0)) + c
    return checked(out)

def scale(a, c):
    return checked({m: v*c for m,v in a.items()})

def mul(a,b):
    if len(a)*len(b) > 100_000:
        raise CompileError('product resource limit exceeded')
    out = {}
    for m,c in a.items():
        for n,d in b.items():
            k = tuple(x+y for x,y in zip(m,n))
            out[k] = out.get(k,Fraction(0)) + c*d
    return checked(out)

def constant(c, n):
    return checked({(0,)*n: Fraction(c)})

def expression(text, variables):
    if not isinstance(text,str) or len(text)>2048:
        raise CompileError('invalid expression length or type')
    try:
        tree=ast.parse(text, mode='eval')
    except (SyntaxError, RecursionError, ValueError) as exc:
        raise CompileError('invalid expression') from exc
    if sum(1 for _ in ast.walk(tree)) > 256:
        raise CompileError('expression node limit exceeded')
    n=len(variables)
    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return constant(node.value,n)
        if isinstance(node,ast.Name) and node.id in variables:
            return {tuple(int(i==variables.index(node.id)) for i in range(n)): Fraction(1)}
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.USub,ast.UAdd)):
            return scale(walk(node.operand),-1 if isinstance(node.op,ast.USub) else 1)
        if isinstance(node,ast.BinOp):
            a=walk(node.left)
            if isinstance(node.op,ast.Pow):
                if not isinstance(node.right,ast.Constant) or type(node.right.value) is not int or not 0<=node.right.value<=MAX_DEGREE:
                    raise CompileError('exponents must be bounded nonnegative integer literals')
                out=constant(1,n)
                for _ in range(node.right.value): out=mul(out,a)
                return out
            b=walk(node.right)
            if isinstance(node.op,ast.Add): return add(a,b)
            if isinstance(node.op,ast.Sub): return add(a,scale(b,-1))
            if isinstance(node.op,ast.Mult): return mul(a,b)
            if isinstance(node.op,ast.Div) and set(b)=={(0,)*n}:
                return scale(a,1/b[(0,)*n])
        raise CompileError('unsupported expression; use integer literals, declared variables, + - * /constant **integer')
    return walk(tree.body)

def equation(pair, variables):
    if not isinstance(pair,list) or len(pair)!=2:
        raise CompileError('equation must be [left, right]')
    return add(expression(pair[0],variables),scale(expression(pair[1],variables),-1))

def evaluate(p, values):
    result=Fraction(0)
    for m,c in p.items():
        for v,e in zip(values,m): c*=v**e
        result+=c
    return result

def canonical(p):
    return [[list(m),str(c)] for m,c in sorted(p.items())]
