"""Original teaching content; expected test outputs are authored independently."""
import json, pathlib, re, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
ITEMS=[]
def add(n,slug,title,english,topic,params,ret,cases,desc,story,intuition,invariant,steps,pitfalls,cost,code,*,difficulty='medium',judge='exact',constraints='',visual=None,initial=None):
    fn=''.join([slug.split('-')[0]]+[s.title() for s in slug.split('-')[1:]])
    signature=', '.join(a+' '+b for a,b in params);args=', '.join(a for a,b in params)
    if initial is None:
        a,t=params[0]
        if t in ('[]int','[]string'):initial='"array":'+a
        elif t in ('[][]int','[][]string'):initial='"matrix":'+a
        elif t=='string':initial='"array":strings.Split('+a+', "")'
        elif t=='*TreeNode':initial='"variables":map[string]any{"提示":"沿着树的父子关系计算"}'
        else:initial='"variables":map[string]any{'+','.join('"'+a+'":'+a for a,b in params)+'}'
    code=re.sub(r'for (\w+),\s*(\w+)\s*:=\s*range (\w+)\s*\{', lambda m: m[0] if m[1]=='_' else 'for '+m[1]+':=range '+m[3]+' {'+m[2]+':='+m[3]+'['+m[1]+'];', code)
    ref=f'func {fn}({signature}) {ret} {{\n    trace("开始：{steps[0].split("：")[-1]}", map[string]any{{{initial}}})\n    answer := solve({args})\n    trace("完成：汇总本题结果", map[string]any{{"result":answer}})\n    return answer\n}}\n'+code.strip()+'\n'
    zero='nil' if ret.startswith('[]') or ret.startswith('*') else {'int':'0','bool':'false','string':'""','float64':'0','int64':'0'}[ret]
    options=[invariant,pitfalls[0],'只要当前示例正确，就可以忽略其他输入和边界条件'];shift=n%3;options=options[shift:]+options[:shift]
    item=dict(id=slug,number=n,title=title,englishTitle=english,topic=topic,difficulty=difficulty,order=1000+n,minutes=20 if difficulty=='easy' else 30 if difficulty=='medium' else 40,
      description=desc,story=story,intuition=intuition,invariant=invariant,
      walkthrough=[{'title':s.split('：')[0],'text':s.split('：',1)[-1]} for s in steps],
      hints=[steps[0].split('：',1)[-1],intuition],pitfalls=pitfalls,
      complexity={'time':cost[0],'space':cost[1],'explanation':cost[2]},
      constraints=constraints.split('|'),functionName=fn,parameters=[{'name':a,'goType':b} for a,b in params],returnType=ret,judgeMode=judge,
      starterCode=f'func {fn}({signature}) {ret} {{\n    // 先明确状态含义，再实现转移和边界。\n    return {zero}\n}}',referenceCode=ref,
      visualization=visual or ('matrix' if params[0][1] in ('[][]int','[][]string') else 'backtracking' if topic=='backtracking' else 'dp' if topic=='dp' else 'array'),
      defaultInput=dict(zip([a for a,b in params],cases[0][0])),
      tests=[{'input':dict(zip([a for a,b in params],args)), 'expected':out,'name':name} for args,out,name in cases],
      quiz={'question':'理解「'+title+'」时，哪条性质支撑这套解法？','options':options,'answer':(-shift)%3,'explanation':intuition+' '+invariant})
    for field in ('referenceCode','starterCode'):
        formatted=subprocess.run(['gofmt'],input='package main\n\n'+item[field],text=True,capture_output=True,check=True).stdout
        item[field]=formatted.split('\n\n',1)[1]
    assert len(cases)>=5
    ITEMS.append(item)
def write():
    existing={json.load(open(f))['number']:f for f in (ROOT/'content/problems').glob('*.json')}
    assert len({p['number'] for p in ITEMS})==len(ITEMS)
    for p in ITEMS:
        target=ROOT/'content/problems'/(p['id']+'.json')
        assert p['number'] not in existing or existing[p['number']]==target, (p['number'],existing.get(p['number']))
        target.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    print(','.join(p['id'] for p in ITEMS))
