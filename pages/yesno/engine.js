// YES/NO by 0x03A6 · MIT · see LICENSE
function startYesNo(original, interactive) {


'use strict'
const $=id=>document.getElementById(id),src=$('src'),cv=$('cv'),tau=2*Math.PI
const samples={...{"unanimous":"arm = move(yhand(ysign), 0.59, -0.32)\npair = overlay(arm, halfturn(arm))\nvote = overlay(pair, rotate(pair, pi/3), rotate(pair, -pi/3))\noverlay(nface, spin(vote, 2))",'sample1':"p(t) = sin(pi*t+pi/2)\npos(x) = (x + abs(x))/2\npop(x) = 1-(1-x)*(1-x)*(1-x)\nshow(x) = scale(x, t => pop(pos(p(t))))\nside(x) = scale(x, t => pop(pos(-p(t))))\noverlay(show(yes), side(mirror(no)))",'sample2':"branch(x) = overlay(yface, move(yhand(yring(x)), 0.35, -0.12), mirror(move(nhand(nring(x)), 0.35, -0.12)))\ngrow(x) = branch(delay(x, 0.23))\nrepeat(grow, 3)(no)","reply":"reply(x) = y(mirror(delay(n(x), 0.22)))\nrepeat(reply, 4)(no)",'sample3':"beat(t) = sin(pi*t)\na = rotate(move(yhand(ysign), 0.18, 0), t => 0.47*beat(t))\nb = mirror(rotate(move(nhand(nsign), 0.18, 0), t => -0.47*beat(t)))\noverlay(rotate(nface, t => 0.35*beat(t)), a, b)",'sample4':"ballot(k) = rotate(move(yhand(ysign), 0.59, -0.32), k*pi/3)\nwheel = overlay(ballot(0), ballot(1), ballot(2), ballot(3), ballot(4), rotate(move(nhand(nsign), 0.59, -0.32), -pi/3))\noverlay(yface, rotate(wheel, t => 2*pi*t - 1.8*sin(pi*t)))"},'sample5':'y(n(y(n(yes))))','sample6':'yes','sample7':'no','sample8':'repeat(y, 9)(yes)','sample9':'combine(ysign, yhand, ysign)','sample10':'overlay(yface, yhand(ysign), mirror(nhand(nsign)))','sample11':'combine(nface, spin(yhand, 2), y(no))','sample12':'f(x) = y(delay(n(x), 0.18))\nrepeat(f, 4)(yes)','sample13':'arm = rotate(yhand, t => sin(2*pi*t)/2)\nf = combine(nface, arm)\nf(yring(no))','sample14':'f = combine(_, nhand, nsign)\nf(ysign)'}
const titles=['Unanimous except for me','Firm convictions','One-person meeting','Yes, but no','Left brain vs. right brain','The last veto','Alternating stack','Yes','No','All yes','A sign holding a sign','Two minds','Around the face','Delayed relay','Custom arm','Partial application']
const reference={
'Writing a script':{
'Comments':'Use # to comment out the rest of a line. Separate statements with a newline or semicolon. Keep each expression on one line.',
'Definitions':'Use name = expression or f(x, y) = expression. Define names before use. Names are case-sensitive and use ASCII letters, digits and underscores. Start with a letter or underscore. No recursion.',
'Output':'Return one sticker as the last expression. Do not include JavaScript, imports, return statements or Markdown fences. A complete example follows.\npair = y . n\nrepeat(pair, 3)(yes)',
'Types':'A sticker is a drawable animation. An arm is a function from a sticker to a sticker. Numeric transform arguments can also be functions of local time t in seconds. Example: rotate(no, t => sin(pi*t)/3).'},
'Stickers':{
'n(x)':'Put x inside a red sign held by a disapproving face. Requires one sticker. For the default, write no without parentheses.',
'no':'A disapproving face holding a red cross.',
'y(x)':'Put x inside a green sign held by an approving face. Requires one sticker. For the default, write yes without parentheses.',
'yes':'An approving face holding a green check.'},
'Components and layers':{
'combine(face, hand, sign)':'Place hand(sign) over face. The sign is used as supplied. Example: combine(nface, yhand, ysign).',
'nface':'Disapproving face only.',
'nhand(sign)':'Hold a sticker with the original no motion. Use nhand without parentheses for the arm function.',
'nring(x)':'Add a red frame to x. Nested arms may extend outside the frame.',
'nsign':'Red cross sign.',
'overlay(a, b, ...)':'Draw stickers back to front at a shared origin. Example: overlay(yface, yhand(ysign), mirror(nhand(nsign))).',
'yface':'Approving face only.',
'yhand(sign)':'Hold a sticker with the original yes motion. Use yhand without parentheses for the arm function.',
'yring(x)':'Add a green frame to x.',
'ysign':'Green check sign.'},
'Geometry':{
'flip(x)':'Reflect top to bottom.',
'halfturn(x)':'Rotate by pi radians about the local origin.',
'invert(x)':'Alias of halfturn. Colors stay unchanged.',
'mirror(x)':'Reflect left to right.',
'move(x, dx, dy)':'Move right and down in units of one face radius. Automatic framing can hide global translation or scaling.',
'orbit(x, angle)':'Alias of rotate. Example: combine(yface, orbit(yhand, pi), nsign).',
'rotate(x, angle)':'Rotate clockwise in radians. A hand rotates around the face center. Example: rotate(yhand(ysign), pi/4).',
'scale(x, factor)':'Scale uniformly about the local origin. Example: overlay(yes, scale(no, .4)).',
'spin(x, seconds)':'Turn once per nonzero period. A negative period reverses direction.'},
'Time':{
'delay(x, seconds)':'Sample x at t - seconds. Negative values advance playback. delay(.2)(yes) also works.',
'freeze(x, seconds)':'Show one instant of x.',
'reverse(x)':'Sample x at -t.',
'speed(x, factor)':'Sample x at t * factor. Example: speed(yes, 1/2).'},
'Functions':{
'Arrow functions':'Use x => expression for a single argument. Chain arrows for more arguments, e.g. a => b => overlay(a,b).',
'compose(f, g, x)':'Return f(g(x)). compose(f,g) is the same as f . g.',
'Composition (.)':'Apply the right function first. (y . n)(yes) equals y(n(yes)). Dot associates right and binds tighter than arithmetic but looser than calls. Write (f . g)(x), since f . g(x) composes f with the result of g(x). Both sides must be functions accepting one argument.',
'Partial application':'Named user functions and fixed-arity transforms, combine, compose and repeat accept arguments in stages. Use _ for a missing slot. Example: quarter = rotate(_, pi/2) then quarter(yes) on the next line.',
'repeat(f, count, x)':'Apply f to x count times, from 0 to 256 inclusive. Example: repeat(y . n, 4)(no).'},
'Numbers and math':{
'abs(x)':'Absolute value.',
'Arithmetic':'Use decimal numbers, parentheses, unary + and -, then * and / before + and -. Division uses floating point. .25 and 1/4 are equal. No exponent notation, powers or modulo. Each literal and arithmetic result must be finite with magnitude below 10000000.',
'cos(x)':'Cosine in radians.',
'pi':'The number π.',
'sin(x)':'Sine in radians.'},
'Playback and export':{
'Animation':'The preview loops automatically. Built-in animations repeat every 2 seconds. Choose a loop length that contains whole cycles of all motions.',
'Export':'PNG saves the current frame. APNG keeps full transparency at 60 or interpolated 120 fps. GIF uses a limited palette and binary transparency. The preview is white and the exported background is transparent.',
'Limits':'Up to 8000 script characters, 2048 internal nesting levels and 10000 node visits and drawing operations each per frame. Reuse named objects to share work. Vector redraw bypasses the image cache and may hit the drawing limit sooner.'}}
const make=(parent,tag,value)=>{let e=document.createElement(tag);e.textContent=value;parent.append(e);return e}
async function copyText(b,text){
 let label=b.dataset.label||b.textContent;b.dataset.label=label
 try{await navigator.clipboard.writeText(text);b.textContent=tr('已复制','Copied')}
 catch{let a=make(document.body,'textarea',text);a.style.cssText='position:fixed;left:-9999px;top:0';a.select()
 try{b.textContent=document.execCommand('copy')?tr('已复制','Copied'):tr('复制失败','Copy failed')}catch{b.textContent=tr('复制失败','Copy failed')}a.remove()}
 clearTimeout(b.timer);b.timer=setTimeout(()=>b.textContent=label,1600)}
let zh=true,manual='',lastError=''
const tr=(cn,en)=>zh?cn:en
const cnTitles=['全票通过，除我以外','立场非常坚定','开会之前只有一个人','你说得对，但我不同意','左右脑互搏','最后一票否决','红绿套娃','对的对的','不对不对','全都对','牌子举牌','左右为难','绕脸一圈','延迟接力','自定义手臂','柯里化']
const cnReference={
'编写脚本':{
'注释':'用 # 注释本行后面的内容。用换行或分号分隔语句，每条表达式写在一行内。',
'定义':'用 name = 表达式 定义变量，用 f(x, y) = 表达式 定义函数。先定义再使用。名称区分大小写，由英文字母、数字和下划线组成，不能以数字开头。不支持递归定义。',
'输出':'最后一条表达式必须得到一个表情。只输出脚本，不要附加 JavaScript、导入语句、return 或 Markdown 代码围栏。下面是完整示例。\npair = y . n\nrepeat(pair, 3)(yes)',
'类型':'表情是可绘制的动画。手是接收一个表情并返回一个表情的函数。变换的数值参数也可以是时间函数，t 表示局部时间，单位为秒。例如 rotate(no, t => sin(pi*t)/3)。'},
'表情':{
'n(x)':'让不认同的脸举起带红框的 x。必须传入一个表情。要用默认表情，直接写 no，不加括号。',
'no':'举红叉的「不对不对」。',
'y(x)':'让认同的脸举起带绿框的 x。必须传入一个表情。要用默认表情，直接写 yes，不加括号。',
'yes':'举绿勾的「对的对的」。'},
'组件与图层':{
'combine(face, hand, sign)':'把 hand(sign) 叠到 face 上，直接使用传入的牌子。例如 combine(nface, yhand, ysign)。',
'nface':'「不对不对」的脸。',
'nhand(sign)':'用「不对不对」的动作举起 sign。传递手这个函数时，直接写 nhand。',
'nring(x)':'给 x 加红框。嵌套的手和牌可以伸出框外。',
'nsign':'红叉牌。',
'overlay(a, b, ...)':'按从后到前的顺序叠放，共用同一原点。例如 overlay(yface, yhand(ysign), mirror(nhand(nsign)))。',
'yface':'「对的对的」的脸。',
'yhand(sign)':'用「对的对的」的动作举起 sign。传递手这个函数时，直接写 yhand。',
'yring(x)':'给 x 加绿框。',
'ysign':'绿勾牌。'},
'几何变换':{
'flip(x)':'上下翻转。',
'halfturn(x)':'绕局部原点旋转 π 弧度，即中心对称。',
'invert(x)':'与 halfturn 相同，颜色保持不变。',
'mirror(x)':'左右翻转。',
'move(x, dx, dy)':'向右、向下平移，以脸的半径为单位。自动取景可能抵消整个画面的平移或缩放。',
'orbit(x, angle)':'与 rotate 相同。例如 combine(yface, orbit(yhand, pi), nsign)。',
'rotate(x, angle)':'顺时针旋转，角度以弧度计。手绕脸心旋转。例如 rotate(yhand(ysign), pi/4)。',
'scale(x, factor)':'绕局部原点等比缩放。例如 overlay(yes, scale(no, .4))。',
'spin(x, seconds)':'每隔指定秒数转一圈，周期不能为零。负数表示反向。'},
'时间变换':{
'delay(x, seconds)':'取 x 在 t - seconds 时刻的画面。负数表示提前。也可以写 delay(.2)(yes)。',
'freeze(x, seconds)':'把 x 定格在指定时刻。',
'reverse(x)':'取 x 在 -t 时刻的画面，即倒放。',
'speed(x, factor)':'取 x 在 t * factor 时刻的画面。例如 speed(yes, 1/2) 表示半速播放。'},
'函数':{
'箭头函数':'用 x => 表达式 创建单参数函数。多参数可写作连续的箭头函数，例如 a => b => overlay(a,b)。',
'compose(f, g, x)':'返回 f(g(x))。compose(f,g) 等价于 f . g。',
'复合运算符 (.)':'先执行右边的函数。(y . n)(yes) 等价于 y(n(yes))。点号右结合，优先级高于四则运算、低于函数调用。请写 (f . g)(x)，因为 f . g(x) 会先计算 g(x)。两边都应能作为一元函数调用。',
'部分应用与柯里化':'自定义的具名函数、固定参数个数的变换以及 combine、compose、repeat 都支持分批传参。用 _ 占位。例如先写 quarter = rotate(_, pi/2)，下一行写 quarter(yes)。',
'repeat(f, count, x)':'对 x 连续应用 count 次 f。次数必须是 0 到 256 的整数。例如 repeat(y . n, 4)(no)。'},
'数字与数学':{
'abs(x)':'绝对值。',
'四则运算':'支持十进制数字、括号和一元正负号。先乘除后加减。除法采用浮点数，.25 等于 1/4。不支持科学计数法、乘方或取模。数值及每步四则运算结果必须有限，且绝对值小于 10000000。',
'cos(x)':'余弦，输入为弧度。',
'pi':'圆周率 π。',
'sin(x)':'正弦，输入为弧度。'},
'播放与导出':{
'动画':'预览自动循环。内置表情的周期为 2 秒。要让动画无缝衔接，请选用所有动作周期的公倍数作为循环时长。',
'导出':'PNG 保存当前帧。APNG 保留完整透明度，可选 60 fps 或插值后的 120 fps。GIF 的颜色数量有限，只支持全透明或不透明。预览底色为白色，导出背景透明。',
'限制':'脚本最多 8000 个字符，内部嵌套上限 2048 层，每帧最多访问 10000 个节点、执行 10000 次绘制。复用已命名的对象可以减少重复计算。逐层矢量重绘会跳过图像缓存，更容易触及绘制上限。'}}
const errors={
'y requires a sticker. Use yes or y(no).':'y 需要一个表情。默认表情请写 yes，嵌套请写 y(no)。',
'n requires a sticker. Use no or n(yes).':'n 需要一个表情。默认表情请写 no，嵌套请写 n(yes)。',
'Expected a finite number. Check your arguments.':'需要有限数值，请检查参数。',
'Number out of range. Use a magnitude below 10000000.':'数值的绝对值必须小于 10000000。',
'Frame exceeds 10000 node visits. Reduce branches or time offsets.':'单帧访问节点超过 10000 次，请减少分支或时间偏移。',
'Expected a sticker. Check for missing function arguments.':'这里需要一个表情，请检查函数是否缺少参数。',
'Transform or time out of range. Check scale, period and offsets.':'变换或时间超出范围，请检查缩放比例、周期和偏移量。',
'Exceeded 2048 internal levels. Reduce nesting.':'内部嵌套超过 2048 层，请减少嵌套。',
'Frame exceeds 10000 draw operations. Enable caching or reduce layers.':'单帧绘制超过 10000 次，请开启缓存或减少图层。',
'Too many function calls. Reduce repetition.':'函数调用过多，请减少重复次数。',
'Too many function calls. Reduce the repetition count.':'函数调用过多，请减少重复次数。',
'Too many arguments for this function.':'传给函数的参数过多。',
"Both sides of '.' must be functions. Try (y . n)(yes).":'点号两边都必须是函数。试试 (y . n)(yes)。',
'combine expects an arm as its second argument. Try yhand.':'combine 的第二个参数应为手，例如 yhand。',
'repeat expects an integer from 0 to 256.':'repeat 的次数必须是 0 到 256 的整数。',
'repeat expects a function first. Try repeat(y, 3)(no).':'repeat 的第一个参数应为函数。试试 repeat(y, 3)(no)。',
'Expected at most one sticker inside the sign.':'牌子里最多放一个表情。',
'Script exceeds 8000 characters.':'脚本超过 8000 个字符。',
'Missing expression. Check for a trailing operator or an unclosed call.':'缺少表达式，请检查末尾的运算符和未闭合的括号。',
'Only functions can be called. Try y(no) or use yes without parentheses.':'只有函数可以调用。试试 y(no)，或直接写 yes。',
'Division by zero. Check the denominator.':'除数不能为零，请检查分母。',
'Unexpected closing parenthesis.':'多了一个右括号。',
'Enter a script to start. Try y(no).':'输入脚本开始预览。试试 y(no)。',
'End with a sticker. If you defined a function, call it on the last line.':'最后一行应得到一个表情。如果定义了函数，请在最后一行调用它。',
'Expression too deep. Reduce nesting.':'表达式过深，请减少嵌套。',
'Nothing visible. Check the scale or add a sticker.':'画面为空，请检查缩放比例或添加表情。'}
function translateError(s){
 if(!zh)return s
 let m=s.match(/^Line (\d+) — (.*)$/)
 if(m)return '第 '+m[1]+' 行 · '+translateError(m[2])
 return errors[s]||s.replace(/^Unknown name "(.*)"\..*$/,'未定义的名称「$1」，请检查拼写或先定义它。').replace(/^Unexpected token "(.*)"\..*$/,'此处不应出现「$1」，请检查逗号或运算符。').replace(/^Unexpected "(.*)"\..*$/,'此处不应出现「$1」，请填写名称、数字或表达式。').replace(/^Expected "(.*)"\..*$/,'缺少「$1」，请检查括号和逗号。')}

let c,box,budget
function fail(s){throw Error(s)}
// Renderer for the shape subset used by QQ system emoji 478 and 479.
const frameAt=t=>(((Math.round(t*120)/2)%120)+120)%120
function value(p,f,def){
 if(!p)return def
 if(!p.a)return p.k
 const ks=p.k
 let j=0;while(j+1<ks.length&&ks[j+1].t<=f)j++
 let a=ks[j],b=ks[j+1],s=a.s
 if(!b||a.t>=f||a.h)return s.length===1?s[0]:s
 function ease(k){
 const v=x=>Array.isArray(x)?x[k]??x[0]:x
 let l=0,r=1,t=0,q=(f-a.t)/(b.t-a.t)
 const bez=(x,y)=>3*t*(1-t)*((1-t)*v(x)+t*v(y))+t*t*t
 for(let i=0;i<16;i++){t=(l+r)/2;if(bez(a.o.x,a.i.x)<q)l=t;else r=t}
 return bez(a.o.y,a.i.y)}
 let u=ease(0),mix=(x,y,w=u)=>x+(y-x)*w
 if(s[0]?.v){let o={c:s[0].c};for(let k of ['i','o','v'])o[k]=s[0][k].map((pt,i)=>pt.map((z,n)=>mix(z,b.s[0][k][i][n])));return o}
 return s.length===1?mix(s[0],b.s[0]):s.map((x,i)=>mix(x,b.s[i],i?ease(i):u))
}
function matrix(k,f){
 const [x,y]=value(k.p,f,[0,0]),[a,b]=value(k.a,f,[0,0]),[w,h]=value(k.s,f,[100,100])
 return new DOMMatrix().translateSelf(x,y).rotateSelf(value(k.r,f,0)).scaleSelf(w/100,h/100).translateSelf(-a,-b)}
function apply(m){c.transform(m.a,m.b,m.c,m.d,m.e,m.f)}
function layerMatrix(d,l,f){let m=matrix(l.ks,f);while(l.parent){l=d.layers.find(z=>z.ind===l.parent);m.preMultiplySelf(matrix(l.ks,f))}return m}
function paintStyle(s,f){
 const rgb=(a,o=1)=>'rgba('+a.slice(0,3).map(x=>Math.round(255*x)).join(',')+','+o+')'
 if(!s.g)return rgb(value(s.c,f))
 let [x,y]=value(s.s,f),[u,v]=value(s.e,f),g=s.t===1?c.createLinearGradient(x,y,u,v):c.createRadialGradient(x,y,0,x,y,Math.hypot(u-x,v-y))
 let a=value(s.g.k,f),n=s.g.p,alpha=a.slice(n*4)
 for(let i=0;i<n;i++){let t=a[4*i],o=1
 if(alpha.length){let k=0;while(k+2<alpha.length&&alpha[k+2]<=t)k+=2
 o=alpha[k+1];if(k+2<alpha.length)o+=(alpha[k+3]-o)*Math.max(0,(t-alpha[k])/(alpha[k+2]-alpha[k]||1))}
 g.addColorStop(Math.max(0,Math.min(1,t)),rgb(a.slice(4*i+1),o))}
 return g
}
function group(g,f){
 if(g.hd)return
 let a=g.it,m=a.at(-1)
 c.save();apply(matrix(m,f));c.globalAlpha*=value(m.o,f,100)/100
 if(a[0].ty==='gr'){for(let j=a.length-2;j>=0;j--)group(a[j],f)}
 else{
 let {v,i,o,c:closed}=value(a[0].ks,f),n=v.length,trim=a.find(s=>s.ty==='tm')
 c.beginPath();c.moveTo(...v[0])
 for(let j=0;j<n-1+Number(closed);j++){let k=(j+1)%n
 c.bezierCurveTo(v[j][0]+o[j][0],v[j][1]+o[j][1],v[k][0]+i[k][0],v[k][1]+i[k][1],...v[k])}
 if(closed)c.closePath()
 if(trim){let len=0;for(let j=1;j<n;j++)len+=Math.hypot(v[j][0]-v[j-1][0],v[j][1]-v[j-1][1])
 let q=value(trim.e,f)/100;if(q<=0){c.restore();return}c.setLineDash([len*q,1e4])}
 for(let j=a.length-2;j>0;j--){let s=a[j];if(s.hd||s.ty==='tm')continue
 c.save();c.globalAlpha*=value(s.o,f,100)/100
 if(s.ty==='fl'||s.ty==='gf'){c.fillStyle=paintStyle(s,f);c.fill()}
 else{c.strokeStyle=paintStyle(s,f);c.lineWidth=value(s.w,f);c.lineCap=['','butt','round','square'][s.lc||1];c.lineJoin=['','miter','round','bevel'][s.lj||1];c.stroke()}
 c.restore()}
 }
 c.restore()
}
// A cubic lies inside its control hull. Subdivide twice for a tight,
// conservative bound even when the animated back rim extends past the front.
function inkRadius(g,f,parent){
 if(g.hd)return 0
 const a=g.it,m=parent.multiply(matrix(a.at(-1),f))
 if(a[0].ty==='gr')return Math.max(...a.slice(0,-1).map(child=>inkRadius(child,f,m)))
 const path=value(a[0].ks,f),{v,i,o}=path
 let r2=0,stroke=0
 for(let style of a)if(!style.hd&&(style.ty==='st'||style.ty==='gs'))stroke=Math.max(stroke,value(style.w,f)/2)
 function point(j,d){
 let x=v[j][0]+(d?d[j][0]:0),y=v[j][1]+(d?d[j][1]:0)
 return [m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]}
 const mid=(p,q)=>[(p[0]+q[0])/2,(p[1]+q[1])/2]
 function hull(a,b,c,d,n){
 if(!n){for(let [x,y] of [a,b,c,d])r2=Math.max(r2,x*x+y*y);return}
 const u=mid(a,b),w=mid(b,c),z=mid(c,d),l=mid(u,w),r=mid(w,z),h=mid(l,r)
 hull(a,u,l,h,n-1);hull(h,r,z,d,n-1)}
 for(let j=0;j<v.length-(path.c?0:1);j++){
 let k=(j+1)%v.length;hull(point(j),point(j,o),point(k,i),point(k),2)}
 return Math.sqrt(r2)+stroke*norm(m)*1.1
}
function parts(d,Y){
 const hand=d.layers[0],head=d.layers.find(l=>l.nm==='HEAD'),[palm,board]=Y?hand.shapes:hand.shapes[0].it
 const pieces=board.it,base=new DOMMatrix().scaleSelf(1/169).translateSelf(-198,-288)
 const cache=[]
 function pose(f){
 if(cache[f])return cache[f]
 let H=base.multiply(matrix(hand.ks,f));if(!Y)H.multiplySelf(matrix(hand.shapes[0].it.at(-1),f))
 let B=H.multiply(matrix(pieces.at(-1),f)),disc=pieces[2].it
 let [r,b,l,t]=value(disc[0].ks,f).v,ax=(r[0]-l[0])/2,ay=(r[1]-l[1])/2,bx=(b[0]-t[0])/2,by=(b[1]-t[1])/2
 let A=matrix(disc.at(-1),f).multiply(new DOMMatrix([ax,ay,bx,by,(l[0]+r[0])/2,(l[1]+r[1])/2]))
 // Undo the constant path parameterization angle, retaining deformation.
 A.rotateSelf(Y?-.268:8.8)
 let center=base.multiply(layerMatrix(d,head,f)).multiply(matrix(head.shapes[0].it.at(-1),f))
 let inv=A.inverse(),rim=0
 for(let index of (Y?[0,1,2,4]:[0,1,2]))rim=Math.max(rim,inkRadius(pieces[index],f,inv))
 const [px,py]=value(palm.it.at(-1).p,f)
 const grip=inkRadius(palm,f,new DOMMatrix().translate(-px,-py))
 const stick=inkRadius(pieces[3],f,new DOMMatrix().translate(3,-105))
 return cache[f]={H,B,A,center,rim,grip,stick}
 }
 const face=obj(t=>{let f=frameAt(t),poseData=pose(f),{center}=poseData
 if(poseData.faceRadius===undefined){
 let M=new DOMMatrix().translate(-center.e,-center.f).multiply(base),radius=0
 for(let l of d.layers.slice(1)){
 if(l.ty!==4||f<l.ip||f>=l.op||l.hd)continue
 let T=M.multiply(layerMatrix(d,l,f))
 for(let g of l.shapes)radius=Math.max(radius,inkRadius(g,f,T))}
 poseData.faceRadius=radius}
 shape(()=>{for(let j=d.layers.length-1;j>0;j--){
 let l=d.layers[j];if(l.ty!==4||f<l.ip||f>=l.op||l.hd)continue
 c.save();apply(base);apply(layerMatrix(d,l,f));c.globalAlpha*=value(l.ks.o,f,100)/100
 for(let k=l.shapes.length-1;k>=0;k--)group(l.shapes[k],f)
 c.restore()}},center.e,center.f,poseData.faceRadius)})
 face.anchor=t=>pose(frameAt(t)).center
 function panel(child){return obj(t=>{let f=frameAt(t),{A,rim}=pose(f)
 shape(()=>{c.save();apply(A.inverse());if(Y)group(pieces[4],f);group(pieces[2],f);group(pieces[1],f);if(!child)group(pieces[0],f);c.restore()},0,0,rim)
 if(child){c.scale(.787,.787);if(child.anchor){let m=child.anchor(t);c.translate(-m.e,-m.f)}draw(child,t)}
 },child)}
 function arm(sign){return obj(t=>{let f=frameAt(t),{H,B,A,stick,grip}=pose(f)
 c.save();apply(B)
 shape(()=>group(pieces[3],f),-3,105,stick)
 apply(A);draw(sign,t);c.restore()
 c.save();apply(H);let [x,y]=value(palm.it.at(-1).p,f);shape(()=>group(palm,f),x,y,grip);c.restore()
 },sign)}
 return {face,arm,panel}
}

const obj=(draw,...children)=>({draw,children}),isF=x=>typeof x==='function',hole=Symbol(),num=x=>!Number.isFinite(x)?fail('Expected a finite number. Check your arguments.'):Math.abs(x)>=1e7?fail('Number out of range. Use a magnitude below 10000000.'):x,val=(x,t)=>num(isF(x)?x(t):x)
// Build a frame-local display list. Split at shared graph nodes only.
const LIMIT=10000, PIXELS=128*1024*1024/4
let memo,current,post,depth,recording
const norm=m=>(Math.hypot(m.a+m.d,m.b-m.c)+Math.hypot(m.a-m.d,m.b+m.c))/2
function graph(root){
 const seen=new Set(),todo=[root]
 while(todo.length){let o=todo.pop();if(!o?.draw)continue
 if(seen.has(o)){o.shared=true;continue}
 seen.add(o);for(let x of o.children)todo.push(x)}
 return root
}
function empty(){return {l:Infinity,u:Infinity,r:-Infinity,b:-Infinity,radius:0,ops:[],uses:0,scale:0}}
function expand(l,u,r,b,radius){
 let a=current
 a.l=Math.min(a.l,l);a.u=Math.min(a.u,u);a.r=Math.max(a.r,r);a.b=Math.max(a.b,b);a.radius=Math.max(a.radius,radius)
}
function shape(fn,x=0,y=0,r=1.06){
 let m=c.getTransform(),X=m.a*x+m.c*y+m.e,Y=m.b*x+m.d*y+m.f,R=r*norm(m)
 expand(X-R,Y-R,X+R,Y+R,Math.hypot(X,Y)+R)
 if(recording)current.ops.push({m,fn})
}
function segment(o,t){
 let prev=current,a=current=empty();c.save();c.resetTransform()
 try{o.draw(t)}finally{c.restore();current=prev}
 if(recording)post.push(a)
 return a
}
function draw(o,t){
 if(--budget<0)fail('Frame exceeds 10000 node visits. Reduce branches or time offsets.')
 if(!o?.draw)fail('Expected a sticker. Check for missing function arguments.')
 const m=c.getTransform(),s=norm(m)
 if(s<.0001)return
 if(!Number.isFinite(s+t)||s>1e5||Math.abs(m.e)+Math.abs(m.f)>1e6)fail('Transform or time out of range. Check scale, period and offsets.')
 if(++depth>2048)fail('Exceeded 2048 internal levels. Reduce nesting.')
 try{
 if(!o.shared){c.save();try{o.draw(t)}finally{c.restore()}return}
 let map=memo.get(o);if(!map)memo.set(o,map=new Map())
 let a=map.get(t);if(!a){a=segment(o,t);map.set(t,a)}
 if(a.l===Infinity)return
 let x=(a.l+a.r)/2,y=(a.u+a.b)/2,w=(a.r-a.l)/2,h=(a.b-a.u)/2
 let X=m.a*x+m.c*y+m.e,Y=m.b*x+m.d*y+m.f,W=Math.abs(m.a)*w+Math.abs(m.c)*h,H=Math.abs(m.b)*w+Math.abs(m.d)*h,R=s*a.radius
 expand(Math.max(X-W,m.e-R),Math.max(Y-H,m.f-R),Math.min(X+W,m.e+R),Math.min(Y+H,m.f+R),Math.hypot(m.e,m.f)+R)
 if(recording){a.uses++;current.ops.push({m,a,s})}
 }finally{depth--}
}
function plan(o,t,paint){
 budget=LIMIT;fuel=50000;depth=0;memo=new Map();post=[];recording=paint
 let root=segment(o,t);memo=null;return root
}
// Canvases are pooled by size, but their pixels expire every frame.
const pool=[]
let allocated=0,stamp=0
function acquire(w,h){
 let a=pool.find(x=>x.stamp!==stamp&&x.width===w&&x.height===h)
 if(!a){
 while(allocated+w*h>PIXELS||pool.length>=256){
 let i=pool.findIndex(x=>x.stamp!==stamp);if(i<0)return null
 let old=pool.splice(i,1)[0];allocated-=old.width*old.height;old.width=0}
 a=document.createElement('canvas');a.width=w;a.height=h;allocated+=w*h;pool.push(a)}
 a.stamp=stamp;return a
}
function replay(a){
 for(let op of a.ops){
 if(--budget<0)fail('Frame exceeds 10000 draw operations. Enable caching or reduce layers.')
 c.save()
 try{apply(op.m)
 if(op.fn)op.fn()
 else{let b=op.a
 if(norm(c.getTransform())*b.radius<.25)continue
 if(b.tile)c.drawImage(b.tile,b.x,b.y,b.tile.width/b.k,b.tile.height/b.k)
 else replay(b)}
 }finally{c.restore()}
 }}
function raster(root,k,quality){
 stamp++;root.scale=k
 for(let i=post.length-1;i>=0;i--){
 let a=post[i];for(let op of a.ops)if(op.a)op.a.scale=Math.max(op.a.scale,a.scale*op.s)}
 budget=LIMIT
 if(quality)for(let a of post){
 if(a.uses<2||a.scale*a.radius<.25)continue
 let w=a.r-a.l,h=a.b-a.u
 let q=Math.min(quality*a.scale,2040/Math.max(w,h,.001))
 if(!q)continue
 let tile=acquire(Math.ceil((w*q+8)/32)*32,Math.ceil((h*q+8)/32)*32)
 if(!tile)continue
 let prev=c;c=tile.getContext('2d',{willReadFrequently:true})
 try{a.k=q;a.x=a.l-4/q;a.y=a.u-4/q
 c.resetTransform();c.clearRect(0,0,tile.width,tile.height);c.lineJoin=c.lineCap='round'
 c.setTransform(q,0,0,q,-a.x*q,-a.y*q);replay(a);a.tile=tile
 }finally{c=prev}}
 replay(root)
}

function curry(k,f,a=[]){return (...args)=>{
 if(--fuel<0)fail('Too many function calls. Reduce repetition.')
 let b=a.map(x=>x===hole&&args.length?args.shift():x).concat(args)
 if(b.length>k)fail('Too many arguments for this function.')
 return b.length<k||b.includes(hole)?curry(k,f,b):f(...b)}}
let fuel
function chain(f,g){
 if(!isF(f)||!isF(g))fail("Both sides of '.' must be functions. Try (y . n)(yes).")
 return x=>{if(--fuel<0)fail('Too many function calls. Reduce the repetition count.');return f(g(x))}}
function api(){
 let e=Object.create(null)
 const overlay=(...os)=>Object.assign(obj(t=>os.forEach(o=>draw(o,t)),...os),{anchor:os[0]?.anchor})
 Object.assign(e,{pi:Math.PI,_:hole,sin:Math.sin,cos:Math.cos,abs:Math.abs,overlay,
 combine:curry(3,(f,h,s)=>overlay(f,isF(h)?h(s):fail('combine expects an arm as its second argument. Try yhand.'))),
 compose:curry(3,(f,g,x)=>chain(f,g)(x)),repeat:curry(3,(f,k,x)=>{if(!Number.isInteger(k)||k<0||k>256)fail('repeat expects an integer from 0 to 256.');if(!isF(f))fail("repeat expects a function first. Try repeat(y, 3)(no).");while(k--)x=f(x);return x})})
 for(let p of ['y','n']){
 let Y=p==='y',part=parts(original[Y?0:1],Y),f=e[p+'face']=part.face,h=e[p+'hand']=part.arm,ringed=e[p+'ring']=part.panel,sign=e[p+'sign']=part.panel()
 e[Y?'yes':'no']=overlay(f,h(sign))
 e[p]=(...xs)=>xs.length>1?fail('Expected at most one sticker inside the sign.'):xs[0]?.draw?e.combine(f,h,ringed(xs[0])):fail(Y?'y requires a sticker. Use yes or y(no).':'n requires a sticker. Use no or n(yes).')
 }
 function tr(k,fn){return curry(k,(x,...a)=>isF(x)?s=>tr(k,fn)(x(s),...a):obj(t=>draw(x,fn(t,...a.map(i=>val(i,t)))??t),x))}
 e.rotate=e.orbit=tr(2,(t,a)=>c.rotate(a));e.spin=tr(2,(t,d)=>c.rotate(num(tau*t/d)))
 e.scale=tr(2,(t,k)=>c.scale(k,k));e.move=tr(3,(t,x,y)=>c.translate(x,y))
 e.mirror=tr(1,()=>c.scale(-1,1));e.flip=tr(1,()=>c.scale(1,-1));e.halfturn=e.invert=tr(1,()=>c.rotate(Math.PI))
 e.speed=tr(2,(t,k)=>t*k);e.freeze=tr(2,(t,k)=>k);e.reverse=tr(1,t=>-t)
 let delay=tr(2,(t,d)=>t-d);e.delay=(...a)=>a.length===1&&typeof a[0]==='number'?delay(hole,a[0]):delay(...a)
 return e
}
// Each expression compiles to a closure over a restricted dictionary.
function compile(source){
 if(source.length>8000)fail('Script exceeds 8000 characters.')
 let env=api(),out,line=1;let pendingLine=1
 for(let raw of source.match(/[^;\n]*[;\n]|[^;\n]+$/g)||[]){
 line=pendingLine;if(raw.endsWith('\n'))pendingLine++;raw=raw.replace(/[;\n]$/,'');let s=raw.split('#')[0].trim();if(!s)continue
 try{
 let def=s.match(/^([a-zA-Z_]\w*)\s*(?:\(([\w,\s]*)\))?\s*=(?!>)/)
 if(def)s=s.slice(def[0].length)
 let a=s.match(/=>|[A-Za-z_]\w*|\d+\.?\d*|\.\d+|[^\s]/g)||[],i=0
 const eat=x=>a[i]===x&&++i,need=x=>eat(x)||fail('Expected "'+x+'". Check parentheses and commas.')
 function expr(min=0){
 let z=a[i++],f
 if(!z)fail('Missing expression. Check for a trailing operator or an unclosed call.')
 if(z==='('){f=expr();need(')')}
 else if(z==='-'||z==='+'){let u=expr(3);f=g=>num(u(g))*(z==='-'?-1:1)}
 else if(/^[.\d]/.test(z))f=()=>num(+z)
 else if(/^\w/.test(z)){
 if(eat('=>')){let body=expr(),ln=line;return g=>v=>{try{return body(Object.assign(Object.create(g),{[z]:v}))}catch(err){if(!err.sourceLine)err.sourceLine=ln;throw err}}}
 f=g=>z in g?g[z]:fail('Unknown name "'+z+'". Check spelling or define it first.')
 }else fail('Unexpected "'+z+'". Expected a name, number or expression.')
 while(eat('(')){
 let args=[],fn=f
 if(!eat(')')){do{args.push(expr())}while(eat(','));need(')')}
 let sourceLine=line;f=g=>{try{let h=fn(g);if(!isF(h))fail('Only functions can be called. Try y(no) or use yes without parentheses.');return h(...args.map(u=>u(g)))}catch(err){if(!err.sourceLine)err.sourceLine=sourceLine;throw err}}
 }
 while(true){let op=a[i],p=op==='.'?3:op==='+'||op==='-'?1:op==='*'||op==='/'?2:0;if(p<=min)break
 i++;let l=f,r=expr(op==='.'?p-1:p);if(op==='.'){f=g=>chain(l(g),r(g));continue}f=g=>{let x=num(l(g)),y=num(r(g));if(op==='/'&&y===0)fail('Division by zero. Check the denominator.');return num(op==='+'?x+y:op==='-'?x-y:op==='*'?x*y:x/y)}}
 return f}
 let fn=expr();if(i<a.length)fail(a[i]===')'?'Unexpected closing parenthesis.':'Unexpected token "'+a[i]+'". Check commas and operators.')
 let scope=env
 if(def&&def[2]!==undefined){let names=def[2].split(',').map(x=>x.trim()).filter(Boolean)
 out=curry(names.length,(...xs)=>{let g=Object.create(scope);names.forEach((k,i)=>g[k]=xs[i]);return fn(g)})}
 else out=fn(scope)
 if(def){env=Object.create(scope);env[def[1]]=out}
 }catch(e){fail('Line '+(e.sourceLine||line)+' — '+e.message)}
 }if(out===undefined)fail('Enter a script to start. Try y(no).');if(!out?.draw)fail('Line '+line+' — End with a sticker. If you defined a function, call it on the last line.');return out}
let art,view,time=0,last=0,old=src.value,ok=false
const period=()=>+$('period').value
function render(canvas,o,v,t,bg,quality=canvas===cv?1.18:2){
 c=canvas.getContext('2d',{willReadFrequently:true});c.resetTransform();let w=canvas.width
 c.clearRect(0,0,w,w);if(bg){c.fillStyle=bg;c.fillRect(0,0,w,w)}
 c.lineJoin=c.lineCap='round'
 let k=w*.925/Math.max(v[2]-v[0],v[3]-v[1],.01)
 c.translate(w/2,w/2);c.scale(k,k);c.translate(-(v[2]+v[0])/2,-(v[3]+v[1])/2)
 let root=plan(o,t,true);raster(root,k,quality)}
function problem(e){
 if(e.sourceLine)e.message='Line '+e.sourceLine+' — '+e.message;
 ok=false;lastError=e instanceof RangeError?'Expression too deep. Reduce nesting.':e.message
 $('msg').className='status error';describe()
 $('png').disabled=$('gif').disabled=apngButton.disabled=true
}
function updateLines(){let n=src.value.split('\n').length;$('lines').textContent=Array.from({length:n},(_,i)=>i+1).join('\n');$('lines').scrollTop=src.scrollTop}
src.onscroll=()=>$('lines').scrollTop=src.scrollTop
function update(){updateLines();
 try{fuel=50000;let o=graph(compile(src.value))
 c=cv.getContext('2d',{willReadFrequently:true});c.resetTransform();box=[Infinity,Infinity,-Infinity,-Infinity]
 let rate=+$('rate').value
 for(let i=0;i<period()*rate;i++){let a=plan(o,i/rate,false)
 box[0]=Math.min(box[0],a.l);box[1]=Math.min(box[1],a.u);box[2]=Math.max(box[2],a.r);box[3]=Math.max(box[3],a.b)}
 if(!isFinite(box[0]))fail('Nothing visible. Check the scale or add a sticker.')
 view=box;art=o;box=null;ok=true;$('msg').textContent='Ready';$('msg').className='status';describe();$('png').disabled=false;$('gif').disabled=busy;apngButton.disabled=exporting;paint()
 }catch(e){box=null;cv.width=cv.width;problem(e)}
}
function paint(){if(ok)try{render(cv,art,view,time,'')}catch(e){problem(e)}}
function frame(now){if(now-last>=13){time=(time+(last?(now-last)/1000:0))%period();last=now;paint()}requestAnimationFrame(frame)}
let editTimer
function setCode(s){clearTimeout(editTimer);src.value=old=s;update()}
src.oninput=()=>{updateLines();clearTimeout(editTimer);editTimer=setTimeout(()=>setCode(src.value),140)}
src.onchange=()=>{if(old!==src.value)setCode(src.value)}
$('period').onchange=()=>{time=0;update()}
function save(blob,ext){let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='yesno.'+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}
$('save').onclick=()=>save(new Blob([src.value]),'txt')
$('openBtn').onclick=()=>$('file').click()
$('file').onchange=async e=>{let f=e.target.files[0];if(f&&f.size<32000)setCode(await f.text());else alert(tr('请选择小于 32 KB 的脚本。','Choose a script smaller than 32 KB.'));e.target.value=''}
function surface(){let a=document.createElement('canvas');a.width=a.height=+$('size').value;return a}
$('png').onclick=()=>{try{let a=surface();render(a,art,view,time,'',+$('quality').value);a.toBlob(b=>save(b,'png'))}catch(e){alert(translateError(e.message))}}
// GIF89a with a shared adaptive palette and 12-bit LZW.
function encoder(w,fps,first){
 let chunks=[],bytes=[],put=(...xs)=>bytes.push(...xs),word=x=>put(x&255,x>>8),flush=()=>{chunks.push(Uint8Array.from(bytes));bytes=[]}
 const key=(r,g,b)=>(r>>3)*1024+(g>>3)*32+(b>>3),cache=new Uint8Array(32768),hist=new Uint32Array(32768)
 for(let i=0;i<first.length;i+=4)if(first[i+3]>=128)hist[key(first[i],first[i+1],first[i+2])]++
 let colors=[[0,0,0],[255,111,100],[196,57,17],[151,51,14],[255,243,191],[167,99,44],[255,255,255],[25,45,41],[81,182,39],[255,53,21],[19,133,8],[191,39,14],[145,68,15]]
 for(let j of Array.from(hist.keys()).sort((a,b)=>hist[b]-hist[a])){
 if(!hist[j]||colors.length>=256)break
 colors.push([(j>>10)*8+4,((j>>5)&31)*8+4,(j&31)*8+4])}
 put(...new TextEncoder().encode('GIF89a'));word(w);word(w);put(247,0,0)
 for(let j=0;j<256;j++)put(...(colors[j]||colors[0]))
 put(33,255,11,...new TextEncoder().encode('NETSCAPE2.0'),3,1,0,0,0)
 function index(d,i){if(d[i+3]<128)return 0
 let r=d[i],g=d[i+1],b=d[i+2],k=key(r,g,b)
 if(cache[k])return cache[k]
 let best=Infinity,m=1
 for(let j=1;j<colors.length;j++){let a=colors[j],dist=(a[0]-r)**2+(a[1]-g)**2+(a[2]-b)**2;if(dist<best){best=dist;m=j}}
 return cache[k]=m}
 return {add(d){
 put(33,249,4,9,100/fps,0,0,0,44,0,0,0,0);word(w);word(w);put(0,8)
 let dict=new Map(),next=258,width=9,bits=0,n=0,block=[]
 function emit(x){bits|=x<<n;n+=width;while(n>=8){block.push(bits&255);bits>>>=8;n-=8;if(block.length===255){put(255,...block);block=[]}}}
 emit(256);let prev=index(d,0)
 for(let i=4;i<d.length;i+=4){let x=index(d,i),k=prev*256+x,v=dict.get(k)
 if(v!==undefined){prev=v;continue}
 emit(prev);if(next===1<<width&&width<12)width++
 if(next<4096)dict.set(k,next++);else{emit(256);dict.clear();next=258;width=9}
 prev=x}
 emit(prev);if(next===1<<width&&width<12)width++;emit(257);if(n)block.push(bits&255);if(block.length)put(block.length,...block);put(0);flush()
 },finish(){put(59);flush();return new Blob(chunks,{type:'image/gif'})}}
}
let busy=false
$('gif').onclick=async()=>{
 let b=$('gif'),title=b.textContent,a=surface(),r=+$('fps').value,count=period()*r,o=art,v=view,bg='',quality=+$('quality').value,enc
 busy=b.disabled=true
 try{for(let i=0;i<count;i++){render(a,o,v,i/r,bg,quality);let d=c.getImageData(0,0,a.width,a.width).data
 enc??=encoder(a.width,r,d);enc.add(d);b.textContent=tr('生成中 ','Rendering ')+(i+1)+' / '+count;await new Promise(f=>setTimeout(f,0))}
 save(enc.finish(),'gif')}catch(e){alert(translateError(e.message))}finally{busy=false;b.disabled=!ok;b.textContent=tr("导出 GIF","Export GIF")}}
let exporting=false
const apngButton=document.createElement('button')
apngButton.textContent=tr('导出 APNG','Export APNG')
$('rate').onchange=update
apngButton.title='Full color with transparency at 60 or 120 fps.'
$('gif').before(apngButton)
async function exportAnimation(){
 if(!ok||apngButton.disabled)return
 const a=surface(),o=art,v=view,bg='',w=a.width,rate=+$('rate').value,quality=+$('quality').value,n=period()*rate,parts=[],buf=new Uint8Array((w*4+1)*w)
 const u32=x=>[x>>>24,x>>>16&255,x>>>8&255,x&255],crcTable=Uint32Array.from({length:256},(_,x)=>{for(let j=0;j<8;j++)x=x&1?(x>>>1)^0xedb88320:x>>>1;return x})
 function chunk(key,...blocks){
 let crc=-1,len=0,tag=new TextEncoder().encode(key)
 for(let block of [tag,...blocks]){len+=block.length;for(let b of block)crc=(crc>>>8)^crcTable[(crc^b)&255]}
 parts.push(new Uint8Array(u32(len-4)),tag,...blocks,new Uint8Array(u32(~crc)))}
 parts.push(Uint8Array.of(137,80,78,71,13,10,26,10))
 const dims=[...u32(w),...u32(w)]
 chunk('IHDR',Uint8Array.of(...dims,8,6,0,0,0));chunk('acTL',Uint8Array.of(...u32(n),0,0,0,0))
 let seq=0
 exporting=apngButton.disabled=true
 try{
 for(let i=0;i<n;i++){
 render(a,o,v,i/rate,bg,quality)
 let raw=c.getImageData(0,0,w,w).data
 for(let y=0;y<w;y++){let start=y*w*4,off=start+y;buf[off]=1
 for(let j=0;j<w*4;j++)buf[off+1+j]=raw[start+j]-(j<4?0:raw[start+j-4])}
 let zip=new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new CompressionStream('deflate'))).arrayBuffer())
 chunk('fcTL',Uint8Array.of(...u32(seq++),...dims,...u32(0),...u32(0),0,1,0,rate,0,0))
 if(!i)chunk('IDAT',zip);else chunk('fdAT',new Uint8Array(u32(seq++)),zip)
 apngButton.textContent='APNG '+(i+1)+' / '+n
 }
 chunk('IEND');save(new Blob(parts,{type:'image/png'}),'apng')
 }catch(e){alert(translateError(e.message))}finally{exporting=false;apngButton.disabled=!ok;apngButton.textContent=tr('导出 APNG','Export APNG')}
}
apngButton.onclick=exportAnimation
function describe(){
 $('msg').textContent=ok?tr('就绪','Ready'):translateError(lastError)
 $('loop').textContent=ok?period()+tr(' 秒循环',' s loop'):tr('脚本有误','Invalid script')
}
function language(){
 document.documentElement.lang=zh?'zh-CN':'en'
 $('lang').textContent=tr('English','中文')
 const q=s=>document.querySelector(s)
 for(let [selector,cn,en] of [
 ['#save','保存脚本','Save script'],['#openBtn','打开脚本','Open script'],['#copyCode','复制','Copy'],
 ['.editor .bar','脚本','Script'],['.stage section:nth-child(2) .bar','预览','Preview'],
 ['#exportLabel','导出设置','Export settings'],['#docs>summary','使用手册','Language manual'],['#examplesList>summary','模板','Templates'],
 ['.intro p','可复制完整手册交给大语言模型生成脚本。点击章节标题展开或收起。','Copy the full manual into an LLM to generate scripts. Click a chapter to expand or collapse it.'],
 ['#copyManual','复制完整手册','Copy manual'],['#png','当前帧 PNG','PNG snapshot'],
 ['label:has(#size)','尺寸','Size'],['label:has(#period)','循环时长','Loop length'],['label:has(#quality)','渲染方式','Rendering'],
 ['#quality option:first-child','高清缓存','High quality cache'],['#quality option:last-child','逐层矢量重绘','Vector redraw']]){
 let node=q(selector);clearTimeout(node.timer);delete node.dataset.label;node.firstChild.nodeValue=tr(cn,en)}
 src.setAttribute('aria-label',tr('脚本编辑器','Script editor'));cv.setAttribute('aria-label',tr('表情动画预览','Animated sticker preview'))
 for(let o of $('period').options)o.textContent=o.value+tr(' 秒',' s')
 if(!busy)$('gif').textContent=tr('导出 GIF','Export GIF')
 if(!exporting)apngButton.textContent=tr('导出 APNG','Export APNG')
 apngButton.title=tr('完整保留颜色和透明度，支持 60 或 120 帧/秒。','Full color with transparency at 60 or 120 fps.')
 let opened=Array.from($('manual').children,d=>d.open)
 $('manual').replaceChildren();$('templates').replaceChildren()
 manual=tr('YES/NO 表情脚本使用手册\n','YES/NO sticker scripting language\n')
 Object.entries(zh?cnReference:reference).forEach(([title,entries],i)=>{
 let chapter=make($('manual'),'details','');chapter.open=!!opened[i]
 make(chapter,'summary',title);manual+='\n## '+title+'\n'
 for(let key of Object.keys(entries).sort((a,b)=>a.localeCompare(b,zh?'zh-CN':'en'))){
 let d=make(chapter,'div','');d.className='entry';make(d,'code',key)
 make(d,'div',entries[key]).style.whiteSpace='pre-line'
 manual+=key+' — '+entries[key]+'\n'}})
 $('copyManual').onclick=()=>copyText($('copyManual'),manual)
 $('copyCode').onclick=()=>copyText($('copyCode'),src.value)
 Object.values(samples).forEach((s,j)=>{
 let a=make($('templates'),'article',''),r=make(a,'div','');r.className='row';make(r,'h3',tr(cnTitles,titles)[j])
 let b=make(r,'button',tr('复制','Copy'));b.className='push';b.onclick=()=>copyText(b,s);make(a,'pre',s)})
 describe()
}
$('lang').onclick=()=>{zh=!zh;language()}
function moveGif(){
 if($('exports').open)$('notice').before($('gif'))
 else $('quick').append($('gif'))
}
$('exports').ontoggle=moveGif
moveGif();language()


if (interactive) { update();requestAnimationFrame(frame) }
else return { setCode, apngButton, get ready() { return ok }, setSave(fn) { save = fn } }
}
