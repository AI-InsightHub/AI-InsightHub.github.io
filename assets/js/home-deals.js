(()=>{
function validDealUrl(value){
 if(typeof value!=='string'||!/^https:\/\/[^/?#]/i.test(value)||/[\s\\\x00-\x1f\x7f]/.test(value))return false;
 try{
  const u=new URL(value);
  return !u.username&&!u.password&&!u.port&&u.hostname.includes('.')&&
   !u.hostname.endsWith('.')&&!/^[\d.]+$/.test(u.hostname)&&!/\.(localhost|local)$/.test(u.hostname);
 }catch{return false}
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
const root=document.querySelector('#latest-deals'),list=document.querySelector('#preview9'),buttons=[...root.querySelectorAll('button')];
let tab='전체',records=[],ready=false;
function render(){
 const today=new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul'}).format(new Date());
 const groups=buttons.slice(1).map(b=>records.filter(r=>r.cat===b.textContent&&(!r.end||r.end>=today)).sort((a,b)=>b.date.localeCompare(a.date)));
 const seen=new Set(),items=[];
 for(let i=0;i<records.length&&items.length<6;i++)for(const group of groups){
  const r=group[i];
  if(!r||items.length>=6||tab!=='전체'&&tab!==r.cat||seen.has(r.url))continue;
  seen.add(r.url);items.push(r);
 }
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.textContent===tab)));
 items.sort((a,b)=>b.date.localeCompare(a.date));list.replaceChildren();
 for(const r of items){
  const a=document.createElement('a');a.href=r.url;
  if(r.url.startsWith('https:')){a.target='_blank';a.rel='noopener noreferrer'}
  for(const [tag,value] of [['small',r.cat],['b',r.name],['span',r.title],['em',r.end&&r.end!=='9999-12-31'?'마감 '+r.end:'확인 '+r.date]]){
   const node=document.createElement(tag);node.textContent=value;a.append(node)
  }
  list.append(a);
 }
 if(!items.length)list.textContent=ready?'표시할 혜택이 없습니다. 전체 혜택에서 확인하세요.':'혜택을 불러오는 중입니다.';
}
async function start(){
 const sources=['witratio','perq','cards','students','telecom'];
 const results=await Promise.allSettled(sources.map(async k=>{
  const remote=['witratio','perq'].includes(k);
  const res=await fetch(remote?'/data/deals/'+k+'.json':'/deals/'+k+'/');
  if(!res.ok)throw Error();
  if(remote)return (await res.json()).offers.flatMap(d=>{
   const cat=['discount','intro-price'].includes(d.offer_type)?'할인 이벤트':['signup credit','free-credits'].includes(d.offer_type)?'무료 크레딧':'';
   if(!cat||!validDealUrl(d.source_url))return [];
   return [{cat,name:d.vendor,title:reviewed[d.title]||d.title||({'$1 in free credits to get started':'시작 크레딧 $1 제공','$1 starter credit':'시작 크레딧 $1 제공'})[d.credit_value]||d.credit_value,end:d.ends,date:(d.last_verified||'').slice(0,10),url:d.source_url}];
  });
  const doc=new DOMParser().parseFromString(await res.text(),'text/html');
  const date=doc.querySelector('.intro small')?.textContent.match(/\d{4}\.\d\d\.\d\d/)?.[0].replaceAll('.','-')||'';
  return [...doc.querySelectorAll('article[id^="benefit-"]')].map(x=>{
   const bank=x.dataset.bank;
   return {cat:bank?'카드 할인':k==='students'?'학생 할인':'통신사 할인',name:bank||x.querySelector('header b').textContent.split('·')[0],title:x.querySelector('h2').textContent+' · '+(bank?x.querySelector('strong').parentElement.textContent:x.querySelector('strong').textContent),end:x.dataset.end,date,url:'/deals/'+k+'/#'+x.id}
  })
 }));
 records=results.flatMap(r=>r.value||[]);ready=true;render();
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)render()});
}
buttons.forEach(b=>b.onclick=()=>{tab=b.textContent;render()});
start();
})();