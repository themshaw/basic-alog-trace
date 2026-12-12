from common import add
TRIE='''
type TrieNode struct {Next [26]*TrieNode;End bool;Word string;Sum int}
func trieInsert(root *TrieNode,word string){node:=root;for i:=range word{k:=word[i]-'a';if node.Next[k]==nil{node.Next[k]=&TrieNode{}};node=node.Next[k]};node.End=true;node.Word=word}
func trieFind(root *TrieNode,word string)*TrieNode {node:=root;for i:=range word{node=node.Next[word[i]-'a'];if node==nil{return nil}};return node}
func trieState(root *TrieNode,word string) map[string]any {nodes:=[]map[string]any{};edges:=[]map[string]any{};var visit func(*TrieNode,string);visit=func(n *TrieNode,p string){label:="起点";if p!=""{label=p[len(p)-1:]};if n.End{label+="✓"};nodes=append(nodes,map[string]any{"id":"root"+p,"label":label});for i,c:=range n.Next{if c!=nil{next:=p+string(rune('a'+i));edges=append(edges,map[string]any{"from":"root"+p,"to":"root"+next});visit(c,next)}}};visit(root,"");return map[string]any{"nodes":nodes,"edges":edges,"variables":map[string]any{"word":word}}}
'''
add(208,'implement-trie-prefix-tree','实现 Trie 前缀树','Implement Trie Prefix Tree','trie',[('ops','[]string'),('words','[]string')],'[]int',[
 ((['insert','search','search','startsWith','insert','search'],['apple','apple','app','app','app','app']),[0,1,0,1,0,1],'完整词和前缀不同'),(([],[]),[],'无操作'),((['search','startsWith'],['a','a']),[0,0],'空字典'),((['insert','insert','search'],['a','a','a']),[0,0,1],'重复插入'),((['insert','startsWith','search'],['cat','ca','car']),[0,1,0],'分支缺失')],
 'ops与words等长，执行insert/search/startsWith。insert输出0，查询真为1假为0。单词和前缀均非空小写英文；图中✓表示完整单词结尾。','共享开头的单词像城市道路，共用一段街道，在不同出口分岔。','每条边存一个字母，完整路径表示前缀；终止标记区分完整单词与仅有前缀。','从根沿单词逐字母走到的节点，恰好对应这个前缀。',[('逐字插入','缺少字母分支时才创建节点。'),('标记词尾','插入末端设置End，而非沿途全部标记。'),('区分查询','search要求路径存在且End，startsWith只要求路径存在。')],['把前缀节点都标为词尾会把未插入的短词误判存在。','重复词不能产生重复路径。'],('每次 O(L)','O(总插入字符数)','L为该次单词长度，共享前缀共用节点。'),'''
func solve(ops []string,words []string) []int {root:=&TrieNode{};out:=[]int{};for i,op:=range ops{word:=words[i];v:=0;switch op{case "insert":trieInsert(root,word);case "search":n:=trieFind(root,word);if n!=nil&&n.End{v=1};case "startsWith":if trieFind(root,word)!=nil{v=1}};out=append(out,v)
 trace("字符路径与完整单词标记分开维护",trieState(root,word))
 };return out}
''',helpers=TRIE,visual='graph',limits=['操作仅insert/search/startsWith；words与ops等长；字符串为非空小写英文。'])
add(211,'design-add-search-words','添加与搜索单词','Design Add and Search Words Data Structure','trie',[('ops','[]string'),('words','[]string')],'[]int',[
 ((['addWord','addWord','addWord','search','search','search'],['bad','dad','mad','pad','.ad','b..']),[0,0,0,0,1,1],'通配符探索分支'),(([],[]),[],'空操作'),((['search'],['.']),[0],'空词库'),((['addWord','search','search'],['a','a','..']),[0,1,0],'长度必须一致'),((['addWord','search'],['abc','a.c']),[0,1],'中间通配')],
 'addWord插入非空小写单词并输出0；search可包含.，代表恰好一个任意字母，输出1或0。数组等长。','路标是具体字母时只能走一条路；遇见通配符时要查看所有可能出口。','普通字符沿单边继续，点号递归所有孩子；只有模式耗尽且词尾成立才匹配。','search(node,i)只判断从当前前缀开始能否匹配模式后缀。',[('建字典树','插入共享前缀并标记词尾。'),('处理字符','字母沿对应孩子，点号尝试每个非空孩子。'),('严格收尾','模式用完后必须停在完整单词节点。')],['点号不是任意长度，只匹配一个字符。','路径存在不代表完整单词存在。'],('插入 O(L)，查询最坏 O(访问节点数)','O(总字符数+L)','查询有通配符时可能访问多个分支，递归深度至多模式长度。'),'''
func solve(ops []string,words []string) []int {root:=&TrieNode{};out:=[]int{};for i,op:=range ops{word:=words[i];v:=0;if op=="addWord"{trieInsert(root,word)}else{var search func(*TrieNode,int)bool;search=func(node *TrieNode,j int)bool{if node==nil{return false};if j==len(word){return node.End};if word[j]!='.'{return search(node.Next[word[j]-'a'],j+1)};for _,child:=range node.Next{if child!=nil&&search(child,j+1){return true}};return false};if search(root,0){v=1}};out=append(out,v)
 trace("通配点在同一深度探索所有字母分支",trieState(root,word))
 };return out}
''',helpers=TRIE,visual='graph',limits=['操作addWord/search；插入小写非空单词，查询可额外含.；两数组等长。'])
add(212,'word-search-ii','单词搜索 II','Word Search II','trie',[('board','[][]string'),('words','[]string')],'[]string',[
 (([['o','a','a','n'],['e','t','a','e'],['i','h','k','r'],['i','f','l','v']],['oath','pea','eat','rain']),['eat','oath'],'共享前缀剪枝'),(([],['a']),[],'空网格'),(([['a']],['a','aa']),['a'],'同格不可重复'),(([['a','b'],['c','d']],['ab','ac','bd','abcd']),['ab','ac','bd'],'只能四邻'),(([['a','a']],['a','aa','a']),['a','aa'],'去重输出')],
 '在小写字母网格中查找words内可由上下左右相邻格组成的单词，同一路径不能重复使用格子。输出不重复，顺序任意。','沿地图走路时随身带一本按前缀组织的索引，走到没有任何候选词的前缀就立即回头。','字典树把多个单词的搜索合并，共享前缀只走一次；路径标记保证同格不重用。','递归节点对应当前网格路径的字母前缀，访问表仅标记当前路径。',[('准备索引','把候选词放进字典树。'),('从每格出发','只有字典树存在该字符分支才继续。'),('记录并回退','到词尾保存单词，清除该词尾防重复；离开格子恢复访问标记。')],['全局永久visited会漏掉从其他起点来的合法路径。','发现一个单词后不能立刻停止，可能还有更长词。'],('最坏 O(rows×cols×4^L+总词长)','O(总词长+rows×cols+L)','Trie提前剪掉无候选前缀；L为最长候选词长度。'),'''
func solve(board [][]string,words []string) []string {root:=&TrieNode{};for _,w:=range words{trieInsert(root,w)};ans:=[]string{};if len(board)==0||len(board[0])==0{return ans};m,n:=len(board),len(board[0]);used:=make([][]bool,m);for i:=range used{used[i]=make([]bool,n)};path:=[]string{};var dfs func(int,int,*TrieNode);dfs=func(r,c int,node *TrieNode){if r<0||r>=m||c<0||c>=n||used[r][c]{return};child:=node.Next[board[r][c][0]-'a'];if child==nil{return};used[r][c]=true;path=append(path,board[r][c]);if child.End{ans=append(ans,child.Word);child.End=false}
 trace("沿网格路径匹配字典树前缀",map[string]any{"matrix":board,"cell":[2]int{r,c},"path":path,"result":ans})
 dfs(r-1,c,child);dfs(r+1,c,child);dfs(r,c-1,child);dfs(r,c+1,child);used[r][c]=false;path=path[:len(path)-1]};for r:=0;r<m;r++{for c:=0;c<n;c++{dfs(r,c,root)}};return ans}
''',helpers=TRIE,visual='matrix',judge='unordered',level='hard',limits=['board矩形，每格一个小写英文字母；words为非空小写单词，可重复。'])
add(648,'replace-words','单词替换','Replace Words','trie',[('dictionary','[]string'),('sentence','string')],'string',[
 ((['cat','bat','rat'],'the cattle was rattled by the battery'),'the cat was rat by the bat','最短词根替换'),(([],'a b'),'a b','空字典'),((['a','aa'],'aaa aa a'),'a a a','最短优先'),((['dog'],'cat'),'cat','不匹配'),((['ab'],'abc abacus'),'ab ab','共享前缀')],
 '用dictionary中最短的前缀词根替换句子里的单词；没有词根保持原词。输入为小写英文单词，以单个空格分隔。','读到第一个能独立成词的前缀，就可以把后面的长尾省略。','字典树从左到右找第一个词尾，天然给出最短匹配词根。','扫描到第一个End之前，没有更短字典词根匹配该单词。',[('建词根树','把字典词根插入并标记结束。'),('寻找最短','每个单词逐字走，遇词尾马上停止。'),('保持句序','按原顺序拼接替换后的词。')],['走到最长词根才停止会违反最短要求。','找不到分支时应保留原词而非截断。'],('O(字典总字符数+句子长度)','O(字典总字符数+句子长度)','每个字母最多沿Trie走一次，输出长度与句子同阶。'),'''
func solve(dictionary []string,sentence string) string {root:=&TrieNode{};for _,w:=range dictionary{trieInsert(root,w)};parts:=strings.Split(sentence," ");for i,w:=range parts{node:=root;for j:=range w{node=node.Next[w[j]-'a'];if node==nil{break};if node.End{parts[i]=w[:j+1];break}}
 trace("首个词尾就是最短词根",map[string]any{"array":parts,"pointers":map[string]int{"word":i}})
 };return strings.Join(parts," ")}
''',helpers=TRIE,visual='array',limits=['字典为非空小写单词；句子非空，单词间恰有一个空格。'])
add(677,'map-sum-pairs','键值映射求和','Map Sum Pairs','trie',[('ops','[]string'),('keys','[]string'),('values','[]int')],'[]int',[
 ((['insert','sum','insert','sum','insert','sum'],['apple','ap','app','ap','apple','ap'],[3,0,2,0,2,0]),[0,3,0,5,0,4],'覆盖值只传播差量'),(([],[],[]),[],'无操作'),((['sum'],['a'],[0]),[0],'不存在前缀'),((['insert','sum','sum'],['a','a','ab'],[4,0,0]),[0,4,0],'精确词与长前缀'),((['insert','insert','sum'],['aa','ab','a'],[-2,3,0]),[0,0,1],'正负权重')],
 'insert为键写入或覆盖整数值，输出0；sum查询所有以指定前缀开头的键的值之和。ops、keys、values等长，仅insert读取values。','每条街道记录所有下属店铺营业额；一家店更新时，沿途街道只补上新旧差额。','保存旧值后计算delta，把差额加到键路径每个节点，前缀查询无需枚举所有键。','Trie节点Sum等于以该节点前缀开头的全部当前键值之和。',[('记住旧值','map保存每个完整键的上次值。'),('传播差额','新值减旧值，沿字符路径累加。'),('读取前缀','找到对应节点，返回Sum；路径不存在则0。')],['覆盖键时直接累加新值会重复计算旧值。','值可以为负，不能把不存在与值0混淆。'],('每次 O(L)','O(总键字符数)','更新和查询都只走对应键或前缀长度。'),'''
func solve(ops []string,keys []string,values []int) []int {root:=&TrieNode{};old:=map[string]int{};out:=[]int{};for i,op:=range ops{key:=keys[i];answer:=0;if op=="insert"{delta:=values[i]-old[key];old[key]=values[i];node:=root;node.Sum+=delta;for j:=range key{k:=key[j]-'a';if node.Next[k]==nil{node.Next[k]=&TrieNode{}};node=node.Next[k];node.Sum+=delta};node.End=true}else{node:=trieFind(root,key);if node!=nil{answer=node.Sum}};out=append(out,answer)
 trace("更新只沿键路径传播差额",trieState(root,key))
 };return out}
''',helpers=TRIE,visual='graph',limits=['ops为insert/sum；三个数组等长；keys非空小写英文。'])
