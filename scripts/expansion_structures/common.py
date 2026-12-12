"""Original authored lessons; expected answers are specified independently of Go solutions."""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ITEMS=[]
TREE='''
func treeView(root *TreeNode) []string {
 out:=[]string{}; if root==nil{return out};q:=[]*TreeNode{root}
 for len(q)>0 {n:=q[0];q=q[1:];if n==nil{out=append(out,"∅");continue};out=append(out,strconv.Itoa(n.Val));q=append(q,n.Left,n.Right)}
 for len(out)>0&&out[len(out)-1]=="∅"{out=out[:len(out)-1]};return out
}
'''
LIST='''
func listView(head *ListNode) []int {out:=[]int{};for head!=nil{out=append(out,head.Val);head=head.Next};return out}
func chainIDs(head *ListNode) map[*ListNode]int {ids:=map[*ListNode]int{};for n:=head;n!=nil;n=n.Next{if _,ok:=ids[n];ok{break};ids[n]=len(ids)};return ids}
func chainState(ids map[*ListNode]int,marks map[string]*ListNode)map[string]any {nodes:=make([]map[string]any,len(ids));edges:=[]map[string]any{};vars:=map[string]any{};for name,n:=range marks{if id,ok:=ids[n];ok{vars[name]=strconv.Itoa(id)}else{vars[name]="nil"}};for node,id:=range ids{status:="";for _,n:=range marks{if n==node{status="active"}};nodes[id]=map[string]any{"id":strconv.Itoa(id),"label":strconv.Itoa(node.Val),"status":status};if next,ok:=ids[node.Next];ok{edges=append(edges,map[string]any{"from":strconv.Itoa(id),"to":strconv.Itoa(next),"active":status=="active"})}};sort.Slice(edges,func(i,j int)bool{return edges[i]["from"].(string)<edges[j]["from"].(string)});return map[string]any{"nodes":nodes,"edges":edges,"variables":vars}}
'''
def add(n,slug,title,en,topic,params,ret,cases,desc,story,intuition,invariant,steps,pitfalls,complexity,body,*,level='medium',visual=None,judge='exact',limits=None,helpers=''):
 fn='exercise'+str(n);sig=', '.join(k+' '+t for k,t in params);args=', '.join(k for k,t in params)
 k,t=params[0]
 if t=='*TreeNode': initial='"array":treeView('+k+')'
 elif t=='*ListNode':initial='"array":listView('+k+')'
 elif t in ('[]int','[]string'):initial='"array":'+k
 elif t=='[][]int' or t=='[][]string':initial='"matrix":'+k
 elif t=='string':initial='"array":strings.Split('+k+', "")'
 else:initial='"variables":map[string]any{'+','.join('"'+k+'":'+k for k,t in params)+'}'
 final='treeView(answer)' if ret=='*TreeNode' else 'listView(answer)' if ret=='*ListNode' else 'answer'
 code=f'func {fn}({sig}) {ret} {{\n trace("读入数据，明确待维护的结构", map[string]any{{{initial}}})\n answer:=solve({args})\n trace("汇总结果", map[string]any{{"result":{final}}})\n return answer\n}}\n'+body.strip()+'\n'+helpers
 if '*TreeNode' in [ret]+[t for _,t in params] or 'treeView(' in body:code+=TREE
 if '*ListNode' in [ret]+[t for _,t in params] or 'listView(' in body or 'chainState(' in body:code+=LIST
 code=subprocess.run(['gofmt'],input='package main\n'+code,text=True,capture_output=True,check=True).stdout.removeprefix('package main\n').lstrip()
 zero='nil' if ret.startswith(('[]','*')) else {'int':'0','bool':'false','string':'""','float64':'0'}[ret]
 tests=[dict(input=dict(zip([k for k,t in params],values)),expected=exp,name=name) for values,exp,name in cases]
 assert len(tests)>=5,(n,len(tests))
 wrong=[pitfalls[0],'忽略输入结构，从头重复扫描所有已处理元素']
 options=[invariant,*wrong];shift=n%3;options=options[shift:]+options[:shift]
 p=dict(id=slug,number=n,title=title,englishTitle=en,topic=topic,difficulty=level,order=500+n,minutes=25 if level=='easy' else 40 if level=='medium' else 55,description=desc, constraints=limits or [desc,'输入结构规模≤1000，动画建议≤15；整数结果在Go int范围内。'],story=story,intuition=intuition,invariant=invariant,walkthrough=[dict(title=a,text=b) for a,b in steps],hints=[steps[0][1],steps[1][1]],pitfalls=pitfalls,complexity=dict(time=complexity[0],space=complexity[1],explanation=complexity[2]),functionName=fn,parameters=[dict(name=k,goType=t) for k,t in params],returnType=ret,judgeMode=judge,starterCode=f'func {fn}({sig}) {ret} {{\n // 先明确结构的不变量，再实现更新步骤。\n return {zero}\n}}',referenceCode=code,visualization=visual or {'linked-list':'linked-list','stack':'stack','heap':'array','tree':'tree','trie':'tree','design':'array'}[topic],defaultInput=tests[0]['input'],tests=tests,quiz=dict(question='这个算法能够持续正确处理后续数据，依靠哪条性质？',options=options,answer=(-shift)%3,explanation=intuition+' '+invariant))
 ITEMS.append(p)
def emit():
 old={json.loads(f.read_text())['number']:f for f in (ROOT/'content/problems').glob('*.json')}
 for p in ITEMS:
  target=ROOT/'content/problems'/f"{p['id']}.json"
  if p['number'] in old and old[p['number']]!=target:raise RuntimeError('duplicate '+str(p['number']))
  target.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
 print('Authored',len(ITEMS),'structure courses')
 (ROOT/'scripts/expansion_structures/manifest.json').write_text(json.dumps([{'number':p['number'],'id':p['id'],'topic':p['topic']} for p in ITEMS],ensure_ascii=False,indent=2)+'\n')
