'use strict';
const $=q=>document.querySelector(q), key='nanchuan.fruit.v1';
const names=['橘子','香蕉','草莓','鲜果杯'], buy=[300,200,800], ref=[10,7,24,4];
const types=[0,1,2,3], sum=a=>a.reduce((n,x)=>n+x,0);
const yuan=c=>(c<0?'−':'')+'¥'+Number((Math.abs(c)/100).toFixed(2)), signed=c=>(c>0?'+':'')+yuan(c);
const time=t=>[Math.floor(t/60),t%60].map(x=>String(x).padStart(2,'0')).join(':');
const qty=(i,n)=>i===3?n+' 杯':n/2+' kg';
const icon=i=>'<svg viewBox="0 0 64 64" aria-hidden="true"><ellipse cx="31" cy="55" rx="25" ry="5" fill="#c484492c"/>'+
['<ellipse cx="31" cy="35" rx="25" ry="22" fill="#de631a"/><ellipse cx="29" cy="32" rx="22" ry="19" fill="#ff9b20"/><path fill="#ffcf55" d="M10 35Q10 19 30 17Q18 23 17 34Z"/><path fill="#387247" d="M31 18Q33 0 56 6Q49 21 31 18M32 18Q17 17 17 6Q29 6 32 18"/>',
'<path fill="#dfa02b" d="M39 9L51 8Q66 58 9 55L4 47Q46 38 39 9"/><path fill="#ffdc55" d="M40 11L47 9Q55 45 6 48Q42 29 40 11M51 19Q58 43 22 51Q48 41 51 19"/><path fill="#765331" d="M39 12L36 5L48 3L50 10M8 46L2 45L4 53L10 51"/>',
'<path fill="#dc4f3e" d="M10 30C6 6 61 8 54 32Q32 85 10 30"/><path fill="#488451" d="M29 14L18 2L36 10L50 5L44 15L58 22L35 19L24 27L25 18L7 19Z"/><path stroke="#ffdfa3" stroke-width="3" stroke-dasharray="3 6" d="M16 31H48M21 39H45M27 47H39"/>',
'<path fill="#89b3a7" d="M10 18H54L47 55H17Z"/><path fill="#ffa238" d="M15 23H50L44 50H21Z"/><circle fill="#f45339" cx="26" cy="17" r="11"/><circle fill="#ffd44c" cx="42" cy="16" r="10"/><path stroke="#faf8d9" stroke-width="6" d="M7 21H57M21 29L24 46"/>'][i]+'</svg>';
const btn=(a,label,cls='',off=false)=>`<button data-a="${a}" class="${cls}" ${off?'disabled':''}>${label}</button>`;
const main=(a,l,off)=>btn(a,l,'main wide',off), back=(a,l)=>btn(a,l,'ghost wide');
const line=(x,y)=>`<div class="bill"><span>${x}</span><b>${y}</b></div>`;
const note=x=>`<p class="note">${x}</p>`, tip=(x,w=false)=>`<div class="tip ${w?'warn':''}">${x}</div>`;
const title=(x,y)=>`<b class="kicker">${x}</b><h1>${y}</h1>`;
const group=(...xs)=>'<div class="actions">'+xs.join('')+'</div>';
const item=(i,d,r)=>`<div class="item">${icon(i)}<div class="fill"><b>${names[i]}</b><small>${d}</small></div>${r}</div>`;
const step=(a,i,n,max,min=0,price=false)=>`<div class="step">${btn(a+' '+i+' -1','−','',n<=min)}${price?'<input type="number" min="1" max="99" aria-label="'+names[i]+'售价" data-i="'+i+'" value="'+n+'">':'<b>'+n+'</b>'}${btn(a+' '+i+' 1','＋','',n>=max)}</div>`;
let s, saved=true;
function fresh(start=8000,day=1,cash=start,stock=[],fans=0){
  return {start,day,cash,opening:cash,capital:sum(stock.map(x=>x.cost)),stock,fans,
    stage:'street',t:960,cart:[0,0,0],crate:false,inspect:false,deal:0,ask:false,orders:0,
    prices:[...ref],log:[],round:0,index:0,cold:[],sold:0,gain:0,loss:0,info:'',work:false};
}
try{s=JSON.parse(localStorage.getItem(key))||fresh()}catch{s=fresh();saved=false}
const units=i=>s.stock.filter(x=>x.i===i), count=i=>units(i).length;
const value=()=>sum(s.stock.map(x=>x.cost)), profit=()=>s.cash-s.opening+value()-s.capital;
const tags=()=>types.filter(count).map(i=>`<span class="tag">${icon(i)}${names[i]} ${qty(i,count(i))}</span>`).join('');
const inventory=()=>'<div class="tags">'+(tags()||'<small>没有存货</small>')+'</div>';
function record(what,c){
  s.cash+=c;if(c>0)s.gain+=c;
  s.log.unshift([time(s.t),what,c]);
}
// One raw unit is 500 g. Packaging and delivery are included in carrying cost.
function add(i,n,cost,life){
  for(let j=0;j<n;j++)s.stock.push({i,cost,life});
  s.stock.sort((a,b)=>a.life-b.life);
}
function take(i,n,firm=false){
  const batch=units(i).filter(x=>!firm||x.life>1440).slice(0,n);
  if(batch.length<n)throw Error('库存不足');
  s.stock=s.stock.filter(x=>!batch.includes(x));
  return batch;
}
function advance(minutes,night=false){
  const spaces=12;
  const fridge=night?s.cold.flatMap(i=>units(i)).slice(0,spaces):[];
  s.t+=minutes;
  for(const x of s.stock)x.life-=minutes*(fridge.includes(x) ? .5 : 1);
  const lost=s.stock.filter(x=>x.life<=0);
  if(lost.length){
    s.loss+=sum(lost.map(x=>x.cost));
    s.stock=s.stock.filter(x=>x.life>0);
    return types.map(i=>{const n=lost.filter(x=>x.i===i).length;return n?names[i]+qty(i,n):''}).filter(Boolean).join('、');
  }
}
const quote=()=>s.crate?(s.deal===1?5400:6000):sum(s.cart.map((n,i)=>n*buy[i]));
const stockOrder=()=>s.crate?24:s.cart[0];
const total=()=>s.crate?24:sum(s.cart);
const canBuy=()=>s.cash>=quote()&&stockOrder()>=2*s.orders&&total()+(s.stock.length)>0;
function pay(){
  if(!canBuy())return;
  advance(60);
  if(s.crate){
    record('整筐橘子（含运费 ¥12）',-quote());
    add(0,20,quote()/24,4100);add(0,4,quote()/24,680);
  }else{
    for(let i=0;i<3;i++)if(s.cart[i]){
      record(names[i]+' '+qty(i,s.cart[i]),-s.cart[i]*buy[i]);
      add(i,s.cart[i],buy[i],[4140,2370,1040][i]);
    }
  }
  s.stage=s.orders?'pickup':'prep';
}
function makeCups(){
  const batch=[...take(0,1),...take(1,1)];
  advance(10);record('四只杯子',-200);
  const cost=sum(batch.map(x=>x.cost))+200;
  for(let j=0;j<4;j++)add(3,1,Math.floor(cost/4)+(j<cost%4?1:0),Math.min(360,...batch.map(x=>x.life-10)));
  s.info='装好了四杯，去皮修整用掉 200 克。今晚卖不掉就得报损了。';
}
function receipt(){
  return line('今天实收',yuan(s.gain))+line('今天付出',yuan(s.opening+s.gain-s.cash))+line('现金变化',signed(s.cash-s.opening))+line('余货成本',yuan(value()))+(s.loss?line('其中报损',yuan(s.loss)):'')+line('今日利润',signed(profit()))+line('已用时间',(s.t-960)+' 分钟');
}
function book(){
  return title('第 '+s.day+' 天 · 口袋账本','今天的钱去哪了？')+receipt()+note('利润 = 现金变化 + 余货成本 − 昨天带来的货值 '+yuan(s.capital)+'。')+line('从开局累计利润',signed(s.cash+value()-s.start))+inventory()+'<hr>'+s.log.map(([t,w,c])=>line('<small>'+t+'</small>　'+w,signed(c))).join('')+back('close','合上账本');
}
function say(who,words,buttons=''){
  $('#speech').innerHTML='<strong>'+who+'</strong><p>'+words+'</p>'+buttons;
}
function bubble(msg){
  const pop=$('#pop');pop.className='';pop.textContent=msg;void pop.offsetWidth;pop.className='show';
}
function show(html){
  const d=$('dialog');d.innerHTML=html;if(!d.open)d.showModal();
}
function street(){
  say('北街 · 陈叔',s.info||(s.day===1?'小夏，今天没去上班啊？正好，南川里有人想带袋橘子回去。你顺路吗？':'又见面啦！昨晚生意怎么样？今天要拿点什么？'),
    group(btn('ask','问问住户','main'),btn('market','自己进货'),btn('jobs','帮陈叔干活')));
  $('#pins').innerHTML=[['ask','问问她',.33,.34],['market','看货',.60,.34],['cat','摸摸',.62,.69]].map(([a,l,x,y])=>`<button class="pin" data-a="${a}" data-x="${x}" data-y="${y}">${l}</button>`).join('');
  position();
  return '';
}
function position(){
  const w=$('#street').clientWidth,h=$('#street').clientHeight;
  const artH=w<=480&&h>w?Math.min(h,w*1.5):Math.max(h,w*941/1672);
  document.querySelectorAll('.pin').forEach(p=>{
    p.style.left=Math.max(49,Math.min(w-49,w/2+(p.dataset.x-.5)*artH*1672/941))+'px';
    p.style.top=(h-artH)*(w<=480&&h>w?.42:.5)+p.dataset.y*artH+'px';
  });
}
addEventListener('resize',position);
const offers=()=>s.day===1?4:Math.min(8,1+(s.day*3)%4+s.fans);
function ask(){
  say('带孩子的林姐','我住三栋。你要是能把橘子带到楼下，我在邻居群里帮你问问。大家下班就能拿。');
  return title('南川里 · 楼下自提','先问问谁想买')+tip(offers()+' 户想要耐放的橘子，每户 1 kg，愿意出 10 元。'+(s.fans?'有 '+Math.min(s.fans,offers())+' 户是上回光顾过的。':''))+note('17 点后在门口交货，验收再付款，免摊费。选购时可以调整户数，付进货款时一起确认。')+
  main('reserve','按意向备货　'+Math.min(offers(),Math.floor(s.cash/600))+' 户',s.cash<600)+
  (s.cash>=300?btn('small','只接一小袋 · 垫 ¥3，收 ¥5','wide'):'')+btn('jobs','不垫钱，帮忙代送','wide')+back('street','再逛逛');
}
function inspectCrate(){
  const layers=['上层','中层','筐底'];
  const results=['掂了掂，果皮紧，捏着挺结实。','翻了几袋，有一颗带浅疤，摸着还硬。','压在底下的两颗一捏就陷。今晚得先卖这一层。'];
  const seen=s.seen||[];
  const rows=layers.map((l,j)=>btn('look '+j,'<span>'+l+'</span>'+icon(0).repeat(4),
      (seen.includes(j)?'chosen ':'')+(seen.includes(2)&&j===2?'bruise':''))).join('');
  const text=seen.length?layers[s.layer]+' · '+results[s.layer]:'陈叔把筐往前推了推。“翻吧，轻点儿啊。”';
  show(title('北街 · '+time(s.t),'翻哪一层？')+note('点一层抽看几颗，初次检查花 2 分钟。')+
      '<div class="crate">'+rows+'</div>'+tip(text)+main('close','回去看报价'));
}
function market(){
  const cost=quote(),left=s.cash-cost,rest=total()-s.orders*2+s.stock.length;
  say('北街 · 陈叔',s.info||(s.inspect?'底下几袋受了压，放不了多久。你要整筐拿，咱们可以再商量。':'散拿给你挑好的，半公斤起。要整筐我就叫车送过去，运费十二。'));
  let html=title('北街菜市场　/　17:00 收市','今天拿多少？');
  html+=s.ask?'<div class="line"><b>预订橘子 · '+offers()+' 户可接</b>'+step('order',0,s.orders,offers())+'</div>'+note('每户 1 kg，验收实收 ¥10。只从新货留袋。'):btn('ask','问问住户有没有预订 →','wide');
  html+=group(btn('loose','按袋拿',!s.crate?'on':''),btn('crate','整筐橘子',s.crate?'on':''));
  if(s.crate){
    html+=item(0,'12 kg · 货款 '+yuan(cost-1200)+' ＋ 运费 ¥12','<b>'+yuan(cost/12)+'/kg</b>')+
      tip(s.inspect?'翻开筐底，摸到几颗发软。其余还没检查。':'表层橘子颜色鲜亮，筐底还没看过。还价只能提一次。')+
      group(btn('inspect','翻看果筐'),btn('haggle','试着还到 ¥42','',!!s.deal))+
      (s.deal?note(s.deal===1?'陈叔同意减 6 元。':'陈叔摇了摇头，今天不降价。'):'');
  }else{
    html+=buy.map((p,i)=>item(i,yuan(p*2)+'/kg · 参考卖 '+yuan(ref[i]*100),step('cart',i,s.cart[i]/2,8-(sum(s.cart)-s.cart[i])/2))).join('')+
      note('每次加减 0.5 kg　·　背包 '+sum(s.cart)/2+' / 8 kg');
  }
  html+=line('进货合计　<b class="big">'+yuan(cost)+'</b>','付后 '+yuan(left));
  const problem=left<0?'钱不够，可以减量或去帮工。':stockOrder()<s.orders*2?'预订还差 '+(s.orders-stockOrder()/2)+' kg 橘子。':rest>0&&left+s.orders*1000<800?'交付后余额不够付 8 元摊费。可以少拿些。':rest>0?'现卖另付 ¥8 摊费。自提免摊费。':'刚好够交单。想摆摊的话，再加点货。';
  html+=note(problem)+(s.stock.length?inventory():'')+
  main('pay',(total()?'确认拿货':'带上余货')+'，去南川里 →',!canBuy())+back('street','先不买，回街上');
  return html;
}
function prep(){
  const soft=units(0).filter(x=>x.life<=1440).length;
  say('南川里 · 门房老周',s.info||(s.loss?'有些余货路上坏了，已经报损 '+yuan(s.loss)+'。':'交预订在这儿就行。要零卖的话，旁边小棚子带秤，一晚八块，八点收。'));
  const canCut=count(0)&&count(1)&&s.cash>=200&&units(0)[0].life>10&&units(1)[0].life>10&&s.t<=1090;
  return title('南川里　/　社区门口',s.stock.length?'支个摊，还是回家？':'货都交完了')+inventory()+
  (soft?tip('分拣发现 '+soft/2+' kg 橘子偏软，先卖给今晚吃的客人。',true):'')+
  (s.stock.length?'<div class="paper"><b>做一批鲜果杯</b>'+note('橘子、香蕉各半公斤，包材 ¥2。用 10 分钟做 4 杯，每杯 200 克，参考卖 ¥4。')+
  btn('cut','切果装杯 · ¥2','wide',!canCut)+'</div>'+
  (s.cash<800?tip('手头不够付摊费，今天可以先把货带回家。',true):'')+
  main('open','租摊开卖　−¥8',s.cash<800):'')+btn('finish','带着 '+yuan(s.cash)+' 回家','wide');
}
// Fixed orange traffic on day one. Other customers only stop for stocked categories.
const guests=[
 ['下班的会计','晚上还得加班，给我一袋能放两天的。',0,10,2,true],
 ['穿球衣的男孩','刚踢完球。有切好的水果吗？',3,5,1],
 ['赵老师','我明天去看外婆，想带一公斤结实的橘子。',0,11,2,true],
 ['推车的爸爸','孩子要吃香蕉，拿一斤就够了。',1,8,1],
 ['刚接完孩子的阿姨','我赶着回家做饭。有装好的橘子吗？',0,10,2,true],
 ['隔壁店员','今天发工资，买一小盒草莓犒劳自己。',2,26,1],
 ['放学的姐妹','我们一人一杯，能带走吗？',3,4,2],
 ['拎着菜的爷爷','想买一袋橘子，留到后天给小孙子吃。',0,10,2,true],
 ['夜跑的邻居','来一公斤香蕉，熟点没关系。',1,7,2],
 ['遛狗的小周','隔壁橘子八块一公斤，我还是想在你这儿买。',0,8,2],
 ['晚班护士','想带一杯上夜班，四块行吗？',3,4,1],
 ['散步的老两口','今晚就吃，软一点没事，便宜些就好。',0,8,2],
 ['买菜的大姐','我家孩子爱吃草莓，十块一斤卖不卖？',2,20,1],
 ['拿饭盒的保安','晚了，八块钱给我装一袋橘子吧。',0,8,2],
 ['骑车的小伙','回去打奶昔，还剩几根香蕉？',1,6,2]
];
function queue(){
  const ids=s.round?[7,8,9,10,11,12,13,14]:[0,1,2,3,4,5,6];
  if(s.day>1){
    if(s.day%3===2)ids.splice(1,2);
    if(s.day%3===0)ids.push(...(s.round?[11,8]:[4,5]));
  }
  s.queue=ids.filter(k=>count(guests[k][2])).map(k=>{
    const g=[...guests[k]];
    if(s.day>1&&![9,10,12,13].includes(k))g[3]+=((s.day+k)%3)-1;
    return g;
  });
  s.index=0;
}
function request(){
  const [who,words,i,budget,n,firm]=s.queue[s.index];
  const has=count(i),available=units(i).filter(x=>!firm||x.life>1440).length;
  const amount=Math.min(n,available);
  const cost=s.prices[i]*100*amount/(i===3?1:2);
  return {who,words,i,n,firm,amount,cost,has,accept:s.prices[i]<=budget};
}
function serve(skip=false){
  const {who,i,n,amount,cost,has,accept,firm}=request();
  let msg;
  if(skip)msg=who+'走远了。';
  else if(!amount)msg=has?'“这袋太软了，我想多放几天。”':'“卖完啦？我去隔壁看看。”';
  else if(!accept)msg='“这个价有点贵，我再转转。”';
  else{
    take(i,amount,firm);s.sold++;
    record(who+' · '+names[i]+qty(i,amount),cost);
    msg=who+'拿走了'+qty(i,amount)+names[i]+'，收款 '+yuan(cost)+'。';
    if(s.fans<4&&i===0){s.fans++;msg+=' “下回有货叫我。”'}
  }
  s.index++;
  s.info=msg;
  s.events.unshift(msg);
  const end= s.round?1140:1080;
  advance(Math.max(0,Math.floor((end-s.t)/(s.queue.length-s.index+1))));
  if(s.index===s.queue.length||!s.stock.length){
    s.stage='break';
    advance(Math.max(0,end-s.t));
  }
}
function priceList(){
  return types.filter(count).map(i=>item(i,'余 '+qty(i,count(i))+' · 元/'+(i===3?'杯':'kg'),step('price',i,s.prices[i],99,1,true))).join('');
}
function beginRound(){
  s.stage='sell';s.events=[];s.info='';queue();
  if(!s.queue.length){s.stage='break';advance(Math.max(0,(s.round?1140:1080)-s.t))}
}
function sell(){
  const {who,words,i,n,amount,cost,firm}=request();
  say(who,words);
  return title('南川里 · '+(s.round?'晚饭后':'下班时分')+'　/　已成交 '+s.sold+' 笔','有人停在摊前')+
  (s.info?tip('上一位 · '+s.info):'')+
  item(i,(firm?'要耐放 · ':'')+'想买 '+qty(i,n)+' · 元/'+(i===3?'杯':'kg'),step('price',i,s.prices[i],99,1,true))+
  note('剩 '+qty(i,count(i))+'　·　参考价 ¥'+ref[i]+'　·　改价后继续沿用')+
  (amount&&amount<n?note('只剩 '+qty(i,amount)+' 符合要求，试试少卖一点。'):'')+
  main('serve',amount?'报个价　'+qty(i,amount)+' / '+yuan(cost):'告诉对方没有合适的货')+
  group(btn('skip','让他先走'),btn('fast','按牌价卖完这拨'))+
  '<hr><div class="line"><b>我的摊位</b>'+btn('prices','改价牌','mini')+'</div>'+inventory()+line('今日实收',yuan(s.gain))+back('stop','提前收摊');
}
function pause(){
  const more=!s.round&&s.stock.length;
  say('摊前见闻',!s.stock.length?'最后一份也卖掉了。把秤还回去，今天就到这儿吧。':more?'便利店刚贴了特价，橘子八块一公斤。刚吃过饭的邻居陆续下楼了。':'巷子里安静下来，路灯亮了。收拾收拾，看看今天赚了多少。');
  return title('南川里 · '+time(s.t),!s.stock.length?'卖光了！':more?'要不要改个价？':'客人都走了')+
   (s.info?tip(s.info):'')+
   (s.events.length?'<details><summary>看看这拨客人的反应</summary>'+s.events.map(note).join('')+'</details>':'')+
   (more?priceList():inventory())+line('今日实收',yuan(s.gain))+
   (more?main('next','再卖一拨 · 到 19:00'):'')+btn('finish','收摊回家','wide'+(more?'':' main'));
}
function home(){
  const cold=s.cold.flatMap(i=>units(i)).slice(0,12);
  say('小夏的出租屋','今天收了 '+yuan(s.gain)+'，手里'+(s.cash>=s.opening?'多了 ':'少了 ')+yuan(Math.abs(s.cash-s.opening))+'。'+(s.stock.length?'明天再看看剩下的货。':'没剩货，今晚能歇一歇了。'));
  return title('第 '+s.day+' 天　/　收摊小记',profit()===0?'今天收支平衡':'今天'+(profit()>0?'赚了 ':'亏了 ')+Math.abs(profit())/100+' 元')+
  receipt()+note('利润还要算上存货变化。点右上角的钱包查明细。')+
  (s.stock.length?'<hr>'+line('冰箱 · 选中优先放入',cold.length/2+' / 6 kg')+
   types.filter(count).map(i=>item(i,qty(i,count(i))+' · '+(i===3?'无法留到明天':units(i)[0].life<1440?'建议先处理':'还能放一放'),i===3?'':btn('cold '+i,s.cold.includes(i)?'已放 '+cold.filter(x=>x.i===i).length/2+' kg':'冷藏','mini '+(s.cold.includes(i)?'on':'')))).join('')+
   note('按点击顺序放，先放易坏的。冷藏让鲜果损耗减半，放不下的留在室温。'):'')+
  main('sleep','睡一觉，明天下午再去北街')+back('reset','换个策略，从头试玩');
}
function content(){
  switch(s.stage){
    case 'street':return street();
    case 'ask':return ask();
    case 'market':return market();
    case 'jobs':
      say('北街 · 陈叔','林姐付过钱了，她托我找人送到三栋楼下。你核对好袋签，交到她手上，我给你三块。');
      return title('北街 · 不用垫钱','搭把手')+item(0,'林姐 · 三栋 · 尾号 0621','代送 ¥3')+main('bag','核对袋签，去送货')+btn('work',s.work?'今天分拣做完了':'帮忙分拣 30 分钟 · 赚 ¥10','wide',s.work)+back('street','先不接');
    case 'bag':
      say('北街 · 陈叔',s.info||'三袋都放这儿了。林姐，三栋，尾号 0621。');
      return title('代送 · 核对袋签','带哪一袋？')+['林姐　五栋　0261','林姐　三栋　0621','李姐　三栋　0621'].map((l,i)=>btn(i===1?'carry':'wrong',l,'wide')).join('')+back('jobs','放下袋子');
    case 'carry':
      say('林姐','对，是我的。谢谢你特意跑一趟！下次要是有小袋的，跟我说一声。');
      return title('三栋楼下 · 代送','交到本人手里')+item(0,'商家所有 · 不能转卖','尾号 0621')+main('delivered','核对签收，领 ¥3');
    case 'delivered':
      say('林姐','邻居刚问我能不能带半公斤，她愿意出五块。你要是还回市场，能帮忙带一袋吗？');
      return title('代送完成 · 已到账 ¥3','要跑一趟自己的单吗？')+tip('陈叔的小袋卖 ¥3。拿自己的钱进货，交到邻居手上再收 ¥5。')+main('small','回去买半公斤 · 支付 ¥3')+back('finish','今天就到这儿');
    case 'small':
      say('三栋 · 邻居','半公斤正好。来，我扫你。');
      return title('自营 · 免费交接','这袋橘子归你了')+item(0,'进价 ¥3 · 半公斤','约定 ¥5')+main('smallDone','交货收 ¥5');
    case 'pickup':
      say('林姐','人都到了。来，先把我们说好的几袋分一分吧。');
      return title('南川里 · 免费自提','先交预订的货')+inventory()+tip('留出 '+s.orders+' 袋耐放橘子，每户 1 kg，约好每袋 ¥10。')+main('give','逐户交货 · 收 '+yuan(s.orders*1000));
    case 'prep':return prep();
    case 'board':
      say('南川里 · 门房老周','下班那拨人赶时间，看着合适就买了。等吃完饭，散步的人爱货比三家。');
      return title('南川里 · 摊费已付','写下今天的价牌')+priceList()+note('初始是参考价，可点数字直接改。顾客上门时也能重新报价。')+main('begin','挂上价牌，开张！')+back('stop','收摊');
    case 'sell':return sell();
    case 'break':return pause();
    case 'home':return home();
  }
}
const outside=['pickup','prep','board','sell','break','carry','delivered','small'];
function render(){
  const stage=s.stage,location=stage==='home'?'出租屋':outside.includes(stage)?'南川里':'北街菜市场';
  const bg=stage==='home'?'home':outside.includes(stage)?'stall':'market';
  $('#scene').style.backgroundImage='url('+bg+'.png)';
  $('#scene').style.filter=s.round&&bg==='stall'?'brightness(.78) saturate(.9) hue-rotate(-10deg)':'';
  $('#time').innerHTML='<i>'+(s.t<1080?'☀':'☾')+'</i>第 '+s.day+' 天　'+time(s.t)+'<span>'+location+'</span>';
  $('#wallet').innerHTML='<span class="coin">¥</span>'+(s.cash/100).toFixed(2);
  $('#pins').innerHTML='';
  const panel=$('aside');
  if(stage==='street')panel.innerHTML='';
  const html=content();
  panel.innerHTML=html?'<article>'+html+'</article>':'';
  try{localStorage.setItem(key,JSON.stringify(s))}catch{saved=false}
}
function resetMenu(){
  show(title('重新试玩','从哪种日子开始？')+note('选择后将覆盖当前试玩进度。第一天的客流相同，试试另一种拿货方法。')+main('restart 80','带 ¥80 周转金去北街')+btn('restart 0','身无分文，从代送做起','wide')+back('close','保留当前进度'));
}
function menu(){
  show(title('失业以后　/　社区水果经营','南川里的水果摊')+note('试玩档 · 经营时间从每天下午四点开始。点人物或下方选项行动，看价和读对话时停表。')+tip(saved?'进度自动保存在此浏览器。':'浏览器禁止本地存储，本次进度仅在当前页面有效。',!saved)+main('close','继续玩')+btn('book','查看账本','wide')+(s.stage==='street'?btn('finish','今天不做生意，回家','wide'):'')+btn('reset','重新试玩','wide'));
}
function sleep(){
  const before=s.loss;
  const lost=advance(2400-s.t,true);
  const loss=s.loss-before;
  s=fresh(s.start,s.day+1,s.cash,s.stock,s.fans);
  s.info=lost?'隔夜坏了'+lost+'，报损 '+yuan(loss)+'，不用再付钱。'+(s.stock.length?'还有货能卖，今天可少拿点。':''):s.stock.length?'昨晚的货还好好的。今天可以只带余货去卖。':'';
}
function changePrice(i,n){
  s.prices[i]=Math.max(1,Math.min(99,Math.round(n)||1));
}
function doAction(action){
  const [a,...params]=action.split(' '),[i,d]=params.map(Number);
  const old=s.cash,stage=s.stage;
  const dialog=$('dialog');
  if(a==='close'){dialog.close();return}
  if(a==='menu')return menu();
  if(a==='inspect')return inspectCrate();
  if(a==='look'){
    s.seen??=[];
    if(!s.seen.includes(i)){advance(2);s.seen.push(i)}
    s.layer=i;s.inspect=s.seen.includes(2);render();return inspectCrate();
  }
  if(a==='reset')return resetMenu();
  if(a==='book')return show(book());
  if(a==='prices')return show(title('摊位','调整现货价')+priceList()+main('close','挂回去'));
  if(a==='stop')return show(title('提前收摊','今晚不卖了吗？')+note('摊费已经付过了，余货带回家。')+main('finish','确定收摊')+back('close','再留一会'));
  if(a==='cat'){say('橘猫','喵——它蹭了蹭你的裤腿，又去守着那一筐橘子了。',group(btn('street','回到果摊')));return}
  const editing=dialog.open&&a==='price';
  if(dialog.open&&!editing)dialog.close();
  switch(a){
    case 'restart':s=fresh(i*100);break;
    case 'street':case 'jobs':case 'bag':case 'market':s.stage=a;s.info='';break;
    case 'ask':s.stage='ask';s.ask=true;break;
    case 'reserve':s.stage='market';s.orders=Math.min(offers(),Math.floor(s.cash/600));s.cart=[s.orders*2,0,0];s.crate=false;s.info='';break;
    case 'wrong':s.info='再看一眼，名字、楼号和尾号都要对。';break;
    case 'carry':advance(20);s.stage='carry';break;
    case 'delivered':record('代送签收',300);s.stage='delivered';break;
    case 'small':advance(stage==='delivered'?15:0);record('半公斤橘子',-300);add(0,1,300,4200);advance(20);s.stage='small';break;
    case 'smallDone':take(0,1,true);record('小袋自提',500);s.stage='home';break;
    case 'work':advance(30);record('分拣工资',1000);s.work=true;s.stage='street';s.info='三十分钟，十块钱，收好喽。五点就收市了。';break;
    case 'order':s.orders+=d;break;
    case 'cart':s.cart[i]+=d;break;
    case 'loose':case 'crate':s.crate=a==='crate';break;
    case 'haggle':s.deal=!s.inspect||s.day%3===0?2:1;break;
    case 'pay':pay();s.info='';break;
    case 'give':take(0,2*s.orders,true);record('楼下自提 '+s.orders+' 户',s.orders*1000);s.orders=0;s.stage='prep';break;
    case 'cut':makeCups();break;
    case 'open':record('临时摊位',-800);s.stage='board';break;
    case 'price':changePrice(i,s.prices[i]+d);break;
    case 'next':s.round=1;beginRound();break;
    case 'begin':beginRound();break;
    case 'fast':while(s.stage==='sell')serve();break;
    case 'skip':case 'serve':serve(a==='skip');break;
    case 'finish':s.stage='home';break;
    case 'cold':s.cold=s.cold.includes(i)?s.cold.filter(k=>k!==i):[...s.cold,i];break;
    case 'sleep':sleep();break;
  }
  render();
  if(editing)doAction('prices');
  if(stage!==s.stage){$('aside').scrollTop=0;$('main').scrollTop=0}
  if(old!==s.cash&&a!=='restart')bubble(signed(s.cash-old));
}
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-a]');
  if(b&&!b.disabled)doAction(b.dataset.a);
});
document.addEventListener('input',e=>{
  if(e.target.matches('[data-i]')){
    const i=+e.target.dataset.i;
    changePrice(i,+e.target.value);
    const stepper=e.target.parentNode;
    stepper.firstElementChild.disabled=s.prices[i]<=1;
    stepper.lastElementChild.disabled=s.prices[i]>=99;
    if(s.stage==='sell'&&request().amount)$('[data-a="serve"]').textContent='报个价　'+qty(i,request().amount)+' / '+yuan(request().cost);
    try{localStorage.setItem(key,JSON.stringify(s))}catch{saved=false}
  }
});
document.addEventListener('change',e=>{
  if(e.target.matches('[data-i]'))e.target.value=s.prices[+e.target.dataset.i];
});
$('dialog').addEventListener('close',()=>{render()});
render();
