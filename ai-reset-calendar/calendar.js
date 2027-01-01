'use strict';
const $=id=>document.getElementById(id), stamp=s=>Date.parse(s+':00+09:00'), kst=(ms=Date.now())=>new Date(ms+32400000).toISOString().slice(0,16),day=()=>kst().slice(0,10), key='insighthub-reset-v1';
let selected=day(),month=selected.slice(0,7),list=false,personal=[],events=[],lastDay=day();
const node=(tag,label)=>{const n=document.createElement(tag);n.textContent=label;return n};
function link(url,label){const a=node('a',label);a.href=url;return a}
function button(label,fn){const b=node('button',label);b.onclick=fn;return b}
function save(rows){try{localStorage.setItem(key,JSON.stringify(rows));personal=rows;return true}catch{$('status').textContent='브라우저 저장소를 사용할 수 없습니다.';return false}}
try{personal=JSON.parse(localStorage.getItem(key)||'[]').filter(e=>e.private&&Number.isFinite(stamp(e.at)))}catch{}
const all=()=>[...events,...personal].sort((a,b)=>a.at.localeCompare(b.at));
function options(id,values){const s=$(id);for(const v of new Set(values))if(!Array.from(s.options).some(o=>o.value===v))s.add(new Option(v,v))}
function download(e){
 const utc=d=>new Date(d).toISOString().replace(/[-:]/g,'').split('.')[0]+'Z';
 const data=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//AI InsightHub//KO','BEGIN:VEVENT','UID:'+stamp(e.at)+'-'+encodeURIComponent(e.app+e.type)+'@ai-insighthub.github.io','DTSTAMP:'+utc(Date.now()),'DTSTART:'+utc(stamp(e.at)),'DTEND:'+utc(e.end?stamp(e.end):stamp(e.at)+600000),'SUMMARY:'+e.app+' '+e.type,'BEGIN:VALARM','TRIGGER:-PT10M','ACTION:DISPLAY','DESCRIPTION:AI reset','END:VALARM','END:VEVENT','END:VCALENDAR',''].join('\r\n');
 const a=link(URL.createObjectURL(new Blob([data],{type:'text/calendar'})),'ICS');a.download='reset.ics';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
function row(e){
 const r=node('article',''),d=node('div','');
 d.append(node('b',e.app+' · '+e.type),node('p',e.at.replace('T',' ')+(e.end?' ~ '+e.end.replace('T',' '):'')+' KST'));
 if(e.private){d.append(node('small','내 일정'));r.append(d,button('삭제',()=>{if(confirm('이 일정을 삭제할까요?')&&save(personal.filter(x=>x!==e)))render()}))}
 else{d.append(node('p',e.note));r.append(d,link(e.url,'공식 안내 ↗'))}
 r.append(button('ICS',()=>download(e)));return r
}
const occurs=(e,d)=>e.at.slice(0,10)===d||(e.end&&e.at.slice(0,10)<d&&e.end>d+'T00:00');
function render(){
 const items=all();options('service',items.map(e=>e.app));options('kind',items.map(e=>e.type));
 const filtered=items.filter(e=>(!e.daily||$('daily').checked||$('service').value===e.app||$('kind').value===e.type)&&(!$('mine').checked||e.private)&&['service','kind'].every((id,i)=>!$(id).value||$(id).value===[e.app,e.type][i]));
 const [y,m]=month.split('-').map(Number),grid=$('grid'),detail=$('details');
 $('month').textContent=y+'년 '+m+'월';$('mode').textContent=list?'달력 보기':'목록 보기';grid.replaceChildren();
 if(!list){
 for(const w of '일월화수목금토')grid.append(node('b',w));
 for(let i=0;i<new Date(Date.UTC(y,m-1,1)).getUTCDay();i++)grid.append(node('span',''));
 for(let i=1;i<=new Date(Date.UTC(y,m,0)).getUTCDate();i++){
 const d=month+'-'+String(i).padStart(2,'0'),b=button(i,()=>{selected=d;render();$('grid').querySelector('[aria-pressed=true]').focus({preventScroll:true})});
 b.setAttribute('aria-pressed',d===selected);if(d===day())b.setAttribute('aria-current','date');
 const matches=filtered.filter(e=>occurs(e,d));
 for(const e of matches.slice(0,2)){const t=node('em',e.app+' '+e.type);t.dataset.t=e.type;b.append(t)}
 if(matches.length>2)b.append(node('small','+'+(matches.length-2)));
 grid.append(b)}
 while(grid.childElementCount%7)grid.append(node('span',''))
 }
 const shown=filtered.filter(e=>list?e.at.startsWith(month)||(e.end&&e.at<month&&e.end>month+'-01T00:00'):occurs(e,selected));
 detail.replaceChildren(node('h2',(list?'이번 달 전체':selected.replaceAll('-','. '))+' · '+shown.length+'건'),...shown.map(row));
 if(!shown.length)detail.append(node('p','선택한 조건에 등록된 일정이 없습니다.'));
 $('saved').replaceChildren(...personal.map(row));tick()
}
function change(n){const [y,m]=month.split('-').map(Number);selected=kst(Date.UTC(y,m-1+n,1)).slice(0,10);month=selected.slice(0,7);render()}
$('prev').onclick=()=>change(-1);$('next').onclick=()=>change(1);$('today').onclick=()=>{selected=day();month=selected.slice(0,7);list=false;render()};
$('mode').onclick=()=>{list=!list;render()};for(const id of ['service','kind','mine','daily'])$(id).onchange=render;
options('app',['ChatGPT','Codex','Claude','Claude Code','Gemini','Copilot','Cursor','Grok','Perplexity','Windsurf','OpenRouter','DeepSeek','Manus','Lovable','Replit','Midjourney','Suno','기타']);
$('add').onsubmit=ev=>{ev.preventDefault();const e={app:$('app').value,type:$('type').value,at:$('time').value,private:true};
 if(!(stamp(e.at)>Date.now()))return $('status').textContent='미래 시각을 입력하세요.';
 if(personal.some(x=>x.at===e.at&&x.app===e.app&&x.type===e.type))return $('status').textContent='이미 저장된 일정입니다.';
 if(save([...personal,e])){selected=e.at.slice(0,10);month=selected.slice(0,7);$('kind').value=$('service').value='';$('status').textContent='저장했습니다.';render()}};
$('notify').onclick=async()=>{try{if(await Notification.requestPermission()!=='granted')throw Error();localStorage.setItem(key+'notify','1');$('status').textContent='알림이 켜졌습니다.';tick()}catch{$('status').textContent='알림을 허용하거나 ICS를 이용하세요.'}};
function tick(){
 const now=Date.now(),future=all().filter(e=>stamp(e.at)>now),next=future[0],up=$('up');up.replaceChildren();
 if(next){let n=Math.ceil((stamp(next.at)-now)/60000);up.append(node('b','다음 일정　'+future.filter(e=>e.at===next.at).map(e=>e.app+' '+e.type).join(' · ')+' · '+Math.floor(n/1440)+'일 '+Math.floor(n%1440/60)+'시간 '+n%60+'분 후'),node('span',next.at.replace('T',' ')+' KST'))}
 for(const e of events)if(e.end&&stamp(e.at)<=now&&now<stamp(e.end))up.append(link(e.url,'진행 중　'+e.app+' '+e.type+' · '+e.end.replace('T',' ')+'까지 ↗'));
 if(!up.children.length)up.textContent='예정된 일정이 없습니다.';
 try{if(localStorage.getItem(key+'notify')&&Notification.permission==='granted')for(const e of future){if(stamp(e.at)-now>600000)break;const id=key+e.at+e.app+e.type;if(!localStorage.getItem(id)){new Notification(e.app+' '+e.type,{body:e.at.replace('T',' ')+' KST',tag:id});localStorage.setItem(id,'1')}}}catch{}
}
let lastMinute=kst();
setInterval(()=>{if(lastDay!==day()){lastDay=day();location.reload()}else {tick();if(events.length&&document.visibilityState==="visible"&&lastMinute!==kst()){lastMinute=kst();upcoming()}}},15000)

const pacificHour=new Intl.DateTimeFormat('en-GB',{timeZone:'America/Los_Angeles',hour:'2-digit',hourCycle:'h23'});
function expand(data){
 const rows=[...data.events], until=Date.UTC(Number(day().slice(0,4))+2,0,1);
 for(const freq of ['daily','weekly','monthly'])for(const rule of data[freq]||[]){
  const start=Date.parse(rule.at.slice(0,10)+'T00:00Z'),first=new Date(start);
  for(let t=start;t<until;t+=86400000){
   const date=new Date(t);
   if(freq==='weekly'&&date.getUTCDay()!==first.getUTCDay())continue;
   if(freq==='monthly'&&date.getUTCDate()!==first.getUTCDate())continue;
   const time=rule.pacific?(pacificHour.format(new Date(t+7*3600000))==='00'?'16:00':'17:00'):rule.at.slice(11);
   const at=date.toISOString().slice(0,10)+'T'+time;
   if(rule.until&&at>rule.until)break;
   rows.push({...rule,at,daily:freq==='daily',freq});
  }
 }
 return [...new Map(rows.map(e=>[[e.app,e.type,e.at].join('|'),e])).values()];
}
function upcoming(){
 const box=$('regular'),seen=new Set(),cards=node('section','');
 for(const e of events){
  const id=e.app+'|'+e.type;
  if(!e.freq||stamp(e.at)<=Date.now()||seen.has(id))continue;
  seen.add(id);
  const card=row(e);
  card.querySelector('b').prepend(({daily:'매일',weekly:'매주',monthly:'매월'})[e.freq]+' · ');
  cards.append(card);
 }
 box.hidden=!seen.size;
 box.replaceChildren(node('h2','다가오는 정기 초기화'),node('p','서비스별 다음 시각입니다. 매일 반복되는 일정은 아래 달력에서 선택해 볼 수 있습니다.'),cards);
}
fetch('events.json',{cache:'no-cache'}).then(r=>r.json()).then(data=>{
 events=expand(data).sort((a,b)=>a.at.localeCompare(b.at));
 for(const [name,url] of Object.entries(data.guides||{})){
  const item=node('div','');
  options('app',[name]);
  item.append(link(url,name+' ↗'),button('내 일정 추가',()=>{$('app').value=name;$('time').focus()}));
  $('guides').append(item);
 }
 upcoming();
 $('verified').textContent='공용 일정 자료 확인일 '+data.checked+' · 정기 일정은 다음 해 말까지 계산합니다.';
}).catch(()=>{$('verified').textContent='공용 일정을 불러오지 못했습니다. 새로고침해 주세요.'}).finally(render);
