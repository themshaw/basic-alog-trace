#!/usr/bin/env python3
"""Create deterministic small-input differential cases using independent brute-force oracles."""
import collections
import copy
import itertools
import json
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parents[1]
random.seed(20261202)
out = ROOT / '.cache/expansion/oracle-problems'
out.mkdir(parents=True, exist_ok=True)
by_number = {p['number']: p for file in (ROOT/'content/problems').glob('*.json') for p in [json.loads(file.read_text())]}
selected = [4, 5, 42, 53, 76, 152, 239, 930]
missing = set(selected)-by_number.keys()
if missing:
    raise SystemExit(f'Awaiting authored courses: {sorted(missing)}')
for number in selected:
    p = copy.deepcopy(by_number[number])
    for i in range(40):
        if number == 4:
            a=sorted(random.choices(range(-8,9),k=random.randrange(0,8)))
            b=sorted(random.choices(range(-8,9),k=random.randrange(1,8)))
            values=[a,b]; merged=sorted(a+b); n=len(merged)
            expected=(merged[(n-1)//2]+merged[n//2])/2
        elif number == 5:
            s=''.join(random.choices('abc',k=random.randrange(0,10)));values=[s]
            candidates=[s[l:r] for l in range(len(s)) for r in range(l+1,len(s)+1)]
            expected=max((v for v in candidates if v==v[::-1]),key=len,default='')
        elif number == 42:
            a=random.choices(range(8),k=random.randrange(0,10));values=[a]
            expected=sum(max(0,min(max(a[:i+1]),max(a[i:]))-v) for i,v in enumerate(a))
        elif number in (53,152):
            a=random.choices(range(-4,5),k=random.randrange(1,9));values=[a];answers=[]
            for l in range(len(a)):
                for r in range(l+1,len(a)+1):
                    if number==53:answers.append(sum(a[l:r]))
                    else:
                        product=1
                        for x in a[l:r]:product*=x
                        answers.append(product)
            expected=max(answers)
        elif number == 76:
            s=''.join(random.choices('ABCD',k=random.randrange(0,10)))
            t=''.join(random.choices('ABC',k=random.randrange(1,5)));values=[s,t]
            need=collections.Counter(t)
            covers=[s[l:r] for l in range(len(s)) for r in range(l+1,len(s)+1) if not need-collections.Counter(s[l:r])]
            expected=min(covers,key=len,default='')
        elif number == 239:
            a=random.choices(range(-8,9),k=random.randrange(1,12));k=random.randrange(1,len(a)+1);values=[a,k]
            expected=[max(a[l:l+k]) for l in range(len(a)-k+1)]
        else:
            a=random.choices([0,1],k=random.randrange(1,12));goal=random.randrange(0,len(a)+1);values=[a,goal]
            expected=sum(sum(a[l:r])==goal for l in range(len(a)) for r in range(l+1,len(a)+1))
        case={'name':f'独立穷举对照 {i+1}', 'input':dict(zip([v['name'] for v in p['parameters']],values)), 'expected':expected}
        p['tests'].append(case)
    (out/(p['id']+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
print(f'Prepared {len(selected)} courses, 320 independent oracle cases; curriculum files untouched.')
