"""Original Chinese teaching material; only writes this expansion's owned IDs."""
import json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/'content/problems'
ITEMS=[]
def add(n,slug,zh,en,topic,params,ret,description,lesson,body,cases,cost,difficulty='medium',visual=None,judge='exact',constraints=None):
    story,intuition,invariant,steps,pitfall,question,correct,wrong=lesson
    # Keep trace calls on their own lines even inside compact authored branches.
    positions=[]; cursor=0
    while True:
        start=body.find('trace(',cursor)
        if start<0: break
        depth=1; end=start+6; quoted=False; escaped=False
        while depth:
            c=body[end]
            if quoted:
                if escaped: escaped=False
                elif c=='\\': escaped=True
                elif c=='"': quoted=False
            elif c=='"': quoted=True
            elif c=='(': depth+=1
            elif c==')': depth-=1
            end+=1
        positions.append((start,end));cursor=end
    for start,end in reversed(positions):
        body=body[:start]+'\n'+body[start:end]+'\n'+body[end:].lstrip('; ')
    body=re.sub(r'for (\w+),(\w+):=range (\w+) \{',lambda m:m[0] if m[1]=='_' else 'for '+m[1]+':=range '+m[3]+' {'+m[2]+':='+m[3]+'['+m[1]+'];',body)
    fn=''.join([slug.split('-')[0]]+[s.title() for s in slug.split('-')[1:]])
    sig=f'func {fn}('+', '.join(a+' '+b for a,b in params)+') '+ret
    name,typ=params[0]
    state='map[string]any{"variables":map[string]any{'+','.join('"'+a+'":'+a for a,b in params)+'}}'
    if typ in ('[]int','[]string'):state='map[string]any{"array":'+name+'}'
    elif typ=='[][]int':state='map[string]any{"matrix":'+name+'}'
    elif typ=='string':state='map[string]any{"array":strings.Split('+name+', "")} '
    code=sig+' {\n    trace("建立输入状态，先看要处理的数据", '+state+')\n    answer := func() '+ret+' {\n'+ '\n'.join('        '+l for l in body.strip().splitlines())+'\n    }()\n    trace("完成：输出经过上述步骤得到的答案",map[string]any{"result":answer})\n    return answer\n}'
    formatted=subprocess.run(['gofmt'],input='package main\n'+code,text=True,capture_output=True,check=True).stdout
    code=formatted.split('package main\n',1)[1].lstrip('\n')
    if constraints is None:
        constraints=[]
        for name,typ in params:
            if typ=='string': constraints.append(f'{name}为ASCII字符串，长度0到2000。')
            elif typ=='[]string': constraints.append(f'{name}最多1000项，每项为ASCII字符串，总字符数不超过10000。')
            elif typ=='[]int': constraints.append(f'{name}长度0到10000，元素绝对值不超过1000000。')
            elif typ=='[][]int': constraints.append(f'{name}为矩形整数矩阵，最多100×100，元素绝对值不超过1000000。')
            else: constraints.append(f'{name}为{typ}数值，具体合法范围见题目描述。')
    zero={'int':'0','int64':'0','float64':'0','bool':'false','string':'""','[]int':'[]int{}','[][]int':'[][]int{}','[]string':'[]string{}','[][]string':'[][]string{}'}[ret]
    opts=[correct]+wrong
    shift=n%len(opts);opts=opts[shift:]+opts[:shift]
    tests=[{'name':label,'input':dict(zip([a for a,b in params],vals)),'expected':expected} for vals,expected,label in cases]
    p=dict(id=slug,number=n,title=zh,englishTitle=en,topic=topic,difficulty=difficulty,order=1000+n,minutes=18 if difficulty=='easy' else 30 if difficulty=='medium' else 40,
      description=description,story=story,intuition=intuition,invariant=invariant,
      walkthrough=[{'title':s.split('：')[0],'text':s.split('：',1)[1]} for s in steps],pitfalls=pitfall,hints=[steps[0].split('：',1)[1],intuition],
      quiz={'question':question,'options':opts,'answer':(-shift)%len(opts),'explanation':correct+'。'+invariant},complexity={'time':cost[0],'space':cost[1],'explanation':cost[2]},
      constraints=constraints,
      functionName=fn,parameters=[{'name':a,'goType':b} for a,b in params],returnType=ret,judgeMode=judge,
      starterCode=sig+' {\n    // 先定义状态的含义，再写更新步骤。\n    return '+zero+'\n}',referenceCode=code,
      visualization=visual or ('matrix' if typ=='[][]int' else 'array'),defaultInput=tests[0]['input'],tests=tests)
    assert len(tests)>=5 and 'trace(' in body,slug
    ITEMS.append(p)
def write():
    for p in ITEMS:
        path=OUT/(p['id']+'.json')
        if path.exists():
            old=json.loads(path.read_text());assert old['number']==p['number'],path
        path.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    print('wrote',len(ITEMS),'questions:',','.join(str(p['number']) for p in ITEMS))
