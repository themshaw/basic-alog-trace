"""Compile the authored exercises into the existing self-contained course format."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / '.cache/1000'
ORIGINAL = json.loads((HERE / 'original.json').read_text())
CATALOG = json.loads(((HERE / 'titles.json') if (HERE / 'titles.json').exists() else CACHE / 'catalog.json').read_text())
TYPES = dict(i='int', a='[]int', b='bool', s='string', g='[][]int', w='[]string', t='*TreeNode',
             l='*ListNode', f='float64')
TOPICS = dict(a='array', p='two-pointers', s='stack', w='sliding-window', b='binary-search',
              t='tree', g='graph', d='dp', h='heap', r='greedy', m='math', x='bit', f='prefix-sum',
              k='backtracking', l='linked-list')
LEVEL = dict(e='easy', m='medium', h='hard')
BASE = ROOT / 'content/problems'
MARK = re.compile(r'@([^@";\n{}]+)@')
VARS = dict(i='下标 i',j='下标 j',x='当前值',v='当前值',ans='答案',res='结果',best='当前最优',
            cnt='计数',count='计数',total='累计值',sum='和',mid='中点',left='左界',right='右界',
            l='左界',r='右界',n='规模',prev='前一项',cur='当前项',k='k',step='步数',steps='步数',
            cost='代价',mask='位掩码',size='大小',dist='距离',ok='条件成立',score='分数',idx='下标')
FOCUS = {
 'array':'哪些值必须记住，哪些可以用完就丢？',
 'two-pointers':'移动端点之前，先说出会跳过哪些候选。',
 'binary-search':'先标出答案可能落在哪段，再看下一次比较排除了哪一侧。',
 'sliding-window':'右侧加进来什么？左侧离开时，对应的贡献能消掉吗？',
 'prefix-sum':'先给边界编号，再看区间里的贡献如何相抵。',
 'stack':'写下还没解决的项，看看哪一个会最先得到处理。',
 'heap':'每次选择之前，最需要知道的候选是谁？',
 'linked-list':'请给每个节点标上编号，即使两个值相同，也要区分它们的位置。',
 'tree':'把一棵子树当作一个小问题，它需要从上面接收什么，向上返回什么？',
 'graph':'画出一次允许的移动，再判断哪几个位置可以互相到达。',
 'backtracking':'做完一次尝试后，要撤销什么才能尝试另一种选择？',
 'dp':'试着给每个状态补上一句完整的定义，再写出它的依赖。',
 'greedy':'尝试先做另一个选择，想想它能否换回当前选择而不吃亏。',
 'math':'先手算一个最小例子，给每一步的量标清单位。',
 'bit':'把数字写成二进制，从最低位开始对齐比较。',
 'trie':'沿字符依次向下走，何时能证明一个完整的词存在？',
 'design':'逐次记下操作前后的状态，找出每次需要一起更新的记录。'
}

def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ':'))

def short(v, n=64):
    return v if len(v)<=n else v[:n-1]+'…'

def show(v):
    return '，'.join(k+' = '+js(x) for k,x in v.items())

def phrase(s):
    s=s.strip()
    return s if s[-1] in '。？！?!' else s+'。'

def gofmt(code):
    proc=subprocess.run(['gofmt'],input='package main\n'+code+'\n',text=True,capture_output=True)
    if proc.returncode:
        raise ValueError(proc.stderr[:180]+' '+short(code,240))
    return proc.stdout.partition('package main\n')[2].strip()

def format_cost(text):
    return text if text.startswith('O(') else 'O('+text+')'

def name_case(data, i, result):
    if i==0: return '跟着动画推演'
    if i==1: return '换一组输入'
    if any(isinstance(x,(list,str)) and len(x)==0 for x in data.values()): label='空输入'
    elif any(isinstance(x,list) and len(x)==1 for x in data.values()): label='单项边界'
    elif any(isinstance(x,list) and len({js(v) for v in x})<len(x) for x in data.values()): label='重复元素'
    elif any(isinstance(x,int) and x<0 for x in data.values()): label='负值边界'
    elif result is False or result==-1: label='否定分支'
    elif result==0: label='零值结果'
    else: label='独立检验'
    return label+' · '+str(i+1)

def resolve(sig):
    args,ret=sig.split('>')
    params=[]
    for part in args.replace(',',' ').split():
        k,t=part.split(':')
        params.append((k,TYPES.get(t,t)))
    return params,TYPES.get(ret,ret)

def compile_go(params,ret,fn,body,helper,idea,rule,number):
    name,t=next(((k,v) for k,v in params if v in ('[]int','[]string','[][]int','[][]string','string','*ListNode','*TreeNode')),params[0])
    if number == 771: name='stones'  # membership is built from jewels, then tested on stones
    canvas={
        '[]int':'"array":'+name,'[]string':'"array":'+name,
        'string':'"array":strings.Split('+name+',"")',
        '[][]int':'"matrix":'+name, '[][]string':'"matrix":'+name,
        '*ListNode':'"array":encodeList('+name+')','*TreeNode':'"array":encodeTree('+name+')',
    }.get(t,'')
    visual='tree' if t=='*TreeNode' else 'matrix' if 'matrix' in canvas else 'array'
    init=canvas or '"variables":map[string]any{'+','.join(js(k)+':'+k for k,_ in params)+'}'
    # Never depend on names that a clean Go solution does not need.
    def expand_range(m):
        i,x,v=m.groups()
        if '_' in (i,x): return m[0]
        return 'for '+i+':=range '+v+' {'+x+':='+v+'['+i+'];'
    arrays=[re.escape(k) for k,v in params if v in ('[]int','[]string','[][]int','[][]string')]
    if arrays:
        body=re.sub(r'\bfor\s+(\w+)\s*,\s*(\w+)\s*:=\s*range\s+('+'|'.join(arrays)+r')\s*\{',expand_range,body)
    for k,v in params:
        if v!='string':continue
        def expand_text(m):
            i,c=m.groups()
            if '_' in (i,c) or len(re.findall(r'\b'+i+r'\b',MARK.sub('',body)))>1: return m[0]
            return 'for '+i+':=0;'+i+'<len('+k+');'+i+'++{'+c+':=rune('+k+'['+i+']);'
        body=re.sub(r'\bfor\s+(\w+)\s*,\s*(\w+)\s*:=\s*range\s+'+k+r'\s*\{',expand_text,body)
    def mark(m):
        expr=[v.strip() for v in re.split(r',(?![^()]*\))',m[1])]
        variables=','.join(js(v)+':'+v for v in expr)
        parts=['"variables":map[string]any{'+variables+'}']
        # A loop counter can address a derived sequence, a prefix length,
        # a bucket or a sentinel. Don't project it onto unrelated input cells.
        target = {
            214: '"array":strings.Split(a,"")', 482: '"array":strings.Split(t,"")',
            1657: '"array":strings.Split("abcdefghijklmnopqrstuvwxyz","")',
        }.get(number,canvas)
        if target: parts.append(target)
        if t in ('[]int','string','[]string') and 'i' in expr and re.search(r'\bfor\s+i\b',body):
            position = {2707:'i-1', 2369:'i-1', 1668:'i-1', 1626:'u'}.get(number,'i')
            if number not in {313,740,1560,1662,2375,164}:
                parts.append('"active":[]int{'+position+'}')
        if visual=='matrix' and 'i' in expr and 'j' in expr:
            parts.append('"cell":[]int{i,j}')
        selected=expr[:3]
        label='，'.join(VARS.get(k,k).replace('%','%%')+' = %v' for k in selected)
        return '\ntrace(fmt.Sprintf('+js(label)+','+','.join(selected)+'),map[string]any{'+','.join(parts)+'})\n'
    body,count=MARK.subn(mark,body)
    assert count or 'trace(' in body, 'no decision mark'
    sig='func '+fn+'('+', '.join(k+' '+v for k,v in params)+') '+ret
    zero={'int':'0','int64':'0','float64':'0','bool':'false','string':'""'}.get(ret,'nil')
    code=sig+' {\ntrace('+js('开始：'+idea)+',map[string]any{'+init+'})\n'
    code+='answer := func() '+ret+' {\n'+body+'\n}()\n'
    end={'*TreeNode':'encodeTree(answer)','*ListNode':'encodeList(answer)'}.get(ret,'answer')
    terminal='"result":'+end
    if ret in ('*ListNode','*TreeNode'): terminal+=',"array":'+end
    code+='trace('+js('完成：'+rule)+', map[string]any{'+terminal+'})\nreturn answer\n}\n'+helper
    return visual,gofmt(code),sig+' {\n    // 先想清楚每一步需要保留什么。\n    return '+zero+'\n}'

def q(number,title,en,topic,sig,cost,task,idea,rule,pitfall,body,cases,d='m',slug='',mode='exact',helper='',fn=''):
    slug,en,d,paid=CATALOG[str(number)]
    topic=TOPICS.get(topic,topic)
    assert topic in FOCUS, topic
    params,ret=resolve(sig)
    names=[k for k,_ in params]
    if not fn:
        fn=re.sub('[^A-Za-z0-9]','',slug.split('-')[0])+''.join(w.capitalize() for w in slug.split('-')[1:])
        if not fn[0].isalpha() or fn in {'main','init','trace','invoke','min','max','len','cap','int','string','copy','append','clear','delete','range','select','map','type','func','make','new','defer','var','return'}:fn='solve'+str(number)
    task,idea,rule,pitfall=map(phrase,[task,idea,rule,pitfall])
    visual,code,starter=compile_go(params,ret,fn,body,helper,idea,rule,number)
    tests=[]
    for i,c in enumerate(cases):
        assert len(c)==len(names)+1, 'wrong test arity '+repr(c)
        data=dict(zip(names,c[:-1]))
        tests.append(dict(input=data,expected=c[-1],name=name_case(data,i,c[-1])))
    assert len({js(t['input']) for t in tests})==len(tests)>=5, 'duplicate test inputs or too few cases'
    first,second=tests[:2]
    t,s=cost.rsplit('/',1)
    constraints=['下标从 0 开始。动画输入的总规模不超过 400，练习输入不超过 64 KB。']
    if any('string' in v for _,v in params) and not any(k in task for k in ('Unicode','UTF-8','中文')):
        constraints.append('字符按 ASCII 处理，字符集合见题意。')
    if any(v=='*TreeNode' for _,v in params):constraints.append('树采用层序数组，null 表示缺少子节点。')
    if any(v=='*ListNode' for _,v in params):constraints.append('链表按从头到尾的顺序输入节点值。')
    steps=[('拆开这组输入',show(first['input'])+'。'+idea),('跟踪关键状态',rule),('换一个例子检验',show(second['input'])+' 时，答案为 '+js(second['expected'])+'。'+pitfall)]
    return dict(id=slug,number=number,title=title,englishTitle=en,topic=topic,difficulty=LEVEL[d],
      minutes=dict(e=15,m=28,h=45)[d],order=10000+number,description=task,
      constraints=constraints,story='从 '+show(first['input'])+' 开始。'+FOCUS[topic],intuition=idea,invariant=rule,
      walkthrough=[dict(title=a,text=b) for a,b in steps],hints=[FOCUS[topic],idea],pitfalls=[pitfall],
      complexity=dict(time=format_cost(t),space=format_cost(s),explanation=idea+'按这一路径，时间为 '+format_cost(t)+'，辅助空间为 '+format_cost(s)+'。'),
      starterCode=starter,referenceCode=code,functionName=fn,parameters=[dict(name=a,goType=b) for a,b in params],
      returnType=ret,judgeMode=mode,defaultInput=first['input'],tests=tests,visualization=visual)

def build(paths,out,verbose=True):
    out.mkdir(exist_ok=True,parents=True)
    seen=set()
    errors=[]
    for path in paths:
        def emit(*args,**kw):
            try:
                item=q(*args,**kw)
                file=item['id']+'.json'
                assert file not in ORIGINAL and file not in seen, 'slug conflict '+file
                seen.add(file)
                data=(json.dumps(item,ensure_ascii=False,indent=2)+'\n').encode()
                target=out/file
                if not target.exists() or target.read_bytes()!=data:
                    temp=target.with_suffix('.tmp')
                    temp.write_bytes(data)
                    temp.replace(target)
            except Exception as ex:
                errors.append(f'{path.name} #{args[0]}: {ex!r}')
        def compact(n,title,topic,sig,cost,text,body,cases,**kwargs):
            emit(n,title,'',topic,sig,cost,*text.split('|'),body,cases,**kwargs)
        def oracle(inputs,independent):
            return [(*a,independent(*a)) if isinstance(a,tuple) else (a,independent(a)) for a in inputs]
        try: runpy.run_path(str(path),init_globals=dict(q=emit,A=compact,E=oracle,B=True,F=False,N=None))
        except Exception as ex: errors.append(f'{path}: {ex!r}')
    if verbose:
        print('compiled',len(seen),'errors',len(errors))
        for e in errors:print(e)
    return seen,errors

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('sources',nargs='*',type=Path)
    parser.add_argument('--output',type=Path,default=CACHE/'new')
    args=parser.parse_args()
    for file,h in ORIGINAL.items():
        assert hashlib.sha256((BASE/file).read_bytes()).hexdigest()==h,file
    _,errors=build(args.sources or sorted(HERE.glob('*/*.py')),args.output)
    raise SystemExit(bool(errors))
