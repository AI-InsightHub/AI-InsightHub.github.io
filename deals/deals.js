const $=id=>document.getElementById(id);
const types={
 '무료 크레딧':['free-credits','signup credit'],
 '구독 할인':['discount','intro-price','promo code'],
 '학생·교육':['student','student/education'],
 '무료 체험':['free-trial'],'한시적 무료':['free-access'],
 '무료 요금제':['free tier'],'기업·제휴':['startup program','marketplace perk','accelerator perk']
};
const fields={
 '코딩·개발':/coding|dev |dev-services|database|observability|vector/i,
 '이미지·영상':/image|video|design/,'언어 모델·API':/llm/i,
 '음성·음악':/voice|audio/,'클라우드·GPU':/cloud/,
 '검색·생산성':/search|research|assistant|productivity/,
 '에이전트':/agent/
};
const day=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul'}).format(new Date());
let rows=[],type='전체',limit=12;
function add(parent,tag,label,cls=''){
 const node=document.createElement(tag);
 node.textContent=label;node.className=cls;parent.append(node);return node;
}
function card(d){
 const box=add($('cards'),'article','','entry');
 const head=add(box,'header','');
 add(head,'b',d.type,d.type.includes('무료')?'free':d.type.includes('할인')?'sale':'');
 add(head,'span',d.origin);
 add(box,'h2',d.vendor);
 add(box,'h3',d.title||d.credit_value||d.offer_type).lang='en';
 if(d.eligibility)add(box,'p','대상 · '+d.eligibility);
 if(d.code){
  const btn=add(box,'button','코드 복사 · '+d.code);
  btn.onclick=async()=>{try{await navigator.clipboard.writeText(d.code);btn.textContent='복사 완료 · '+d.code}
   catch{btn.textContent='직접 복사 · '+d.code}};
 }
 add(box,'small',d.areas.join(' · ')+(d.ends?'　종료 '+d.ends:''),'meta');
 const foot=add(box,'div','','end');
 add(foot,'small',d.date?'확인 '+d.date:'확인일 미상');
 const url=d.source_url||d.page_url;
 if(/^https?:\/\//i.test(url)){
  const a=add(foot,'a','원문 보기 ↗');a.href=url;a.target='_blank';a.rel='noopener noreferrer';
 }
}
function render(reset=true){
 if(reset)limit=12;
 const terms=$('query').value.trim().toLowerCase().split(/\s+/);
 const area=$('area').value,origin=$('origin').value;
 const list=rows.filter(d=>(type==='전체'||d.type===type)&&(!origin||origin===d.origin)&&
 (!area||d.areas.includes(area))&&terms.every(t=>d.search.includes(t)));
 const sort=$('sort').selectedIndex;
 list.sort((a,b)=>sort===2?a.vendor.localeCompare(b.vendor):sort===1?
 (a.ends||'9999').localeCompare(b.ends||'9999'):b.date.localeCompare(a.date));
 $('count').textContent='혜택 '+list.length+'건';
 $('cards').replaceChildren();
 list.slice(0,limit).forEach(card);
 if(!list.length)add($('cards'),'p','일치하는 혜택이 없습니다. 검색어나 필터를 바꿔 보세요.');
 $('more').hidden=list.length<=limit;
 $('more').textContent='더 보기  '+Math.min(limit,list.length)+' / '+list.length;
 for(const b of $('chips').children)b.setAttribute('aria-pressed',String(b.textContent===type));
}
for(const name of ['전체',...Object.keys(types)]){
 add($('chips'),'button',name).onclick=()=>{type=name;render()};
}
for(const name of [...Object.keys(fields),'기타'])$('area').add(new Option(name,name));
$('query').oninput=()=>render();
for(const id of ['sort','origin','area'])$(id).onchange=()=>render();
$('query').form.onsubmit=e=>{e.preventDefault();render();$('results').scrollIntoView()};
$('reset').onclick=()=>{
 for(const id of ['sort','origin','area'])$(id).selectedIndex=0;
 $('query').value='';type='전체';$('chips').scrollLeft=0;render();
};
$('more').onclick=()=>{limit+=12;render(false)};
async function load(){
 const failed=[];
 const data=await Promise.all(['WitRatio','Perq'].map(async origin=>{
  try{
   const r=await fetch('/data/deals/'+origin.toLowerCase()+'.json',{cache:'no-cache'});
   if(!r.ok)throw Error();
   return (await r.json()).offers.filter(d=>!d.ends||d.ends>=day()).map(d=>{
    const type=Object.keys(types).find(k=>types[k].includes(d.offer_type))||'기타';
    const areas=Object.keys(fields).filter(k=>fields[k].test(d.category));
    if(!areas.length)areas.push('기타');
    const search=[d.vendor,d.title,d.credit_value,d.eligibility,d.code,type,...areas].join(' ').toLowerCase();
    return {...d,type,origin,areas,search,date:(d.last_verified||'').slice(0,10)};
   });
  }catch{failed.push(origin);return []}
 }));
 rows=data.flat();
 $('status').replaceChildren();
 if(failed.length){
  add($('status'),'span',failed.join(', ')+' 데이터를 불러오지 못했습니다. ');
  add($('status'),'button','다시 시도').onclick=load;
 }
 render();
}
load();
