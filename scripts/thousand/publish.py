"""Use only verified programs and their public example to prepare the lesson library."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil

from build import BASE, CACHE, CATALOG, FOCUS, ORIGINAL, ROOT, js, short


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode()
    if not path.exists() or raw != path.read_bytes():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return sha256(raw).hexdigest()


def explain(p, trace):
    # Pick a changing quantity, preferring the algorithm's state over the loop index.
    frames = trace['frames']
    assert not trace.get('truncated') and len(frames) >= 3
    samples = [f['state'].get('variables', {}) for f in frames]
    candidates = []
    for i in range(1, len(frames)-1):
        for key, value in samples[i].items():
            if type(value) is not int or abs(value) > 10**12:
                continue
            last = samples[i-1].get(key)
            changed = type(last) is int and last != value
            rank = (changed, key not in ('i','j','idx','x','v','n','k'), key in
                    ('res','ans','best','sum','cnt','cost','total','count'), -abs(i-len(frames)//2))
            candidates.append((rank,i,key,value))
    rule = p['invariant']
    if candidates:
        _, i, key, answer = max(candidates)
        earlier = samples[i-1].get(key)
        options = [str(answer)]
        if type(earlier) is int and earlier != answer and abs(earlier) < 10**12:
            options.append(str(earlier))
        for n in [answer+1, answer-1 if answer else 2]:
            if str(n) not in options and len(options) < 3:
                options.append(str(n))
        prompt = f"用默认输入推演到动画第 {i+1} 步。此时 {key} 的值是多少？"
        change = (f"前一步 {key} = {earlier}，" if type(earlier) is int else '')
        context = '，'.join(k+' = '+short(js(v),24) for k,v in samples[i].items() if k!=key)
        why = rule + change + (f"这一步 {context}，" if context else '这一步') + f"{key} = {answer}。"
    else:
        i = len(frames)//2
        # Word exercises benefit from a counterexample instead of an index question.
        prompt, options, example = {
            748: ('车牌 1s3 PSt 要求的 s 至少有几个？',['2','1','3'],'两个 s 大小写不同，都要计入。'),
            1678: ('读取 G() 后还没处理 (al)，输出是什么？',['Go','G','Goal'],'空括号这一步只补一个 o。'),
            720: ('在默认词典中去掉 wor，剩下最长的可逐字构造的词是哪个？',['wo','worl','world'],'缺少 wor 后，更长的两个词都无法逐字构造。'),
            500: ('忽略大小写，哪个词可以用键盘同一行拼出？',['Dad','Hello','Peace'],'D 和 a 都在中间行。'),
            1436: ('默认行程里，为什么 Lima 不能是终点？',['它还有出发的行程','它有一条到达的行程','它不在第一段行程里'],'Lima 还通往 Sao Paulo。'),
        }[p['number']]
        why = rule + example
    shift = p['number'] % 3
    p['quiz'] = dict(question=prompt, options=options[shift:]+options[:shift],
                     answer=(-shift)%3, explanation=why)
    checkpoint = '，'.join(k+' = '+short(js(v),40) for k,v in samples[i-1].items())
    guide = f'第 {i} 步结束时，{checkpoint}。' if checkpoint else '从输入开始，先看第一轮要处理什么。'
    prompt_step = f'先推算 {key}，再单步播放核对。' if candidates else '试着预测下一步。'
    p['walkthrough'][1] = dict(title=f'停在第 {i} 步',text=rule+guide+prompt_step)
    p['walkthrough'].insert(2,dict(title='核对返回值',
        text=f"沿着同一规则推到第 {len(frames)} 步，函数返回 {js(trace['result'])}。"))
    return bool(candidates)


def publish(drafts, report, traces, source):
    rows = {r['id']+'.json':r for r in read(report)['results']}
    assert len(rows) == len(CATALOG) == 670 and len(ORIGINAL) == 330
    ids = set()
    items = {}
    evidence = []
    topics = defaultdict(list)
    for name, digest in ORIGINAL.items():
        path = BASE/name
        assert sha256(path.read_bytes()).hexdigest()==digest, name
        ids.add(read(path)['number'])
    assert len(ids) == 330
    snapshots = 0
    for name, row in sorted(rows.items()):
        checked = drafts/name
        assert row['status']=='passed' and name not in ORIGINAL, name
        digest = sha256(checked.read_bytes()).hexdigest()
        assert digest == row['file'], name
        verified = read(checked)
        p = read(source/name)
        differences = {k for k in set(verified)|set(p) if p.get(k)!=verified.get(k)}
        assert differences <= {'title','description','quiz'}, (name,differences)
        number=p['number']
        assert number not in ids and p['id']+'.json' == name
        ids.add(number)
        assert CATALOG[str(number)][:2]==[p['id'],p['englishTitle']]
        trace = read(traces/name)
        assert row['tests']==len(p['tests']) and len(trace['frames'])==row['frames']
        snapshots += explain(p,trace)
        topics[p['topic']].append(number)
        evidence.append(dict(row, adjusted=sorted(differences|{'walkthrough','quiz'})))
        items[name]=p
    assert set(topics)==set(FOCUS) and len(ids)==1000
    assert {p.name for p in BASE.glob('*.json')}<=set(ORIGINAL)|set(items)
    studio = ROOT/'.cache/studio-verification/traces'
    studio.mkdir(parents=True,exist_ok=True)
    for rec in evidence:
        name = rec['id']+'.json'
        rec['publishedHash'] = write(BASE/name,items[name])
        shutil.copyfile(traces/name,studio/name)
    write(ROOT/'web/src/learning/extension-index.json',{k:sorted(ns) for k,ns in sorted(topics.items())})
    counts = dict(checked=len(rows),testCases=sum(r['tests'] for r in evidence),failed=0,
                  frames=sum(r['frames'] for r in evidence),stateQuestions=snapshots)
    write(ROOT/'reports/thousand-additions.json',dict(counts,results=evidence))
    print(counts)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--drafts',type=Path,default=CACHE/'new')
    parser.add_argument('--traces',type=Path,default=CACHE/'traces')
    parser.add_argument('--report',type=Path,default=CACHE/'verified.json')
    parser.add_argument('--source',type=Path,help='Optional updated lesson prose, executable fields must match drafts')
    args=parser.parse_args()
    publish(args.drafts,args.report,args.traces,args.source or args.drafts)
