#!/usr/bin/env python3
"""Validate the authored curriculum and local learning collections without mutating data."""
import argparse
import collections
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOPICS = set('array two-pointers prefix-sum sliding-window binary-search linked-list stack heap tree graph backtracking dp greedy bit math trie design'.split())
VISUALS = set('array matrix linked-list tree graph stack dp backtracking'.split())
TYPES = set('int int64 float64 bool string []int [][]int []string [][]string []float64 *ListNode *TreeNode'.split())
parser = argparse.ArgumentParser()
parser.add_argument('--expected', type=int, default=1000)
parser.add_argument('--output', type=pathlib.Path)
args = parser.parse_args()
problems = []
errors = []
seen_ids, seen_numbers = set(), set()
original_file = ROOT / 'specs/original-course-hashes.json'
original = json.loads(original_file.read_text()) if original_file.exists() else {}
frozen=json.loads((ROOT/'scripts/thousand/original.json').read_text())
catalog=json.loads((ROOT/'scripts/thousand/titles.json').read_text())
index=json.loads((ROOT/'web/src/learning/extension-index.json').read_text())
if len(frozen)!=330 or len(catalog)!=670 or set(index)!=TOPICS:
    errors.append('Unexpected curriculum scope')
for name in frozen:
    path = ROOT/'content/problems'/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=frozen[name]:
        errors.append(f'Changed or missing original course: {name}')
for file in sorted((ROOT/'content/problems').glob('*.json')):
    p = json.loads(file.read_text())
    tag = f"{p.get('number')} {file.name}"
    def check(value, message):
        if not value:
            errors.append(f'{tag}: {message}')
    check(p.get('id') == file.stem and p.get('id') not in seen_ids, 'invalid/duplicate slug')
    check(isinstance(p.get('number'), int) and p['number'] > 0 and p['number'] not in seen_numbers, 'invalid/duplicate LeetCode number')
    seen_ids.add(p.get('id')); seen_numbers.add(p.get('number'))
    check(p.get('topic') in TOPICS, 'unknown topic')
    check(p.get('visualization') in VISUALS, 'unknown visualization')
    check(p.get('difficulty') in {'easy','medium','hard'}, 'unknown difficulty')
    for name in ['title','englishTitle','description','story','intuition','invariant','functionName','starterCode','referenceCode']:
        check(isinstance(p.get(name), str) and len(p[name].strip()) > 0, f'missing {name}')
    for name in ['constraints','walkthrough','hints','pitfalls','tests']:
        check(isinstance(p.get(name), list) and len(p[name]) > 0, f'missing {name}')
    check(len(p.get('walkthrough',[])) >= 3, 'fewer than 3 explanatory steps')
    for step in p.get('walkthrough',[]):
        check(bool(step.get('title')) and bool(step.get('text')), 'empty walkthrough step')
    check(all(p.get('complexity',{}).get(k) for k in ['time','space','explanation']), 'incomplete complexity')
    quiz=p.get('quiz',{}); options=quiz.get('options',[])
    check(bool(quiz.get('question')) and bool(quiz.get('explanation')) and len(options)>=3 and len(set(options))==len(options), 'invalid comprehension quiz')
    check(isinstance(quiz.get('answer'),int) and 0<=quiz['answer']<len(options), 'quiz answer out of bounds')
    parameters=p.get('parameters',[]); names={v.get('name') for v in parameters}
    check(len(names)==len(parameters) and all(v.get('goType') in TYPES for v in parameters), 'invalid parameters')
    check(p.get('returnType') in TYPES or p.get('inPlace') in names, 'invalid return type')
    check(p.get('judgeMode') in {'exact','float','unordered','unorderedNested'}, 'invalid judge mode')
    tests=p.get('tests',[])
    minimum=4 if file.name in original else 5
    check(len(tests)>=minimum, f'fewer than {minimum} tests')
    if file.name not in frozen:
        entry=catalog.get(str(p['number']),[])
        check(entry[:2]==[p['id'],p['englishTitle']], 'wrong slug or title')
        check(len({json.dumps(c['input'], sort_keys=True) for c in tests})==len(tests), 'duplicate inputs')
        check(p['number'] in index[p['topic']], 'missing from extension index')
    for case in tests:
        check(set(case.get('input',{}))==names and 'expected' in case and bool(case.get('name')), 'incomplete test')
    check(set(p.get('defaultInput',{}))==names, 'default parameter mismatch')
    check(any(t['input']==p.get('defaultInput') for t in tests), 'default input has no expected test')
    trace_lines=[line for line in p.get('referenceCode','').splitlines() if line.strip().startswith('trace(')]
    check(len(trace_lines)>=2, 'missing teaching instrumentation')
    if file.name in original:
        check(hashlib.sha256(file.read_bytes()).hexdigest()==original[file.name], 'original course changed')
    problems.append(p)
if sum(map(len,index.values()))!=670:
    errors.append('Unexpected extension index size')
if len(problems)!=args.expected:
    errors.append(f'course count {len(problems)} != {args.expected}')
collection_source=(ROOT/'web/src/collections.ts').read_text()
for symbol,count in [('starterNumbers',30),('interviewNumbers',120)]:
    match=re.search(r'const '+symbol+r'\s*=\s*\[([^]]+)\]', collection_source)
    ids=list(map(int,re.findall(r'\d+',match.group(1)))) if match else []
    if len(ids)!=count or len(ids)!=len(set(ids)):
        errors.append(f'{symbol}: invalid size/duplicates')
    missing=set(ids)-seen_numbers
    if missing: errors.append(f'{symbol}: missing {sorted(missing)}')
report={'courses':len(problems),'testCases':sum(len(p['tests']) for p in problems),'topics':dict(sorted(collections.Counter(p['topic'] for p in problems).items())),'originalCoursesUnchanged':len(frozen),'errors':errors}
if args.output: args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
