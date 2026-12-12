from common import add,write
add(5,'longest-palindromic-substring','最长回文子串','Longest Palindromic Substring','two-pointers',[('s','string')],'string',
'返回 s 中最长的连续回文子串。回文从两端读相同；允许返回任意一个最长答案，空串返回空串。',
('把镜子放在一排字母中间，向左右看能配对多远。','每个回文都有一个字符中心或两个字符之间的中心，枚举中心再向外扩。','扩张区间内部始终是回文，遇到第一对不同字符即可停止。',['枚举中心：同时尝试奇数和偶数长度的中心。','向外配对：左右字符相等就扩张，记录更长区间。','截取答案：用起点和长度返回原串片段。'],['只尝试单字符中心会漏掉 abba。','返回的是连续子串，不是可以跳过字符的子序列。'],'为什么每个位置要扩张两次？','回文可能有一个中心字符，也可能以字符间隙为中心',['为了避免下标越界','因为每个字符必须使用两次']),
'''start,best:=0,0
expand:=func(l,r int) {
    for l>=0 && r<len(s) && s[l]==s[r] { l--; r++ }
    length:=r-l-1
    if length>best { start,best=l+1,length }
    trace("中心向外配对，保留目前最长回文",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":l+1,"right":r-1},"variables":map[string]any{"best":best,"start":start}})
}
for i:=0;i<len(s);i++ { expand(i,i);expand(i,i+1) }
return s[start:start+best]''',
[(('babad',),'bab','奇数中心与并列答案'),(('cbbd',),'bb','偶数中心'),(('',),'','空串'),(('a',),'a','单字符'),(('aaaa',),'aaaa','全相同'),(('abc',),'a','多个长度一答案')],('O(n²)','O(1)','共有2n个中心，每个中心最多扩张n步，只记录边界。'))
add(6,'zigzag-conversion','Z 字形变换','Zigzag Conversion','array',[('s','string'),('numRows','int')],'string',
'把 s 的字符按从上到下、再斜向上往返写入 numRows 行，最后逐行拼接。numRows 至少为1。',
('电梯每到顶楼或底楼就反向，乘客的名字按当前楼层记下。','每个字符只需知道当前行和移动方向，不必真的铺出空白矩阵。','row 始终是下一个字符应写入的行。',['准备行：为每一行保存已写入字符。','往返移动：顶端改为向下，底端改为向上。','逐行读取：连接每行内容得到结果。'],['一行时必须直接返回，否则方向更新越界。'],'为什么不用保存空白格？','输出只依赖每行字符的顺序',['斜线没有任何字符','所有字符最终在同一行']),
'''if numRows<=1 || numRows>=len(s) { trace("无需往返，输入顺序不变",map[string]any{"variables":map[string]any{"rows":numRows}}); return s }
rows:=make([]string,numRows);row,dir:=0,1
for i:=0;i<len(s);i++ {
 rows[row]+=string(s[i])
 trace("把当前字符写入所在行",map[string]any{"array":strings.Split(s,""),"active":[]int{i},"auxiliary":rows,"variables":map[string]any{"row":row,"direction":dir}})
 if row==0 {dir=1};if row==numRows-1 {dir=-1};row+=dir
}
return strings.Join(rows,"")''',
[(('PAYPALISHIRING',3),'PAHNAPLSIIGYIR','三行往返'),(('ABCD',2),'ACBD','两行'),(('HELLO',1),'HELLO','一行'),(('AB',5),'AB','行数更多'),(('',3),'','空串')],('O(n)','O(n+r)','每个字符写入一次，保存每行字符；r是行数。'))
add(8,'string-to-integer-atoi','字符串转整数','String to Integer (atoi)','array',[('s','string')],'int',
'跳过开头空格，读取可选正负号及其后连续十进制数字。遇到非数字停止，无数字返回0，结果夹在32位有符号整数范围内。',
('读一张带有空格和备注的金额纸条，只认开头合法的数字部分。','把过程分成空格、符号、数字三个阶段，溢出时直接夹到边界。','累加值只包含已经读过的合法数字。',['跳过空格：只跳过前导空格。','识别符号：最多读取一个正号或负号。','累加数字：每步乘10加当前数字，检查32位界限。'],['中间出现符号后不能继续读数字。','必须在过大数字溢出前判断。'],'读到 42words 后应怎么办？','返回42，数字段在第一个非数字处结束',['继续找后面的数字拼接','返回0，因为含字母']),
'''i:=0;for i<len(s)&&s[i]==' ' {i++};sign:=1
if i<len(s)&&(s[i]=='+'||s[i]=='-') {if s[i]=='-' {sign=-1};i++}
value:=int64(0)
for i<len(s)&&s[i]>='0'&&s[i]<='9' {
 value=value*10+int64(s[i]-'0')
 trace("读入一位数字并检查边界",map[string]any{"array":strings.Split(s,""),"active":[]int{i},"variables":map[string]any{"value":value,"sign":sign}})
 if sign==1&&value>2147483647 {return 2147483647};if sign==-1&&value>2147483648 {return -2147483648};i++
}
return sign*int(value)''',
[(('  -42tail',),-42,'前导空格负号'),(('4193 with words',),4193,'遇字母停止'),(('words 987',),0,'开头非法'),(('91283472332',),2147483647,'上溢'),(('-91283472332',),-2147483648,'下溢'),(('',),0,'空串'),(('+',),0,'只有符号')],('O(n)','O(1)','每个读取字符至多处理一次，只保存游标、符号和数值。'),constraints=['字符串只含ASCII字符，长度不超过200。','返回范围为[-2147483648,2147483647]。'])
add(12,'integer-to-roman','整数转罗马数字','Integer to Roman','math',[('num','int')],'string',
'把1到3999的整数转换为规范罗马数字。使用I,V,X,L,C,D,M，并允许IV,IX,XL,XC,CD,CM六种减法组合。',
('用有特殊面额的纪念币凑金额，大面额能用时先用大面额。','把900、400等减法组合也当成面额，从大到小扣除。','已经输出的符号值与剩余num相加，等于最初输入。',['列出面额：按1000,900,500等降序保存值和符号。','依次兑换：当前面额能扣就追加符号并扣除。','结束读取：余数变成0时所有数值都已编码。'],['不能仅列七个基本符号，否则4会写成IIII。'],'为什么需要把9单独列为IX？','规范表示要求使用减法组合，不能重复九次I',['因为IX表示11','因为I不能重复出现']),
'''values:=[]int{1000,900,500,400,100,90,50,40,10,9,5,4,1};symbols:=[]string{"M","CM","D","CD","C","XC","L","XL","X","IX","V","IV","I"};answer:=""
for i,v:=range values {
 for num>=v {answer+=symbols[i];num-=v
 trace("兑换当前最大可用符号",map[string]any{"array":symbols,"active":[]int{i},"variables":map[string]any{"remaining":num,"roman":answer}})
 }
}
return answer''',
[((58,),'LVIII','组合加法'),((1994,),'MCMXCIV','多个减法组合'),((4,),'IV','四'),((9,),'IX','九'),((3999,),'MMMCMXCIX','上边界')],('O(1)','O(1)','输入上限3999，符号数量和候选面额都被常数限制。'),constraints=['1 <= num <= 3999。'])
add(13,'roman-to-integer','罗马数字转整数','Roman to Integer','math',[('s','string')],'int',
'将一个合法规范罗马数字转换成整数。如果一个符号小于紧邻右侧符号，就减去它，否则加上它。',
('账本中小数额放在大数额前表示抵扣，例如IV是5减1。','逐个符号看右邻居，就能知道当前是加项还是减项。','累计和等于已经扫描符号在完整罗马表达式中的贡献。',['查符号值：用表映射I到M。','判断符号方向：比右邻小就取负，否则取正。','累计结果：把每一项贡献相加。'],['只有左侧紧邻较大符号时才是减项。'],'IV中的I为什么取负？','它比紧邻右侧V小，表示抵扣',['I在所有位置都取负','罗马数字按ASCII大小计算']),
'''values:=map[byte]int{'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000};sum:=0
for i:=0;i<len(s);i++ {v:=values[s[i]];if i+1<len(s)&&v<values[s[i+1]] {v=-v};sum+=v
 trace("根据右邻决定加减",map[string]any{"array":strings.Split(s,""),"active":[]int{i},"variables":map[string]any{"contribution":v,"sum":sum}})
}
return sum''',
[(('LVIII',),58,'加法'),(('MCMXCIV',),1994,'减法组合'),(('IV',),4,'减一'),(('IX',),9,'减一到九'),(('MMMCMXCIX',),3999,'最大值')],('O(n)','O(1)','一次扫描，符号表大小固定。'),'easy',constraints=['s 是表示1到3999的合法规范罗马数字。'])
add(14,'longest-common-prefix','最长公共前缀','Longest Common Prefix','array',[('strs','[]string')],'string',
'返回所有字符串开头共同出现的最长连续片段。没有公共前缀或数组为空时返回空串。',
('多个人的地址从省市开始逐项比对，遇到第一次不同就停止。','以第一串为候选，和后续每个字符串比较并缩短候选。','prefix始终是已处理所有字符串的最长公共前缀。',['确定候选：从第一串开始。','逐串对齐：比较同一位置，保留相同的前段。','返回前缀：全部字符串核对后，返回剩余候选；空前缀不会再变长。'],['短字符串可能先结束，不能越界读。'],'处理下一串时前缀能变长吗？','不能，新约束只会保留或缩短公共前缀',['可以，只要新串更长','长度始终等于第一串']),
'''if len(strs)==0 {trace("没有字符串，共同前缀为空",map[string]any{"result":""});return ""};prefix:=strs[0]
for i:=1;i<len(strs);i++ {j:=0;for j<len(prefix)&&j<len(strs[i])&&prefix[j]==strs[i][j] {j++};prefix=prefix[:j]
 trace("加入一个字符串后缩短共同前缀",map[string]any{"array":strs,"active":[]int{i},"variables":map[string]any{"prefix":prefix}})
}
return prefix''',
[((['flower','flow','flight'],),'fl','部分相同'),((['dog','racecar','car'],),'','无公共前缀'),(([],),'','空数组'),((['same'],),'same','单串'),((['ab',''],),'','含空串')],('O(S+k)','O(1)','S是字符串总长度，k是字符串个数；逐串访问并比较字符，前缀复用原字符串。'),'easy')
add(28,'find-first-occurrence','找出字符串中第一个匹配项','Find the Index of the First Occurrence in a String','array',[('haystack','string'),('needle','string')],'int',
'返回 needle 在 haystack 中第一次连续出现的起点，不存在返回-1；空模式返回0。用KMP前缀表避免重复比较。',
('拼图试到一半不匹配，已经拼好的前后重复部分可以沿用。','前缀表记录模式的最长相同真前后缀，失败时模式指针跳到可复用位置。','j表示当前已匹配的模式前缀长度。',['构造前缀表：对模式本身计算每段可复用的前后缀。','扫描文本：不匹配时沿前缀表回退j，文本指针不回退。','检测完整匹配：j达到模式长度时返回起点。'],['回退到pi[j-1]而不是j-1，否则失去线性复杂度。'],'KMP为什么不需要回退文本指针？','前缀表已编码匹配部分中仍可能成立的起点',['文本没有重复字符','模式必须与文本等长']),
'''if len(needle)==0 {trace("空模式在起点匹配",map[string]any{"result":0});return 0}
pi:=make([]int,len(needle));j:=0
for i:=1;i<len(needle);i++ {for j>0&&needle[i]!=needle[j] {j=pi[j-1]};if needle[i]==needle[j] {j++};pi[i]=j}
j=0
for i:=0;i<len(haystack);i++ {for j>0&&haystack[i]!=needle[j] {j=pi[j-1]};if haystack[i]==needle[j] {j++}
 trace("当前字符匹配后，模式前缀长度更新",map[string]any{"array":strings.Split(haystack,""),"active":[]int{i},"auxiliary":pi,"variables":map[string]any{"matched":j}})
 if j==len(needle) {return i-j+1}
}
return -1''',
[(('sadbutsad','sad'),0,'第一个匹配'),(('leetcode','leeto'),-1,'不存在'),(('aaaaab','aaab'),2,'重复前缀回退'),(('abc',''),0,'空模式'),(('','a'),-1,'空文本')],('O(n+m)','O(m)','文本与模式指针累计前进和回退都是线性，前缀表占m个位置。'))
add(43,'multiply-strings','字符串相乘','Multiply Strings','math',[('num1','string'),('num2','string')],'string',
'两个无前导零的非负整数字符串相乘，返回十进制字符串。不能把整串转为内置整数；允许单独处理每位。',
('把小学竖式乘法摊开：每一对数位的乘积都有固定落点。','长度m和n的数相乘最多m+n位，乘积落在i+j+1，进位落在i+j。','低位已整理的格子都小于10，较高格子保留待传播的进位。',['准备结果格：分配m+n个数位。','逐位相乘：从低位组合乘积并分出进位。','去前导零：全部为零时保留一个0。'],['不能用int解析整串，长数字会溢出。'],'两个下标i和j的个位积存在哪？','结果的i+j+1位置',['只放在i位置','永远放在最后一位']),
'''digits:=make([]int,len(num1)+len(num2))
for i:=len(num1)-1;i>=0;i-- {for j:=len(num2)-1;j>=0;j-- {p:=int(num1[i]-'0')*int(num2[j]-'0')+digits[i+j+1];digits[i+j+1]=p%10;digits[i+j]+=p/10}
 trace("完成一行竖式乘法并保留进位",map[string]any{"array":digits,"variables":map[string]any{"row":i}})
}
start:=0;for start<len(digits)-1&&digits[start]==0 {start++};out:="";for _,d:=range digits[start:] {out+=strconv.Itoa(d)};return out''',
[(('123','456'),'56088','多位进位'),(('2','3'),'6','单位数'),(('0','999'),'0','零'),(('99','99'),'9801','连续进位'),(('1000','1000'),'1000000','末尾零')],('O(mn)','O(m+n)','每对数位相乘一次，结果使用最多m+n格。'),constraints=['num1与num2各包含1到200个十进制数字。','除了字符串0，不含前导零。'])
add(49,'group-anagrams','字母异位词分组','Group Anagrams','array',[('strs','[]string')],'[][]string',
'将小写英文字母组成的字符串分组，同组字符串的字母种类和数量相同。组与组的顺序、组内顺序均不限。',
('把字母磁贴拆下来装袋，只要每种磁贴数量相同，就能拼成同一类单词。','用26个字母频次构成签名，相同签名归入同一个桶。','每个桶中的词都有完全相同的26维计数。',['数出签名：统计每个词的字母频率。','寻找桶：签名相同就追加，不同就建组。','收集结果：把各组输出，顺序不影响正确性。'],['只记录字母是否出现会把ab和aab混在一起。'],'为什么频次比字母集合更合适？','频次同时区分字母种类与重复数量',['集合已经记录每个字母次数','单词长度总不相同']),
'''groups:=map[[26]int]int{};out:=[][]string{}
for i,s:=range strs {key:=[26]int{};for j:=0;j<len(s);j++ {key[s[j]-'a']++};group,exists:=groups[key];if !exists {group=len(out);groups[key]=group;out=append(out,[]string{})};out[group]=append(out[group],s)
 trace("按26个字母的数量把单词归入同一组",map[string]any{"array":strs,"active":[]int{i},"variables":map[string]any{"signature":key,"group":out[group],"groups":len(groups)}})
}
return out''',
[((['eat','tea','tan','ate','nat','bat'],),[['eat','tea','ate'],['tan','nat'],['bat']],'三组'),(([''],),[['']],'空词'),((['a'],),[['a']],'单词'),(([],),[],'空数组'),((['ab','aab','baa','ba'],),[['ab','ba'],['aab','baa']],'区分重复数量')],('O(S+k)','O(S+k)','S为所有字符数，k为单词数；每词建立固定26格签名，再扫描其字符并保留分组。'),judge='unorderedNested',constraints=['每个词仅含小写英文字母，可为空。','词数不超过1000，全部字符数不超过10000。'])
add(58,'length-of-last-word','最后一个单词的长度','Length of Last Word','two-pointers',[('s','string')],'int',
'字符串由英文单词和空格组成。返回最后一个非空单词的长度；没有单词返回0。',
('从一张写满单词的纸条右端看，先越过空白，再数最后一块文字。','从末尾扫能直接找到最后一个词，不必拆分所有词。','跳过尾部空格后，计数区间只含最后一个单词。',['跳过尾空格：右指针走到最后一个字母。','反向计数：直到空格或字符串开头。','返回长度：计数不含两侧空白。'],['不要把尾部空格当成长度为零的最后一个词。'],'为什么从右端开始？','可以直接定位最后一个单词，忽略前面的词',['单词必须倒着读','第一个词一定最长']),
'''i:=len(s)-1;for i>=0&&s[i]==' ' {i--};length:=0
for i>=0&&s[i]!=' ' {length++;i--
 trace("向左计数最后一个单词",map[string]any{"array":strings.Split(s,""),"variables":map[string]any{"position":i,"length":length}})
}
return length''',
[(('Hello World',),5,'普通句子'),(('  fly me to the moon  ',),4,'尾空格'),(('a',),1,'单字母'),(('   ',),0,'只有空格'),(('',),0,'空串')],('O(n)','O(1)','最坏扫描整个串，只保存指针和计数。'),'easy')
add(67,'add-binary','二进制求和','Add Binary','bit',[('a','string'),('b','string')],'string',
'两个二进制字符串相加，返回规范二进制字符串。不能直接把完整字符串转成整数，输入0可单独出现。',
('像十进制竖式加法，只是满二就向高位进一。','从右向左把两位和进位加起来，当前位取模2，下一进位除2。','carry是已经处理的低位向当前位产生的唯一进位。',['对齐低位：两个指针分别从末尾开始。','逐位相加：缺失位当0，记录当前位与进位。','反转结果：低位先得到，最后恢复正常顺序。'],['循环结束还可能剩一个进位。'],'1+1+1的当前位和进位是什么？','当前位1，进位1',['当前位0，进位1','当前位3，进位0']),
'''i,j,carry:=len(a)-1,len(b)-1,0;out:=[]byte{}
for i>=0||j>=0||carry>0 {sum:=carry;if i>=0 {sum+=int(a[i]-'0');i--};if j>=0 {sum+=int(b[j]-'0');j--};out=append(out,byte(sum%2)+'0');carry=sum/2
 trace("写入一个二进制位并传递进位",map[string]any{"array":strings.Split(string(out),""),"variables":map[string]any{"carry":carry}})
}
for l,r:=0,len(out)-1;l<r;l,r=l+1,r-1 {out[l],out[r]=out[r],out[l]};return string(out)''',
[(('1010','1011'),'10101','多位相加'),(('11','1'),'100','连续进位'),(('0','0'),'0','双零'),(('1','0'),'1','单零'),(('1111','1111'),'11110','同长度进位')],('O(m+n)','O(m+n)','每位处理一次，输出最多多一位。'),'easy',constraints=['a和b仅含0和1，长度1到10000。','除0外没有前导零。'])
add(151,'reverse-words','反转字符串中的单词','Reverse Words in a String','two-pointers',[('s','string')],'string',
'按单词逆序输出，删除前后空格，把多个单词间空格归一成一个空格。字母在单词内部的顺序不变。',
('把句子的每个单词写成一张卡，只交换卡片位置，不把卡片上的字倒过来。','先提取非空单词，再双指针交换两端单词。','区间外的词已经在最终位置，区间内仍待反转。',['识别单词：忽略连续空格，提取非空词。','交换两端：左端和右端词互换并向中间移动。','单空格连接：避免保留多余空白。'],['反转整串会把单词内部字母也反过来。'],'应该反转什么？','单词的排列顺序，而非每个单词内部字母',['每个字母','仅交换第一和最后一个字母']),
'''words:=strings.Fields(s)
for l,r:=0,len(words)-1;l<r;l,r=l+1,r-1 {words[l],words[r]=words[r],words[l]
 trace("交换两端完整单词",map[string]any{"array":words,"pointers":map[string]int{"left":l,"right":r}})
}
trace("所有词已经归位，使用单空格连接",map[string]any{"array":words})
return strings.Join(words," ")''',
[(('the sky is blue',),'blue is sky the','多词'),(('  hello world  ',),'world hello','两侧空格'),(('a good   example',),'example good a','中间多空格'),(('one',),'one','单词'),(('   ',),'','全空格')],('O(n)','O(n)','提取和拼接都线性，保存单词与输出。'))
add(165,'compare-version-numbers','比较版本号','Compare Version Numbers','array',[('version1','string'),('version2','string')],'int',
'版本号由点分隔的非负整数段构成。逐段比较，忽略每段前导零，缺失段视为0；较小返回-1，相等0，较大1。',
('比较书的卷、章、节编号，前面的层级先决定大小，不能当小数比较。','用字符串长度和字典序比较去零后的段，避免超大版本段溢出。','前面所有已比较段都相等时，当前段才有决定权。',['拆出段：按点分隔并将缺段补0。','忽略前导零：空掉的段等价于0。','首次差异决定：比较有效位数，再比较字典序。'],['1.10大于1.2，不能当浮点数。'],'1.0与1.0.0相比如何？','相等，缺失段视为0',['前者更小，因为更短','前者更大，因为零更少']),
'''a,b:=strings.Split(version1,"."),strings.Split(version2,".");n:=max(len(a),len(b))
for i:=0;i<n;i++ {x,y:="","";if i<len(a) {x=strings.TrimLeft(a[i],"0")};if i<len(b) {y=strings.TrimLeft(b[i],"0")}
 trace("比较当前层级的有效数字",map[string]any{"variables":map[string]any{"part":i,"left":x,"right":y}})
 if len(x)<len(y) {return -1};if len(x)>len(y) {return 1};if x<y {return -1};if x>y {return 1}
}
return 0''',
[(('1.01','1.001'),0,'前导零'),(('1.0','1.0.0'),0,'缺段视零'),(('0.1','1.1'),-1,'第一段较小'),(('1.10','1.2'),1,'按整数段'),(('99999999999999999999','2'),1,'超大段')],('O(n+m)','O(n+m)','扫描并拆分两串，比较各段总字符数。'))
add(205,'isomorphic-strings','同构字符串','Isomorphic Strings','array',[('s','string'),('t','string')],'bool',
'判断能否把 s 的每种字符一致替换成 t 中一种字符，使两串相同。不同字符不能映射到同一个字符，长度不同返回false。',
('给每个学生换一个代号：同一人始终同一代号，不同人不能共用代号。','维护两个方向的映射，既保证一致，也保证一对一。','已扫描字符对在两个映射中互为对应。',['核对长度：长度不等无法逐位替换。','检查双向关系：任一方向与已有映射冲突就失败。','登记新关系：未冲突时保存两种方向。'],['只检查s到t会把ab到aa误判为真。'],'为什么需要反向映射？','防止两个不同源字符映射到同一个目标字符',['为了排序字符串','为了支持不同长度']),
'''if len(s)!=len(t) {trace("长度不一致无法一一对应",map[string]any{"result":false});return false};a,b:=map[byte]byte{},map[byte]byte{}
for i:=0;i<len(s);i++ {x,y:=s[i],t[i];if v,ok:=a[x];ok&&v!=y {return false};if v,ok:=b[y];ok&&v!=x {return false};a[x]=y;b[y]=x
 trace("登记无冲突的双向字符映射",map[string]any{"array":strings.Split(s,""),"active":[]int{i},"variables":map[string]any{"source":string(x),"target":string(y),"pairs":len(a)}})
}
return true''',
[(('egg','add'),True,'重复一致'),(('foo','bar'),False,'同源冲突'),(('paper','title'),True,'多个映射'),(('ab','aa'),False,'反向冲突'),(('',''),True,'空串')],('O(n)','O(1)','ASCII字符种类最多256，双向表大小有固定上限。'),'easy')
add(290,'word-pattern','单词规律','Word Pattern','array',[('pattern','string'),('s','string')],'bool',
'pattern中的每个字符对应s中的一个非空格单词，要求双向一一对应。连续空格视作单词分隔。',
('用字母表示整句单词的重复方式，例如abba表示第一第四词相同、第二第三词相同。','同构检查的目标从一个字符扩展到一个单词。','字母到词与词到字母两个表始终互为逆映射。',['拆分单词：用空白分出词，数量必须等于模式长度。','检查已有映射：两个方向都不能冲突。','建立对应：扫描完没有冲突即满足规律。'],['同一个单词不能对应两个不同字母。'],'abba能对应dog dog dog dog吗？','不能，a和b不能指向同一个词',['能，因为四个位置长度相同','只要最后两个词相同即可']),
'''words:=strings.Fields(s);if len(words)!=len(pattern) {trace("模式长度与单词数量不同",map[string]any{"array":words});return false};a,b:=map[byte]string{},map[string]byte{}
for i,w:=range words {c:=pattern[i];if v,ok:=a[c];ok&&v!=w {return false};if v,ok:=b[w];ok&&v!=c {return false};a[c]=w;b[w]=c
 trace("按整词建立双向对应",map[string]any{"array":words,"active":[]int{i},"variables":map[string]any{"pattern":string(c),"word":w}})
}
return true''',
[(('abba','dog cat cat dog'),True,'符合重复规律'),(('abba','dog cat cat fish'),False,'同字不同词'),(('aaaa','dog cat cat dog'),False,'单字冲突'),(('abba','dog dog dog dog'),False,'反向冲突'),(('',''),True,'两者为空')],('O(n)','O(n)','扫描全部文字一次，存储单词和映射。'),'easy')
add(383,'ransom-note','赎金信','Ransom Note','array',[('ransomNote','string'),('magazine','string')],'bool',
'判断能否从magazine中取出字符拼成ransomNote，每个字符最多用一次。输入只含小写英文字母。',
('从一盒字母磁贴中拿出所需字母，每拿一次库存减一。','先数库存，再逐个消耗请求；任何一种库存不足即失败。','库存等于杂志字母总量减去已使用的字母数量。',['统计库存：为26种字母累加数量。','消耗请求：每个所需字母扣掉一个。','判断不足：库存变负说明无法拼成。'],['字母存在并不代表重复数量够用。'],'magazine只有一个a，能拼aa吗？','不能，同一字符不能使用两次',['能，因为包含a','只要长度允许就能']),
'''count:=make([]int,26);for i:=0;i<len(magazine);i++ {count[magazine[i]-'a']++}
for i:=0;i<len(ransomNote);i++ {k:=ransomNote[i]-'a';count[k]--
 trace("从字母库存中消耗一个字符",map[string]any{"array":count,"active":[]int{int(k)},"variables":map[string]any{"needed":string(ransomNote[i])}})
 if count[k]<0 {return false}
}
return true''',
[(('aa','aab'),True,'库存充足'),(('a','b'),False,'缺字母'),(('aa','ab'),False,'次数不足'),(('','abc'),True,'空请求'),(('abc','cba'),True,'顺序不重要')],('O(n+m)','O(1)','两个字符串各扫描一次，计数表固定26格。'),'easy',constraints=['两个字符串只含小写英文字母，长度不超过10000。'])
add(392,'is-subsequence','判断子序列','Is Subsequence','two-pointers',[('s','string'),('t','string')],'bool',
'判断能否从t中删除部分字符而不改变剩余字符顺序，得到s。子序列不要求连续。',
('在一串路标中按顺序寻找行程要求，可以跳过无关路标，但不能回头。','匹配到当前需要字符就推进s指针，否则只推进t。','s[:i]已经按顺序匹配到t扫描过的部分。',['指向需求：i指向s里下一个需要的字符。','扫描候选：遍历t，遇到匹配就推进i。','核对完成：i到达s结尾即匹配全部需求。'],['子序列允许跳过字符，但不允许改变顺序。'],'为什么第一次匹配到字符就可以使用？','更早匹配给后面的字符留下最多空间',['每个字符只出现一次','子序列必须连续']),
'''i:=0
for j:=0;j<len(t);j++ {if i<len(s)&&s[i]==t[j] {i++}
 trace("扫描文本并尽早满足下一个字符",map[string]any{"array":strings.Split(t,""),"active":[]int{j},"variables":map[string]any{"matched":i,"needed":len(s)}})
}
return i==len(s)''',
[(('abc','ahbgdc'),True,'可跳跃匹配'),(('axc','ahbgdc'),False,'缺字符'),(('','abc'),True,'空需求'),(('abc',''),False,'空候选'),(('ba','ab'),False,'顺序不允许倒置')],('O(n+m)','O(1)','扫描t一次，s指针只向前；只用两个位置。'),'easy')
add(443,'string-compression','压缩字符串','String Compression','two-pointers',[('chars','[]string')],'[]string',
'每项是一个ASCII字符，将连续相同字符压缩为字符与次数；次数1省略。站内返回压缩后的字符数组，例如12个a返回["a","1","2"]，等价于原题有效前缀。',
('把连续相同的车票打成一捆，用一张标签写名称和数量。','读指针找一段连续重复，写指针写压缩结果。','写指针之前都是已完成的压缩片段，写位置不会超过读过的范围。',['找重复段：从read扩展到不同字符。','写字符和次数：先写一个字符，重复时写十进制数字。','处理下一段：返回写指针之前的有效前缀。'],['次数大于9时要拆成多位字符。','只能压缩连续重复，不能把不同位置的同字符合并。'],'aaabaaa应有几组？','三组：aaa、b、aaa',['两组：a与b','一组，因为首尾相同']),
'''write:=0
for read:=0;read<len(chars); {end:=read+1;for end<len(chars)&&chars[end]==chars[read] {end++};c:=chars[read];count:=end-read;chars[write]=c;write++
 if count>1 {for _,d:=range strconv.Itoa(count) {chars[write]=string(d);write++}}
 trace("把一个连续段压缩到已完成前缀",map[string]any{"array":chars,"pointers":map[string]int{"read":end-1,"write":write-1},"variables":map[string]any{"count":count,"length":write}})
 read=end
}
return chars[:write]''',
[((['a','a','b','b','c','c','c'],),['a','2','b','2','c','3'],'多个连续段'),((['a'],),['a'],'单字符'),(([],),[],'空数组'),((['a']*12,),['a','1','2'],'两位次数'),((['a','b','a'],),['a','b','a'],'非连续不合并')],('O(n)','O(1)','每个字符被读写常数次，返回原数组的有效前缀。'),constraints=['chars长度不超过10000，每项恰好一个ASCII字符。','输出采用字符数组，不返回原题的长度整数。'])
add(459,'repeated-substring-pattern','重复的子字符串','Repeated Substring Pattern','array',[('s','string')],'bool',
'判断非空字符串能否由某个更短的非空字符串重复至少两次组成。空串返回false。',
('看一圈壁纸是不是由同一块花纹不断平铺，接缝移开后仍能找到原花纹。','把s复制两遍，去掉首尾字符；如果还能找到s，就存在非平凡的循环位移周期。','合法重复意味着存在小于长度的循环位移后字符串不变。',['组成双倍串：把两份s首尾相接。','排除原位置：去掉最外两端字符，避免平凡匹配。','寻找完整串：仍能匹配说明存在更短周期。'],['必须去掉首尾，否则任何串都能在双倍串开头匹配。'],'为什么需要排除双倍串首尾？','去掉不代表重复的原始起点匹配',['为了把字符串排序','避免所有字符被删除']),
'''if len(s)==0 {trace("空串不含非空周期",map[string]any{"result":false});return false};doubled:=s+s;middle:=doubled[1:len(doubled)-1]
trace("排除原始起点，只保留非平凡循环位移",map[string]any{"array":strings.Split(middle,""),"variables":map[string]any{"pattern":s}})
return strings.Contains(middle,s)''',
[(('abab',),True,'两次重复'),(('aba',),False,'无周期'),(('abcabcabc',),True,'三次重复'),(('a',),False,'单字符'),(('aaaa',),True,'单字符周期'),(('',),False,'空串')],('O(n²) 上界','O(n)','拼接占线性空间；按一般子串查找给出保守二次上界，库实现可能更快。'),'easy')
write()
