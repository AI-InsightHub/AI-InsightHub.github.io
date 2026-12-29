function validDealUrl(value){
 if(typeof value!=='string'||!/^https:\/\/[^/?#]/i.test(value)||/[\s\\\x00-\x1f\x7f]/.test(value))return false;
 try{
  const u=new URL(value);
  return !u.username&&!u.password&&!u.port&&u.hostname.includes('.')&&
   !u.hostname.endsWith('.')&&!/^[\d.]+$/.test(u.hostname)&&!/\.(localhost|local)$/.test(u.hostname);
 }catch{return false}
}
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
const reviewed={
 "Alibaba Cloud Model Studio: about 1M free tokens per model for new users": "Model Studio 신규 사용자에게 모델당 약 100만 토큰 무료 제공",
 "Claude API: free credits for new Console accounts": "Claude Console 신규 계정에 API 크레딧 제공",
 "Lindy: start with $50 in free credits": "가입 시 무료 크레딧 $50 제공",
 "ChatGPT for Teachers free for verified US K-12 educators through June 2027": "미국 초중고 교직원 인증 시 2027년 6월까지 ChatGPT for Teachers 무료",
 "Microsoft 365 Personal and Premium (with Copilot) 30% off the first month or year": "Copilot 포함 Microsoft 365 Personal·Premium 첫 달 또는 첫해 30% 할인",
 "Notion for Startups: up to 6 months free Business plan with Notion AI": "스타트업 대상 Notion AI 포함 Business 요금제 최대 6개월 무료",
 "Notion Education Plan: free Plus workspace for students and educators": "학생과 교직원에게 Plus 워크스페이스 무료 제공",
 "Mistral Pro (Le Chat / Vibe) $5.99 a month for students": "학생용 Mistral Pro 월 $5.99 (Le Chat·Vibe)",
 "Exa Search API: onboarding bonus plus $10/month recurring free credits": "검색 API 초기 보너스와 매월 $10 무료 크레딧",
 "You.com Web Search API: $10 free credit (≈2,000 searches)": "웹 검색 API 크레딧 $10 무료 제공 (약 2,000회 검색)",
 "Dia Better Days ($100/month tier) free for 14 days": "월 $100 상당의 Dia Better Days 요금제 14일 무료",
 "Perplexity Education Pro for $10 a month": "Perplexity Education Pro 월 $10",
 "Deepgram matches Flux TTS spend with credits, up to $500": "Flux TTS 지출액만큼 최대 $500 크레딧 지급",
 "Gemini 3.8 Flash TTS at half price until 31 Dec": "Gemini 3.8 Flash TTS 12월 31일까지 반값",
 "Deepgram Nova-3 streaming speech-to-text at promo pricing": "Nova-3 실시간 음성 인식 특별 요금",
 "Suno Pro & Premier: 20% off with annual billing ($8/month)": "Pro·Premier 연간 결제 시 20% 할인",
 "Deepgram: $200 free API credit, no card": "카드 등록 없이 API 크레딧 $200 무료 제공",
 "AssemblyAI: $50 in free speech-to-text API credits, no card required": "카드 등록 없이 음성 인식 API 크레딧 $50 제공",
 "Qoder: Qwen3.8 Max and Flash 60% off during off-peak hours": "비혼잡 시간대 Qwen3.8 Max·Flash 60% 할인",
 "Qoder Efficient model tier uses no credits": "Efficient 등급 모델 이용 시 크레딧 차감 없음",
 "v0: $5 in one-time credits for new users": "v0 신규 사용자에게 $5 크레딧 1회 제공",
 "CodeRabbit: free forever for public open-source repos + 14-day Pro trial": "공개 오픈소스 저장소 상시 무료 및 Pro 14일 체험",
 "Amp Megawatt 50% off for students and teachers": "학생과 교사 대상 Amp Megawatt 50% 할인",
 "Lovable Pro up to 50% off for students": "학생 대상 Lovable Pro 최대 50% 할인",
 "Replit Student Discount: 50% off Replit Core with .edu email": ".edu 이메일 인증 시 Replit Core 50% 할인",
 "v0 for Students: free student access and UI generation credits": "학생용 v0 무료 이용 및 UI 생성 크레딧 제공",
 "GitHub Copilot Fusion model costs 30% off until 31 Dec": "Copilot Fusion 모델 비용 12월 31일까지 30% 할인",
 "Qoder: up to 6,000 bonus credits on your first subscription": "첫 구독 시 보너스 크레딧 최대 6,000개",
 "Kiro Pro: rest of the month free plus 500 trial credits on first upgrade": "첫 업그레이드 시 해당 월 남은 기간 Kiro Pro 무료 및 체험 크레딧 500개",
 "Qoder Pro free for 14 days with 300 credits": "Qoder Pro 14일 무료 체험 및 크레딧 300개",
 "Zed Pro free for 14 days with $5 of model usage": "Zed Pro 14일 무료 체험 및 모델 사용료 $5 지원",
 "TRAE (China) Pro from ¥69 for the first month": "중국 TRAE Pro 첫 달 ¥69부터",
 "GitHub Copilot free for verified students, teachers and OSS maintainers": "인증된 학생·교사·오픈소스 관리자에게 Copilot 무료 제공",
 "JetBrains Student Pack: free All Products IDE license renewed yearly": "학생용 All Products IDE 라이선스 매년 갱신 가능",
 "OpenCode Zen: DeepSeek V4.1 Flash, Nemotron 3.5 Super VL, Beam and Hy4 flash free for a limited time": "OpenCode Zen에서 DeepSeek V4.1 Flash 등 일부 모델 한시 무료",
 "TRAE (China) Pro+ ¥219 and Ultra ¥629 a month": "중국 TRAE Pro+ 월 ¥219, Ultra 월 ¥629",
 "Claude Max and Ultra include monthly Claude API credits": "Claude Max·Ultra 구독 시 매월 Claude API 크레딧 포함",
 "Google AI Pro free for one year for US college students": "미국 대학생 대상 Google AI Pro 1년 무료",
 "Alibaba Cloud Coding Plan Pro ¥39.90 for the first month": "Coding Plan Pro 첫 달 ¥39.90",
 "Ark Coding Plan: Kimi K3.1 Pro and DeepSeek V4.1 Flash use fewer credits until 31 Jan": "1월 31일까지 Ark Coding Plan의 Kimi K3.1 Pro·DeepSeek V4.1 Flash 크레딧 차감량 감소",
 "Gamma Free tier: 400 free AI presentation credits on signup": "가입 시 AI 프레젠테이션 크레딧 400개 무료 제공",
 "Figma Education: free Professional plan for verified students and educators": "학생·교직원 인증 시 Professional 요금제 무료",
 "Modal Starter Plan: $30/month in free GPU and CPU compute credits": "Starter 요금제에서 매월 GPU·CPU 사용료 $30 지원",
 "Mobbin Pro 50% off for students and educators for up to 2 years": "학생과 교육자에게 Mobbin Pro 최대 2년간 50% 할인",
 "Sentry for Education: free 1-year plan with 50K errors and $20/mo AI credits": "교육용 요금제 1년 무료, 오류 5만 건 및 매월 AI 크레딧 $20 포함",
 "MongoDB Student Pack: $50 Atlas credits plus free certification": "학생용 Atlas 크레딧 $50 및 무료 자격 인증",
 "Untitled UI 50% off for full-time students": "전일제 학생 대상 50% 할인",
 "Krea yearly plans up to 70% off plus discounted Seedance 2.5 and other models": "연간 요금제 최대 70% 할인 및 Seedance 2.5 등 모델 할인",
 "Canva Education: 100% free Pro toolkit for verified K-12 schools": "인증된 초중고 학교에 Pro 도구 무료 제공",
 "Hunyuan Hy4 API 50% off until 31 Dec": "Hunyuan Hy4 API 12월 31일까지 50% 할인",
 "Hunyuan Hy4 API 50% off on Tencent Cloud International until 31 Dec": "Tencent Cloud 국제 서비스의 Hunyuan Hy4 API 12월 31일까지 50% 할인",
 "Tencent Cloud TokenHub: 1M free tokens for MiniMax-M3 and DeepSeek V4": "MiniMax-M3·DeepSeek V4용 TokenHub 무료 토큰 100만 개",
 "OpenAI API: free daily tokens for sharing traffic data": "API 트래픽 공유 시 매일 무료 토큰 제공",
 "AI21 API: $10 free credits for 7 days": "AI21 API 크레딧 $10 제공, 7일간 사용 가능",
 "xAI Grok API Data Sharing: $150/month in free API credits": "Grok API 데이터 공유 시 매월 $150 무료 크레딧",
 "Zhipu BigModel & Z.ai: new developer welcome tokens & GLM Coding bundles": "BigModel·Z.ai 신규 개발자 토큰 및 GLM Coding 묶음 상품",
 "Jasper Pro: 7-day free trial plus ~20% savings on annual plans": "Jasper Pro 7일 체험 및 연간 결제 시 약 20% 할인",
 "Consensus Education: up to 40% off paid plans with .edu email": ".edu 이메일 인증 시 유료 요금제 최대 40% 할인",
 "Elicit Academic Plans: discounted Plus ($19/mo) & Pro ($69/mo) tiers": "교육용 할인 요금 Plus 월 $19, Pro 월 $69",
 "Clay: 14-day free trial with 1,000 data credits, no card required": "카드 없이 14일 체험 및 데이터 크레딧 1,000개",
 "Runway: 20% off paid plans annually ($12/mo) plus 125 starter credits": "유료 요금제 연간 결제 시 20% 할인(월 $12) 및 시작 크레딧 125개",
 "CapCut Pro free for 7 days, no card": "카드 등록 없이 CapCut Pro 7일 무료",
 "CapCut Pro: Seedance 2.5 video from $0.12/sec in the first month": "CapCut Pro 첫 달 Seedance 2.5 영상 생성 초당 $0.12부터",
 "Kling AI: up to 34% off annual memberships plus 66 free credits": "연간 멤버십 최대 34% 할인 및 무료 크레딧 66개"
};
let ko={};
const pairs=[
 [/^Alibaba Cloud Model Studio: about 1M/i,'alibaba-model-studio-free-quota'],
 [/^Lindy: start with \$50/i,'lindy-free-credits'],
 [/^You.com Web Search API: \$10 /i,'youcom-search-api-free'],
 [/^Deepgram: \$200 /i,'deepgram-200-credit'],
 [/^JetBrains Student Pack:/i,'jetbrains-student-pack'],
 [/^Sentry for Education:/i,'sentry-for-education'],
 [/^OpenAI API: free daily tokens for sharing/i,'openai-data-sharing-free-tokens'],
 [/^AI21 API: \$10 free credits for 7 days/i,'ai21-free-trial'],
 [/^Modal Starter Plan: \$30\/month/i,'modal-starter-30'],
 [/^Notion for Startups: up to 6 months/i,'notion-startups']
];
function localize(s){
 if(!s)return '';
 if(reviewed[s])return reviewed[s];
 const t=ko[s];
 if(!t||!/[가-힣]/.test(t)||/(.{4,})\1{3}/.test(t))return s;
 const nums=v=>(v.match(/\d[\d,.]*\d|\d/g)||[]).join('|');
 return nums(t)===nums(s)?t.replace(/\$ +/g,'$').replace(/(\d) (일|개월|년|시간)/g,'$1$2'):s;
}
function merge(data){
 const index=new Map();
 for(const d of data.flat()){
  const s=d.title||d.credit_value;
  if(!d.vendor||!s||!validDealUrl(d.source_url||d.page_url))continue;
  const key=pairs.find(([pattern,id])=>d.id===id||pattern.test(d.title||''))?.[1]||
    [d.vendor,s,d.eligibility||'',d.code||'',d.ends||''].join('|').toLowerCase().replace(/\s+/g,' ');
  const text=s+' '+(d.eligibility||'');
  d.kr=/\b(China|US only|US-based|US K-12|US college|United States only|China only)\b/i.test(text)?'해외 대상': '한국 적용 미확인';
  d.search+=' '+localize(s)+' '+localize(d.eligibility);
  d.sources=[{name:d.origin,url:d.source_url||d.page_url}];
  const old=index.get(key);
  if(!old){index.set(key,d);continue}
  if(!old.sources.some(x=>x.name===d.origin))old.sources.push(...d.sources);
  old.search+=' '+d.search;
  old.eligibility ||= d.eligibility;
  old.code ||= d.code;
  old.areas=[...new Set([...old.areas,...d.areas])].filter(x=>x!=='기타');
  if(!old.areas.length)old.areas=['기타'];
  if(d.date>old.date)old.date=d.date;
  if(d.kr==='해외 대상')old.kr=d.kr;
 }
 return [...index.values()];
}
function benefit(d){
 const s=d.title||d.credit_value;
 if(/\$0\b|\bfee\b|then \$|\/sec|month tier|per hour/i.test(s))return '';
 const match=s.match(/(?:up to |about |from |starting at )?(?:[$€£¥]\d[\d,]*(?:\.\d+)?[kKmM]?(?:\/(?:month|mo|year))?|\d+(?:\.\d+)?%\s*(?:off|discount|savings)|[\d,]+(?:\.\d+)?[MK]?\s+(?:free |bonus )?(?:credits|tokens))/i);
 if(!match)return '';
 return match[0].replace(/^up to /i,'최대 ').replace(/^about /i,'약 ').replace(/^(from|starting at) (.*)/i,'$2부터').replace(/\/(month|mo)$/i,'/월').replace(/\/year$/i,'/년').replace(/%.*$/,'% 할인').replace(/(free |bonus )?credits/i,'크레딧').replace(/free tokens|tokens/i,'토큰');
}
const section=$('main').dataset.section||'';
const daysLeft=d=>d.ends && d.ends!=='9999-12-31'?(Date.parse(d.ends)-Date.parse(day()))/86400000:Infinity;
const pages={
 chatgpt:d=>/\b(OpenAI|ChatGPT)\b/i.test(d.vendor),
 claude:d=>/\b(Anthropic|Claude)\b/i.test(d.vendor),
 gemini:d=>/Google|Gemini/i.test(d.vendor)&&/Gemini|Google AI/i.test(d.vendor+' '+(d.title||''))&&d.id!=='google-ai-pro-students'&&!/US college/i.test(d.title||''),
 perplexity:d=>/Perplexity/i.test(d.vendor)&&!/^Perplexity Education Pro for \$10/i.test(d.title||''),
 cursor:d=>/^Cursor\b|^Anysphere\b/i.test(d.vendor),
 'kling-ai':d=>/\bKling\b/i.test(d.vendor+' '+(d.title||'')),
 'coupons':d=>d.code||d.type==='구독 할인',
 'free-credits':d=>d.type==='무료 크레딧',
 'free-trials':d=>d.type==='무료 체험',
 'limited-free':d=>d.type==='한시적 무료',
 'api-credits':d=>(d.category==='LLM API'||/\bAPI\b/i.test(d.title||d.credit_value)&&!/\bAPI (?:checks|monitors|tests|events)\b/i.test(d.title||d.credit_value))&&
   (d.type==='무료 크레딧'||/credits?|tokens?|requests?|API calls?|free API|API usage/i.test(d.title||d.credit_value)),
 'ending-soon':d=>daysLeft(d)>=0&&daysLeft(d)<=7
};
const defaultSort=section==='ending-soon'?1:0;
$('sort').selectedIndex=defaultSort;
function card(d){
 const box=add($('cards'),'article','','entry');
 const head=add(box,'header','');
 add(head,'b',d.type,d.type.includes('무료')?'free':d.type.includes('할인')?'sale':'');
 add(head,'span',d.kr);
 if(section==='coupons')add(box,'div',d.code?'할인코드 제공':'코드 미표시 · 적용 조건 확인','method');
 if(daysLeft(d)<=7)add(box,'div',daysLeft(d)?'D-'+daysLeft(d):'오늘 마감','deadline');
 else if(section==='limited-free')add(box,'div',Number.isFinite(daysLeft(d))?'기간 한정':'종료일 미정','method');
 if($('main').dataset.product){
  const purpose=/API|tokens?|pplx-/i.test([d.title,d.credit_value,d.category].join(' '))?'API·개발자':/Codex/i.test(d.vendor)?'Codex':'서비스 혜택';
  add(box,'div',purpose+' · '+(d.code?'코드 제공':'코드 미표시'),'method');
 }
 add(box,'h2',d.vendor);
 const s=d.title||d.credit_value;
 const value=benefit(d);
 if(value)add(box,'div',value,'value');
 const summary=localize(s);
 window.dealSaves?.attach(head,{key:'feed:'+(d.id||d.vendor+'|'+s),title:d.vendor+' · '+summary,end:d.ends,url:d.sources[0].url});
 if(summary===s&&!/[가-힣]/.test(s))add(box,'small',d.type+' · 금액과 조건은 영문 기준');
 add(box,'h3',summary);
 if(d.eligibility)add(box,'p','신청 대상 · '+localize(d.eligibility));
 const details=add(box,'details','');
 add(details,'summary','원문 조건 보기');
 add(details,'p',[s,d.eligibility].filter(Boolean).join(' · ')).lang=/[가-힣]/.test(s)?'ko':'en';
 if(d.code){
  const btn=add(box,'button','코드 복사 · '+d.code);
  btn.onclick=async()=>{try{await navigator.clipboard.writeText(d.code);btn.textContent='복사 완료 · '+d.code}
   catch{btn.textContent='직접 복사 · '+d.code}};
 }
 add(box,'small',d.areas.join(' · ')+(d.ends&&d.ends!=='9999-12-31'?'　종료 '+d.ends:''),'meta');
 const foot=add(box,'div','','end');
 add(foot,'small',d.date?'확인 '+d.date:'확인일 미상');
 for(const src of d.sources){
  const a=add(foot,'a',src.name+' ↗');a.href=src.url;a.target='_blank';a.rel='noopener noreferrer';
  a.title=src.name+' 제공 원문 보기';
 }
}
function render(reset=true){
 if(reset)limit=12;
 const terms=$('query').value.trim().toLowerCase().split(/\s+/);
 const area=$('area').value,origin=$('origin').value;
 const list=rows.filter(d=>(section!=='coupons'||type==='전체'||(type==='코드 있음'?!!d.code:!d.code))&&(!$('focusAI').checked||!['accelerator','perk marketplace','database/backend','observability','vector DB'].includes(d.category))&&(section==='coupons'||type==='전체'||d.type===type)&&(!origin||d.sources.some(x=>x.name===origin))&&
 (!area||d.areas.includes(area))&&(!$('region').checked||d.kr!=='해외 대상')&&terms.every(t=>d.search.includes(t)));
 const sort=$('sort').selectedIndex;
 list.sort((a,b)=>sort===2?a.vendor.localeCompare(b.vendor):sort===1?
 (a.ends||'9999').localeCompare(b.ends||'9999'):b.date.localeCompare(a.date));
 if(!section){
 $('stats').replaceChildren();
 for(const [name,n] of [['전체 혜택',rows.length],['무료 크레딧',rows.filter(d=>d.type==='무료 크레딧').length],['학생·교육',rows.filter(d=>d.type==='학생·교육').length],['복수 출처 일치',rows.filter(d=>d.sources.length>1).length]]){
  const b=add($('stats'),'div',name);add(b,'strong',n+'건');
 }
 }
 $('count').textContent='혜택 '+list.length+'건';
 $('cards').replaceChildren();
 list.slice(0,limit).forEach(card);
 if(!list.length)add($('cards'),'p',!rows.length&&$('main').dataset.product?'현재 수집된 추가 혜택이 없습니다. 상단 공식 안내에서 개별 프로모션을 확인하세요.':!rows.length&&section==='ending-soon'?'현재 7일 이내에 마감하는 혜택이 없습니다.':'일치하는 혜택이 없습니다. 검색어나 필터를 바꿔 보세요.');
 $('more').hidden=list.length<=limit;
 $('more').textContent='더 보기  '+Math.min(limit,list.length)+' / '+list.length;
 for(const b of $('chips').children)b.setAttribute('aria-pressed',String(b.textContent===type));
}
for(const name of section==='coupons'?['전체','코드 있음','코드 미표시']:section?[]:['전체',...Object.keys(types)]){
 add($('chips'),'button',name).onclick=()=>{type=name;render()};
}
for(const name of [...Object.keys(fields),'기타'])$('area').add(new Option(name,name));
$('focusAI').onchange=$('region').onchange=()=>render();
$('query').oninput=()=>render();
for(const id of ['sort','origin','area'])$(id).onchange=()=>render();
$('query').form.onsubmit=e=>{e.preventDefault();render();$('results').scrollIntoView()};
$('reset').onclick=()=>{
 for(const id of ['sort','origin','area'])$(id).selectedIndex=0;
 $('sort').selectedIndex=defaultSort;
 $('focusAI').checked=false;$('region').checked=false;$('query').value='';type='전체';$('chips').scrollLeft=0;render();
};
$('more').onclick=()=>{limit+=12;render(false)};
for(const name of ['OpenRouter','FreeForDev']){
 if(!Array.from($('origin').options).some(o=>o.value===name))$('origin').add(new Option(name,name));
}
async function load(){
 const failed=[];
 const translations=fetch('/data/deals/ko.json',{cache:'no-cache'}).then(r=>r.json()).catch(()=>{failed.push('한국어 번역');return {}});
 const data=await Promise.all(['WitRatio','Perq','OpenRouter','FreeForDev'].map(async origin=>{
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
 ko=await translations;
 rows=merge(data).filter(pages[section]||(()=>true));
 for(const option of $('area').options)option.hidden=!!option.value&&!rows.some(d=>d.areas.includes(option.value));
 if($('main').dataset.product){
  $('query').form.hidden=!rows.length;
  $('count').parentElement.hidden=!rows.length;
 }
 $('status').replaceChildren();
 if(failed.length){
  add($('status'),'span',failed.join(', ')+' 데이터를 불러오지 못했습니다. ');
  add($('status'),'button','다시 시도').onclick=load;
 }
 render();
}
load();
