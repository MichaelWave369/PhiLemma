import argparse
import json
from pathlib import Path
import sys
from collections import Counter
from .algebra import CompileError
from .compiler import compile_source,verify_package,affected,VERIFIED

def load(path):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise CompileError(f'duplicate JSON field: {k}')
            result[k]=v
        return result
    p=Path(path)
    if p.stat().st_size>4_000_000:raise CompileError('input exceeds 4 MB')
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(CompileError('nonfinite JSON constant')))

def main():
    parser=argparse.ArgumentParser(prog='philemma')
    sub=parser.add_subparsers(dest='command',required=True)
    build=sub.add_parser('build');build.add_argument('source');build.add_argument('-o','--output',required=True)
    verify=sub.add_parser('verify');verify.add_argument('package');verify.add_argument('--source')
    impact=sub.add_parser('impact');impact.add_argument('source');impact.add_argument('lemma')
    a=parser.parse_args()
    try:
        if a.command=='impact':
            print(json.dumps(affected(load(a.source),a.lemma)));return 0
        if a.command=='build':
            if Path(a.source).resolve()==Path(a.output).resolve():raise CompileError('source and output must differ')
            package=compile_source(load(a.source))
            verify_package(package)
            with Path(a.output).open('x',encoding='utf-8') as f:
                json.dump(package,f,indent=2,sort_keys=True,ensure_ascii=True);f.write('\n')
        else:
            package=load(a.package);verify_package(package,load(a.source) if a.source else None)
        counts=Counter(r['status'] for r in package['receipts'])
        print(json.dumps({'package_sha256':package['package_sha256'],'counts':dict(counts),'replay':'valid'},sort_keys=True))
        return 0 if set(counts)<=VERIFIED else 2
    except (CompileError,ValueError,OSError,TypeError,KeyError,RecursionError,ArithmeticError) as e:
        print(f'PhiLemma error: {e}',file=sys.stderr);return 1

if __name__=='__main__':sys.exit(main())
