(()=>{
 const el=id=>document.getElementById(id), key='insight.saved.v1';
 const today=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul'}).format(new Date());
 const left=d=>d?(Date.parse(d)-Date.parse(today()))/86400000:Infinity;
function validDealUrl(value){
 if(typeof value!=='string'||!/^https:\/\/[^/?#]/i.test(value)||/[\s\\\x00-\x1f\x7f]/.test(value))return false;
 try{
  const u=new URL(value);
  return !u.username&&!u.password&&!u.port&&u.hostname.includes('.')&&
   !u.hostname.endsWith('.')&&!/^[\d.]+$/.test(u.hostname)&&!/\.(localhost|local)$/.test(u.hostname);
 }catch{return false}
}
 const valid=validDealUrl;
 const addNode=(parent,tag,text)=>{
  const node=document.createElement(tag);node.textContent=text;parent.append(node);return node;
 };
 let entries=[],lead=3,storage=true;
 function read(){
  try{
   const obj=JSON.parse(localStorage.getItem(key)||'{}');
   entries=Array.isArray(obj.entries)?obj.entries.filter(x=>x&&valid(x.url)&&typeof x.title==='string'&&typeof x.key==='string'):[];
   lead=[1,3,7].includes(obj.lead)?obj.lead:3;
  }catch{storage=false}
 }
 function save(message){
  try{localStorage.setItem(key,JSON.stringify({entries,lead}));storage=true}
  catch{storage=false}
  el('feedback').textContent=storage?message:'브라우저 저장 불가 · 이 화면에서만 유지됩니다.';
  render();
 }
 function paint(button){
  const on=entries.some(x=>x.key===button.dataset.savedKey);
  button.textContent=button.classList.contains('saveStar')?(on?'★':'☆'):(on?'★ 저장됨':'☆ 저장');
  button.setAttribute('aria-pressed',String(on));
 }
 function attach(box,item){
  if(!valid(item.url))return;
  if(!/^\d{4}-\d\d-\d\d$/.test(item.end)||item.end==='9999-12-31')item.end='';
  const button=addNode(box,'button','');
  button.type='button';button.className=box.matches('.entry header')?'saveDeal saveStar':'saveDeal';button.dataset.savedKey=item.key;
  button.setAttribute('aria-label',item.title+' 즐겨찾기');
  paint(button);
  button.onclick=()=>{
   const on=entries.some(x=>x.key===item.key);
   entries=entries.filter(x=>x.key!==item.key);
   if(!on)entries.unshift(item);
   save(on?'즐겨찾기에서 삭제했습니다.':'즐겨찾기에 저장했습니다.');
  };
 }
 function local(box,src=box){
  const provider=src.dataset.bank||src.dataset.group;
  const title=provider+' · '+src.querySelector('h2').textContent.trim();
  const a=src.querySelector('a.go')||src.querySelector('a[href^="https://"]');
  if(a)attach(box,{key:'local:'+title,title,end:src.dataset.end,url:a.href});
 }
 function calendar(item){
  const when=Date.parse(item.end);
  const stamp=n=>new Date(n).toISOString().replace(/[-:]|\.\d{3}/g,'');
  const escape=s=>s.replace(/\\/g,'\\\\').replace(/[\r\n]+/g,' ').replace(/[,;]/g,'\\$&');
  const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//AI InsightHub//Deals//KO','BEGIN:VEVENT',
    'UID:'+crypto.randomUUID()+'@ai-insighthub.github.io','DTSTAMP:'+stamp(Date.now()),
    'DTSTART:'+stamp(when),'DTEND:'+stamp(when+1800000),'SUMMARY:'+escape('혜택 마감일 · '+item.title),
    'DESCRIPTION:'+escape('정확한 마감 시각은 공식 안내에서 확인하세요. '+item.url)];
  if(when>Date.now()){
   const alarm=when-lead*86400000;
   lines.push('BEGIN:VALARM',alarm>Date.now()?'TRIGGER:-P'+lead+'D':'TRIGGER:PT0S','ACTION:DISPLAY','DESCRIPTION:AI 혜택 마감 확인','END:VALARM');
  }
  lines.push('END:VEVENT','END:VCALENDAR','');
  const body=lines.map(line=>{
   let out='',size=0;
   for(const c of line){
    const n=new TextEncoder().encode(c).length;
    if(size+n>74){out+='\r\n ';size=1}
    out+=c;size+=n;
   }
   return out;
  }).join('\r\n');
  el('feedback').textContent='캘린더 앱에서 내려받은 .ics 파일을 열어 일정을 추가하세요.';
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([body],{type:'text/calendar;charset=utf-8'}));
  a.download='ai-deal-'+item.end+'.ics';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
 }
 function render(){
  el('lead').value=lead;
  el('savedCount').textContent=entries.length;
  const near=entries.filter(x=>left(x.end)>=0&&left(x.end)<=lead).length;
  el('urgent').textContent=near?' · 마감 임박 '+near+'건':'';
  const list=el('savedList');list.replaceChildren();
  if(!entries.length)addNode(list,'p','혜택의 ☆ 저장 버튼을 눌러 목록에 추가하세요.');
  for(const x of [...entries].sort((a,b)=>left(a.end)-left(b.end))){
   const row=addNode(list,'div',''), d=left(x.end);
   const a=addNode(row,'a',x.title+' ↗');a.href=x.url;a.target='_blank';a.rel='noopener noreferrer';
   const tag=addNode(row,'span',x.end?x.end+' · '+(d<0?'종료':d===0?'오늘 마감':'D-'+d):'종료일 미정');
   if(d>=0&&d<=lead)tag.className='soon';
   if(Date.parse(x.end)>Date.now())addNode(row,'button','캘린더 추가').onclick=()=>calendar(x);
   addNode(row,'button','삭제').onclick=()=>{entries=entries.filter(y=>y.key!==x.key);save('삭제했습니다.')};
  }
  document.querySelectorAll('.saveDeal').forEach(paint);
 }
 window.dealSaves={attach,local};
 read();
 document.querySelectorAll('#products article,article.offer').forEach(box=>local(box));
 el('lead').onchange=e=>{lead=Number(e.target.value);save('알림 기준을 변경했습니다.')};
 window.addEventListener('storage',e=>{if(!e.key||e.key===key){read();render()}});
 window.addEventListener('pageshow',()=>{if(storage)read();render()});
 let date=today();
 setInterval(()=>{if(today()!==date){date=today();render()}},60000);
 render();
})();