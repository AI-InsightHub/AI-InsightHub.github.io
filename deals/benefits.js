const offers=[...document.querySelectorAll('.offer')];
const tabs=[...document.querySelectorAll('[data-value]')];
const query=document.querySelector('input[type=search]');
const expired=document.getElementById('expired');
const koreanDay=new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul'});
let filter='';
function render(){
 const today=koreanDay.format(new Date());
 const terms=query.value.toLowerCase().trim().split(/\s+/).map(t=>({'제미나이':'google','구글':'google','깃허브':'github','코파일럿':'copilot','노션':'notion','퍼플렉시티':'perplexity','유플러스':'lg','에스케이티':'skt'}[t]||t));
 let count=0;
 for(const box of offers){
  const {group,end}=box.dataset;
  const past=end&&end<today;
  if(end){
   const left=(Date.parse(end)-Date.parse(today))/86400000;
   const tag=box.querySelector('small');
   tag.textContent=(past?'행사 종료':left===0?'오늘 마감':left<=7?'D-'+left:'기한')+' · '+end.replaceAll('-','.');
   tag.classList.toggle('soon',left>=0&&left<=7);
   const go=box.querySelector('.go');
   go.dataset.original ||= go.textContent;
   go.textContent=past?'종료된 행사 안내 ↗':go.dataset.original;
  }
  box.hidden=!!((past&&!expired.checked)||(filter&&!group.split('·').includes(filter))||!terms.every(t=>box.textContent.toLowerCase().includes(t)));
  if(!box.hidden)count++;
 }
 tabs.forEach(b=>b.setAttribute('aria-pressed',String(filter===b.dataset.value)));
 document.getElementById('total').textContent='혜택 '+count+'건';
 document.getElementById('none').hidden=count!==0;
}
tabs.forEach(b=>b.onclick=()=>{filter=b.dataset.value;render()});
query.oninput=expired.onchange=render;
document.getElementById('clear').onclick=()=>{filter='';query.value='';expired.checked=false;render()};
document.addEventListener('visibilitychange',render);
setInterval(render,60000);
render();